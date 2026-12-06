"""Windows backup capture and manifest-scoped expiry. No Django startup imports.

Legacy capture verifies stable files without coordinating their writers.
Coordinated callers supply an exported snapshot and a live fence validator.
Expiry is preview-only unless --apply is explicitly supplied.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import uuid

FORMAT = 'ratrace-host-artifact-v1'
MANIFEST = 'artifact.json'


def utcnow():
    return datetime.now(timezone.utc)


def io_path(path):
    path = Path(os.path.abspath(path))
    text = str(path)
    if os.name != 'nt' or text.startswith('\\\\?\\'):
        return path
    if text.startswith('\\\\'):
        return Path('\\\\?\\UNC\\' + text[2:])
    return Path('\\\\?\\' + text)


def ordinary(info):
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
        raise ValueError('Symlinks and reparse points are not permitted.')
    return info


def checked(path):
    path = Path(os.path.abspath(path))
    for part in [*reversed(path.parents), path]:
        try:
            ordinary(io_path(part).lstat())
        except FileNotFoundError:
            continue
    return path


def digest(path):
    with open(io_path(path), 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inventory(root):
    root = io_path(checked(root))
    result = {}
    files = []
    directories = [root]
    while directories:
        directory = directories.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                key = path.relative_to(root).as_posix()
                information = ordinary(entry.stat(follow_symlinks=False))
                if stat.S_ISDIR(information.st_mode):
                    result[key + '/'] = None
                    directories.append(path)
                elif stat.S_ISREG(information.st_mode):
                    files.append((key, path))
                else:
                    raise ValueError('Unsupported file type in artifact.')
    files.sort()
    # Bound outstanding opens on large decompiles while overlapping filesystem latency.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for index in range(0, len(files), 256):
            batch = files[index:index + 256]
            hashes = pool.map(digest, (path for _, path in batch))
            result.update((key, checksum) for (key, _), checksum in zip(batch, hashes))
    return dict(sorted(result.items()))


def copy_tree(source, target, *, dirs_exist_ok=False):
    def reject_links(directory, names):
        for name in names:
            ordinary((Path(directory) / name).lstat())
        return ()
    shutil.copytree(io_path(source), io_path(target), symlinks=True,
                    ignore=reject_links, dirs_exist_ok=dirs_exist_ok)


def protect(root):
    if os.name != 'nt':
        raise ValueError('Capture requires the Windows ACL helper.')
    helper = Path(__file__).resolve().parents[1] / 'deployment/windows/Protect-RatRaceArtifact.ps1'
    # PowerShell 7's module path can prevent Windows PowerShell 5 loading Set-Acl.
    helper_env = {key: value for key, value in os.environ.items() if key.lower() != 'psmodulepath'}
    subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(helper), '-Path', str(root)],
                   check=True, capture_output=True, env=helper_env)
    checked(root)


def read_environment(path):
    values = {}
    for line in checked(path).read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        name, separator, value = line.partition('=')
        name, value = name.strip(), value.strip()
        if not separator or not re.fullmatch('[A-Z][A-Z0-9_]*', name) or name in values:
            raise ValueError('Invalid or duplicate environment entry.')
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[name] = value
    return values


def capture(root, environment, pg_bin, sources, release, *,
            snapshot=None, source_names=None, validate_checkpoint=None, worker_environment=None):
    root, environment, pg_bin = checked(root), checked(environment), checked(pg_bin)
    if not root.is_dir():
        raise ValueError('Backup parent must already exist and be reviewed.')
    source_paths = [checked(source) for source in sources]
    if snapshot is not None and not re.fullmatch(r"[0-9A-Fa-f]+-[0-9A-Fa-f]+-[0-9]+", snapshot):
        raise ValueError("Invalid PostgreSQL snapshot identifier.")
    if (snapshot is None) != (validate_checkpoint is None):
        raise ValueError("A coordinated snapshot requires a checkpoint validator.")
    if source_names is not None and (
        len(source_names) != len(source_paths) or len(set(source_names)) != len(source_names)
    ):
        raise ValueError("Every source must have a distinct recovery name.")
    for source in source_paths:
        if not source.is_dir() or root == source or root.is_relative_to(source) or source.is_relative_to(root):
            raise ValueError('Backup and source directories must be separate.')
    values = read_environment(environment)
    required = ['POSTGRES_HOST', 'POSTGRES_PORT', 'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD']
    if any(not values.get(key) for key in required):
        raise ValueError('Database configuration incomplete.')
    if any('\n' in values[key] or '\r' in values[key] for key in required):
        raise ValueError('Invalid database connection field.')
    if values['POSTGRES_HOST'] != '127.0.0.1' or not values['POSTGRES_PORT'].isdigit():
        raise ValueError('Only explicit loopback PostgreSQL sources are supported.')
    target = root / ('backup-' + utcnow().strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8])
    target.mkdir()
    protect(target)
    # Incomplete captures stay unmarked and cannot be pruned automatically.
    config_hash = digest(environment)
    worker_hash = digest(checked(worker_environment)) if worker_environment else None
    before = [inventory(source) for source in source_paths]
    passfile = target / '.pgpass'
    escape = lambda text: text.replace('\\', '\\\\').replace(':', '\\:')
    child_env = {key: value for key, value in os.environ.items() if not key.upper().startswith('PG')}
    child_env.update(PGPASSFILE=str(passfile), PGCONNECT_TIMEOUT='15', PGAPPNAME='ratrace-backup',
                     PGSSLMODE=values.get('POSTGRES_SSLMODE', 'prefer'))
    args = ['--host=127.0.0.1', '--port=' + values['POSTGRES_PORT'],
            '--username=' + values['POSTGRES_USER'], '--dbname=' + values['POSTGRES_DB'], '--no-password']
    if snapshot is not None:
        args.append('--snapshot=' + snapshot)
    try:
        passfile.write_text(':'.join(escape(values[key]) for key in required) + '\n', encoding='utf-8')
        subprocess.run([str(pg_bin / 'pg_dump.exe'), *args, '--format=custom',
                        '--file=' + str(target / 'database.dump')], env=child_env,
                       check=True, capture_output=True, timeout=3600)
        with (target / 'archive-toc.txt').open('wb') as output:
            subprocess.run([str(pg_bin / 'pg_restore.exe'), '--list', str(target / 'database.dump')],
                           env=child_env, stdout=output, stderr=subprocess.PIPE, check=True, timeout=60)
    finally:
        passfile.unlink(missing_ok=True)
    shutil.copyfile(environment, target / 'protected.env')
    if worker_environment:
        shutil.copyfile(worker_environment, target / 'protected-worker.env')
    for index, source in enumerate(source_paths):
        copy_tree(source, target / ('files-' + str(index)))
    after = [inventory(source) for source in source_paths]
    copies = [inventory(target / ('files-' + str(index))) for index in range(len(source_paths))]
    if before != after or before != copies or digest(environment) != config_hash or digest(target / 'protected.env') != config_hash:
        raise ValueError('Files changed during capture; artifact remains incomplete.')
    if worker_environment and (digest(worker_environment) != worker_hash or
                               digest(target / 'protected-worker.env') != worker_hash):
        raise ValueError('Worker configuration changed during capture.')
    files = inventory(target)
    manifest = dict(format=FORMAT, kind='backup', completed_at=utcnow().isoformat(),
                    release=release, consistency='database-snapshot-and-stable-files-not-coordinated',
                    files=files)
    if snapshot is not None:
        manifest['consistency'] = 'coordinated-postgresql-snapshot-and-files-v1'
    if source_names is not None:
        manifest['sources'] = {
            'files-' + str(index): name for index, name in enumerate(source_names)
        }
    if validate_checkpoint is not None:
        validate_checkpoint()
    marker = target / (MANIFEST + '.tmp')
    marker.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    marker.replace(target / MANIFEST)
    return target


def eligible(root, now=None):
    root, now = checked(root), now or utcnow()
    result = []
    if (root / '.hold').exists():
        return result
    for target in sorted(root.iterdir()):
        checked(target)
        if not target.is_dir() or (target / '.hold').exists():
            continue
        marker = target / MANIFEST
        if not marker.is_file():
            continue
        checked(marker)
        data = json.loads(marker.read_text(encoding='utf-8'))
        if data.get('format') != FORMAT or data.get('kind') not in ('backup', 'closed-routine-log'):
            continue
        stamp = datetime.fromisoformat(data['completed_at'])
        if stamp.tzinfo is None:
            raise ValueError('Artifact timestamp must have a timezone.')
        if data['kind'] == 'closed-routine-log':
            # Unknown legacy segment timing requires review, not guessed expiry.
            if 'retention_started_at' not in data:
                continue
            start = datetime.fromisoformat(data['retention_started_at'])
            if start.tzinfo is None or start > stamp:
                raise ValueError('Invalid routine-log retention start.')
            stamp = start
        days = 30 if data['kind'] == 'backup' else 90
        if stamp > now - timedelta(days=days):
            continue
        expected = data.get('files')
        if not isinstance(expected, dict) or not expected:
            raise ValueError('Empty or invalid artifact manifest.')
        actual = inventory(target)
        actual.pop(MANIFEST, None)
        if actual != expected:
            raise ValueError('Artifact contents changed; expiry refused.')
        result.append(target)
    return result


def expire(root, apply=False, now=None):
    targets = eligible(root, now)
    if apply:
        # Revalidate the full tree and hold markers immediately before each delete.
        for target in targets:
            if target not in eligible(root, now):
                raise ValueError('Expiry plan changed.')
            checked(target)
            shutil.rmtree(io_path(target))
    return targets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    backup = commands.add_parser('capture')
    backup.add_argument('--root', required=True)
    backup.add_argument('--environment', required=True)
    backup.add_argument('--pg-bin', required=True)
    backup.add_argument('--source', action='append', default=[])
    backup.add_argument('--release', required=True)
    prune = commands.add_parser('expire')
    prune.add_argument('--root', required=True)
    prune.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'capture':
            print(capture(args.root, args.environment, args.pg_bin, args.source, args.release))
        else:
            for target in expire(args.root, args.apply):
                print(('Deleted: ' if args.apply else 'Would delete: ') + str(target))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        # Child stderr or config parse values may contain credentials: never echo them.
        print('Operation failed; retained artifacts require review. Error type: ' + type(exc).__name__)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

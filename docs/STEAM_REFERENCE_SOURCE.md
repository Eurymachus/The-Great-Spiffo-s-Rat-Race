# Project Zomboid reference source

The website catalogue is derived from a full, authenticated Project Zomboid
installation. A dedicated-server installation is not treated as a complete
catalogue source.

## Security boundary

Only a Django superuser may start the connection flow, and the superuser must
re-enter their Rat Race administrator password. The Steam password is sent to
SteamCMD over standard input and discarded immediately. The same short-lived
SteamCMD process remains available for at most five minutes if Steam Guard is
required. The password and Steam Guard code are never written to the
database, session, command line, environment, application log, or notification.
Repeated failed administrator confirmations are rate limited.

SteamCMD retains its own reusable login session in `config/config.vdf`. Protect
that file using the operating-system account and filesystem permissions used by
the updater. Do not commit it, copy it into deployment environment files, expose
it through Django, or include it in ordinary application backups.

The web process never invokes SteamCMD during an update request. It creates a
queued database job only. A separately supervised worker invokes only the
configured SteamCMD executable and fixed commands; it does not accept arbitrary
command-line options or shell input.
On Windows, the application uses `pywinpty` to provide SteamCMD with a real
pseudo-console because SteamCMD ignores redirected standard input. This keeps
the password out of process arguments while still supporting Steam Guard.

## Configuration

Host filesystem paths are deployment configuration, not administrator-authored
data. The singleton **System operations → Project Zomboid reference source**
record accepts only the Steam account login name and the temporary Steam
authentication flow. It displays the resolved deployment paths read-only for
diagnosis. Legacy path columns remain in the database for compatibility with
existing records, but no update, authentication, decompilation, or catalogue
operation reads them.

The protected deployment environment supplies:

```text
STEAMCMD_EXECUTABLE=/opt/steamcmd/steamcmd.sh
STEAMCMD_USERNAME=steam-account-login-name
STEAMCMD_BRANCH=pre-release
PZ_REFERENCE_ROOT=/srv/tgsrr/project-zomboid-reference
STEAMCMD_UPDATE_TIMEOUT_SECONDS=1800
STEAMCMD_AUTH_TIMEOUT_SECONDS=15
JAVA_EXECUTABLE=/srv/tgsrr/project-zomboid-reference/jre64/bin/java
VINEFLOWER_JAR=/opt/vineflower/vineflower-1.12.0.jar
PZ_DECOMPILATION_TIMEOUT_SECONDS=3600
```

Validated decompiled outputs live beneath
`PZ_REFERENCE_ROOT/tgsrr_decompiled` in immutable build/job directories.

The Windows development equivalents may point at `steamcmd.exe` and the local
Project Zomboid reference directory. Press **Connect Steam** on the reference
source, enter the Steam credentials and the administrator confirmation, then
enter a Steam Guard code if requested.

## Update queue

The update form offers **Refresh branches from Steam** separately from
**Install / update selected branch**. Refresh queues a worker metadata lookup
using SteamCMD app_info_print for 108600; it never calls app_update. The last
successful branch list and refresh time are retained when Steam is unavailable.
Choices show Steam branch names and build IDs; password-protected branches are
listed but cannot be selected. Before the first successful refresh, the three
configured fallback choices are explicitly labelled as not refreshed.
The installed branch is read from the latest installation manifest, preferring
MountedConfig over UserConfig. Viewing or selecting a branch never queues an
installation. Newly discovered unprotected branches are validated again when
the update is queued. This does not add beta-password entry support.

Press **Check for updates** on the reference source to create a manual job. The
request returns immediately and the job records who requested it, when it was
queued, when work began and how it finished. A queued or running job is reused
instead of starting a duplicate.

Run the worker continuously under the restricted SteamCMD service account:

```text
python manage.py run_reference_update_worker
```

For a service health check or deterministic test, process at most one job:

```text
python manage.py run_reference_update_worker --once
```

A production scheduler creates a scheduled job through the same queue:

```text
python manage.py update_pz_reference
```

The enqueue command does not run SteamCMD. The worker uses a fixed Steam App ID
(`108600`) and fixed SteamCMD arguments. It compares the installed manifest
build ID before and after the update, records an immutable job result, and
updates the singleton reference-source status.

The live deployment must supervise the worker independently from the ASGI web
service and restart it after failure. Its scheduler should invoke the enqueue
command at the desired interval. This same split is used in local development,
so testing exercises the production execution boundary.

For local development, use the canonical launcher from the repository root:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\scripts\start_website_dev.ps1" -Port 8001 -Background
```

The launcher loads `.env`, starts the web server and the independently running
reference worker, records both the Windows launcher and socket-owner PIDs, and
refuses ambiguous duplicate listeners or workers. It uses `netstat` for the
listener check so a denied CIM query cannot silently turn process discovery into
an empty result.

An installed-build change creates a super-admin notification. Authentication
failure or another update failure also creates a notification. A superuser can
repair the cached Steam session using **Reconnect Steam**.

## Decompiled Java reference

Provision a pinned [Vineflower](https://vineflower.org/usage/) JAR on the host
and record its path in the protected `VINEFLOWER_JAR` setting. Java may use
Project Zomboid's bundled runtime through `JAVA_EXECUTABLE`. The JAR is a
deployment dependency and is not committed to this repository; verify the downloaded
release checksum as part of provisioning.

The locally verified Vineflower 1.12.0 full JAR has SHA-256:

```text
1DFCFE974395734FA467CE620661C7623D05BA83670DE0529B1FBD63FF548B9D
```

After a successful Steam update, open **System operations → Project Zomboid
reference source** and press **Decompile installed build**. The web request only
queues an audited job. The same separately supervised worker runs Vineflower.

An installation updated through Steam desktop can be decompiled directly. A
successful validated decompile refreshes both the installed and decompiled build
IDs in the website, so no redundant SteamCMD update is required.
When Steam desktop and SteamCMD both have manifests for the same installation,
build detection uses the most recently written valid manifest. This avoids an
older nested SteamCMD manifest masking a newer desktop update, or vice versa.

Each run writes into a new build/job directory under
`PZ_REFERENCE_ROOT/tgsrr_decompiled`,
checks for `zombie/characters/skills/PerkFactory.java`, writes a
`.tgsrr-build-id` marker and only then marks the decompiled build current. A
failed or partial run therefore cannot replace the previous
known-good decompiled tree. The source record clearly reports whether its
decompiled build matches the installed Steam build.

The catalogue importer accepts the promoted tree explicitly:

```text
python manage.py import_pz_catalogue \
  --game-root /srv/tgsrr/project-zomboid-reference \
  --decompiled-root /srv/tgsrr/project-zomboid-reference/tgsrr_decompiled/build-BUILD-job-JOB \
  --game-version 42.x
```

Old build/job directories are retained for rollback and should be pruned only
by a deliberate host maintenance policy.

## Catalogue promotion

An updated game installation is evidence that a catalogue review is needed; it
does not silently rewrite the live catalogue. The intended deployment pipeline
is:

1. Update the staging Project Zomboid reference installation.
2. Queue and validate decompilation of the changed build.
3. run the catalogue importer against staging;
4. inspect the generated difference;
5. approve and promote the catalogue change;
6. retain the previous known-good catalogue for rollback.

The worker handles updates, decompilation and catalogue snapshot generation.
Catalogue approval is a separate administrator action, described below.

### New game release checklist

1. Confirm the installed Steam manifest build ID and branch. The updater supports
   Stable (`public`), Unstable (`unstable`) and Pre-release (`pre-release`). Set
   `STEAMCMD_BRANCH` in each host's protected environment to its intended default;
   manual update jobs retain the branch selected when queued. Restart services
   after changing environment settings. Do not use an old branch default to
   update an installation that has moved to another branch.
2. If Steam desktop already updated the configured installation, skip **Check
   for updates**. Otherwise select the intended branch and complete that job.
3. Select **Decompile installed build**. Wait for success and verify the matching
   `.tgsrr-build-id` and `zombie/characters/skills/PerkFactory.java` in the new
   immutable build/job directory. Retain the older directories.
4. Select **Generate catalogue review** and enter the exact version, currently
   `42.22`. Wait for **Ready for review**, then inspect the snapshot differences.
   Differences are against existing records for that same version label: a first
   import of 42.22 appears as additions, not a semantic comparison with 42.21.
5. Approve and apply only after inspection. Approval queues artwork reconciliation.
   Keep previous-version catalogue records and approved run evidence intact.
6. Repeat the workflow for each deployment's configured reference installation
   and database. A local review does not update staging or production.
7. Update project reference-build guidance and separately verify mod compatibility
   against the new Lua and Java references before declaring the mod supported.

## Recovery

If Steam invalidates the cached session, use **Reconnect Steam**. Do not paste
credentials into chat, source control, environment files, or support tickets.
Back up catalogue data and managed imported media; do not back up Steam
credentials with ordinary application backups.
## Catalogue review and approval

Catalogue promotion is deliberately separate from Steam update and Java
decompilation:

1. A super-administrator opens **System operations → Project Zomboid reference
   source** and selects **Generate catalogue review**.
2. The request resolves the protected deployment settings and captures the
   installed build ID, decompiled build ID, installation root, selected
   build/job directory, and chosen game-version label. The background worker
   parses that exact source into an immutable review snapshot.
3. The review lists additions, changed presentation/detail fields, and records
   that would be deactivated. Generating the review never changes catalogue
   records.
4. **Approve and apply catalogue** promotes the stored snapshot in one database
   transaction. **Reject review** records the decision without changing the
   catalogue.

Approval is blocked as stale if the installed build, decompiled build, or
resolved deployment paths have changed since the review. Missing records are
deactivated,
not deleted, so existing run evidence and relationships remain valid. Notes,
aliases, captions, and other website-owned editorial data are not replaced by
the automated source snapshot.

## Animal catalogue artwork

Animal definitions now participate in the normal catalogue review and approval
workflow. The source reader retains exact raw animal IDs and resolves their
breed inventory texture references. Approval queues PZwiki reconciliation,
which downloads those images into persistent catalogue media. Manual overrides
remain protected. No separate animal icon pack is required.

For a targeted command-line refresh, use `--kind animal` with
`import_pz_catalogue` (plus the selected game and decompiled roots/version),
then `import_pzwiki_icons --kind animal --game-version <version>`.

Fluid definitions also participate in catalogue review and artwork reconciliation.
Their translated names come from `Fluids.json`, and the shared fluid icon is read
from the vanilla crafting tooltip UI. Use `--kind fluid` with the same import
commands for a targeted refresh. Apply catalogue migration 0010 before importing.

Health body artwork is extracted from the installed `UI2.pack` into body-part
catalogue assets, preserving native offsets and transparency. Apply migration
0011, then run the normal `import_pz_catalogue` without `--no-assets`, or use
`import_health_body_artwork --game-root <path> --game-version <version>`.
Both silhouettes and all body-part masks remain original PNGs and display at
native size. Re-run the command if SVG trial artwork was imported to restore
PNG references. Manual artwork overrides remain untouched.
Persistent media must be retained on deployment. If artwork is unavailable,
the injury modal retains its text breakdown.

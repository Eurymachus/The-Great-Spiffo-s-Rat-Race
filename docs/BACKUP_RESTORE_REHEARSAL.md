# Live backup and isolated restore rehearsal

## Integrity check contention reporting, 7 December 2026

Staging was installed and tested first, followed by live. Only
`RatRaceStagingBackupCheck` and `RatRaceLiveBackupCheck` moved to the
protected `check-reporting-c387c8ef` bundles. Task XML confirmed that
triggers, principals and settings matched the saved definitions. Capture
and retention actions kept their previous bundles and modes.

Each check still makes one immediate mutex attempt. A contended check
emits informational event 4102 and exits 0 when the scheduled capture is
running for less than one hour, its receipt has no recorded failure, and
the last successful verification points to a still-present package within
the 30-hour freshness window. The package start timestamp is used as a
conservative freshness bound. The check does no hashing, waiting or
retrying. It leaves the existing verification and capture receipts alone.
Event 4102 means the invocation skipped verification. The integrity receipt
remains the source of truth for when verification last succeeded.

Stale, missing or previously failed verification, a capture that is no
longer running or has run for an hour, an abandoned mutex, and unexpected
errors still take the failure path. The staging success receipt now includes
the verified package name. Until the next normal staging check records it,
staging contention with an older receipt fails conservatively.

Tests used the exact installed runners with isolated task, receipt and
mutex inputs. The measured simulated busy path was about 34–72 ms and
performed zero receipt writes. The ordinary stale and unexpected failure
paths still returned 1 and emitted event 4101. Staging also exercised an
abandoned mutex. A read-only measurement of the two real scheduler
lookups, two receipt reads and package-marker stat took 0.84 seconds on
the live host. The existing native Windows mutex tests passed. No
production or staging capture was launched to induce contention.

The regular 09:35 UTC live check ran from the new bundle and returned 0.
Its 09:40:28 UTC receipt verified the capture manifest for
`backup-20261207T042019Z-4a514c65`. The next live and staging checks remained
10:35 and 10:15 UTC. Both sites reported matching web and worker release
`c387c8ef`, and public production signup returned HTTP 200.

For rollback, use `check.rollback.xml` in the relevant protected reporting
bundle. Under that environment's existing deployment/backup mutex, restore
only the integrity task action. This leaves the capture and retention
tasks, triggers, and hosted services in place.

## Production coordinated online capture adoption, 7 December 2026

Live web and worker were promoted together to `c387c8ef`; the live proxy
remains on 8013, now selecting web port 8000. The paired handoff used
verified rollback package `backup-20261206T042023Z-dd2d8d5e`. See the
[deployment contract](PRODUCTION_DEPLOYMENT.md) for the paired task rollback.

The protected `G:\RatRace\backup-operations\coordinated-c387c8ef`
bundle contains the current long-path verifier. The capture action now
runs `OnlineCapture`, while integrity and retention remain `Check` and
`Preview` respectively. Task XML comparison verified identical triggers,
principals and settings. The next scheduled times remain 04:20 UTC for
capture, hourly at :35 for integrity, and 05:20 UTC for retention preview.
Prior task definitions are in the protected bundle's `*.rollback.xml`
files. Online capture uses the same live deployment mutex and preserves
the capture result receipt and Application event reporting.

The first production capture started from the installed task at 00:59:29
UTC. A read-only PostgreSQL probe observed its exclusive file checkpoint
lock. The first capture-window public probe series, from 00:59:45 to
01:03:45 UTC, returned 178 successful main signup, 178 readiness and 178
www signup responses. No production account or file mutation was made
for the verification.

The installed `OnlineCapture` task returned 0. Package
`backup-20261207T005949Z-8f643764` published its manifest at 01:33:55 UTC
and completed package verification with a success receipt at 01:39:08
UTC. It has 179,537 manifest entries. Capture through verification took
39 minutes 41 seconds. A read-only query confirmed that the PostgreSQL
file-writer lock had released. The automatic 01:35 integrity run
returned 1 while capture still held the live maintenance mutex.

The installed integrity rerun returned 0. Its 01:44:59 UTC success
receipt matched the online capture's package identity, manifest hash and
179,537 entries. The rerun took 5 minutes 23 seconds. The package's
30-hour cutoff is 8 December at 07:33:55 UTC. The next integrity check,
online capture and retention preview remain 02:35, 04:20 and 05:20 UTC
on 7 December. All three tasks were enabled with result 0.

Across five capture and immediate verification probe windows through
01:41:54 UTC, each of the two public signup URLs and the readiness URL
returned 787 successful responses with zero errors. At final verification,
production remained ready on `c387c8ef` with signup open and staging
remained ready on `c387c8ef` with its signup gate closed. The 01:35
collision is normal mutex exclusion when an hourly check starts before
capture releases the lock. The installed rerun verified the completed
package without changing the next scheduled check.

## Hosted coordinated staging validation, 7 December 2026

The paired staging deployment used the verified rollback checkpoint
`backup-20261206T162536Z-65a2865e`. It took the staging deployment mutex,
saved both existing task definitions, verified the pinned release archive,
required an empty migration plan, and built static assets before stopping
both writers cooperatively. The web and worker now run `c387c8ef` and share
the same protected coordination configuration. Proxy 8009 and its selected
web port 8008 were preserved, as were the staging release controls and
existing backup task timing. Previous task definitions and configurations
are retained under the protected staging backup-operations directory.

The hosted check used the existing staging backup launcher's explicit
`OnlineCapture` mode. Synthetic request handling used the deployed Django
code and staging PostgreSQL, with a process-local registration and
construction gate override, an in-memory mail backend, and simulated
Turnstile and avatar moderation. The public signup gate stayed closed.
During the actual snapshot fence, all 25 signup-handler probes passed.
One signup committed in 0.72 seconds, and both avatar upload and delete
returned HTTP 503 while the file fence was held. Between 00:08:13 and
00:09:18 UTC, 20 production signup, 20 production readiness and 20 staging
readiness probes passed.

The hosted package `backup-20261207T000701Z-c1d4f807` contains 179,699
manifest entries and both protected writer configurations. The launcher
completed capture and package verification in 639.54 seconds. After it
released the fence, avatar removal succeeded and both synthetic staging
accounts were removed.

Full isolated restore of that exact package took 371.67 seconds, including
source verification, copying and hashing all five recovery roots, the
PostgreSQL restore and recovered application checks. All 5,146 populated
DB-to-file relationships resolved. Installed and decompiled build
`26486631` matched the recovered records. The seeded account signed in, the
concurrent signup was absent, and the captured public registration gate
remained closed. The recovered app served its packaged static assets on
loopback. The restore used an isolated credential and suppressed email,
outbound connections, and workers before startup.

A second probe window from 00:19:19 to 00:20:24 UTC passed all 20 production
signup, 20 production readiness and 20 coordinated staging readiness checks.
The 00:15 UTC installed staging integrity check overlapped the mutex and
returned 1. Its rerun after the fence cleared also returned 1 during
`python-check`. The installed `extension-914a2db4` verifier cannot stat
four decompile paths of up to 272 characters using ordinary Windows paths.
All four resolve with the coordinated verifier's extended-path handling.
The hosted capture and isolated restore independently verified the manifest.

Automatic approval initially declined the staging runner change. After
the owner explicitly approved the two-action update, both staging backup
tasks were repointed to the protected `coordinated-c387c8ef` bundle.
The installed runner and both Python verifier files matched the staged
release by SHA-256. Comparison with the exported task XML confirmed the
triggers, principals and settings were identical. The scheduled modes remain
`Capture` at 04:00 UTC and `Check` hourly at :15 UTC.

The installed `RatRaceStagingBackupCheck` task returned 0 on its 00:38 UTC
rerun. Its 00:43:47 UTC success receipt verified the manifest, freshness
and staging readiness for `backup-20261207T000701Z-c1d4f807`. The package's
30-hour cutoff is 8 December at 06:16:46 UTC. The next check and capture
remain 01:15 and 04:00 UTC on 7 December. Staging stayed ready on
`c387c8ef` and production stayed ready on `73712a56` with signup open.

The previous task XML is retained in
`G:\RatRace_Staging\backup-operations\coordinated-c387c8ef`. To roll back
the bundle, restore only the actions from those two staging exports under
the staging deployment mutex. The old verifier cannot check the current
hosted package's four extended paths.

## Online backup candidate and isolated recovery, 6 December 2026

The online capture takes a PostgreSQL session advisory lock before establishing
a read-only repeatable-read transaction. It passes the exported snapshot to
`pg_dump` and keeps the same session open through source and package inventory
checks. The writer fence is shared by file-changing requests and jobs. Existing
file writers can finish, and new file-changing web requests receive HTTP 503
with a 30-second retry hint during capture. Signup and other participant
database-only requests continue. The worker keeps its database heartbeat and
skips work before claiming a job while the fence is held.

### Writer audit

| Path | Coordination |
| --- | --- |
| Participant and admin avatar upload, replacement, approval, rejection and removal | Request fence covers file writes and deletes, model updates and callbacks. Raw quarantine operations require the fence. |
| Participant deletion signal and retention | The signal records file-deletion jobs in the DB transaction. Actual filesystem cleanup runs under the fence, including the admin `on_commit` callback and the retention management command. |
| Branding image library, branding models and catalogue assets | File-changing admin routes acquire the fence. Default Django media storage enforces it at save, write-open and delete, including model-triggered storage operations. |
| Catalogue imports and site presentation management commands | The management launcher holds the fence through command completion. Worker-invoked imports inherit the worker fence. An unguarded call to default media storage fails before changing the file. |
| Reference updates, decompilation and leaderboard packages | The worker fences the cycle before claiming jobs and through subprocess completion and DB updates. The raw reference, decompile and package entry points require the fence. Candidate capture also rejects snapshots with active or unresolved external jobs. |
| Health, generated static files and direct host tooling | Coordinated readiness checks avoid filesystem mutation. Generated static files are rebuilt from captured release assets. Host deploy, backup and recovery scripts must share the installation host mutex. Out-of-band copies, file editors, Steam maintenance, and independent scripts that write captured roots must share that mutex or the writer fence before a hosted rollout. Steam authentication cache, process logs, and transient subprocess output are outside the recovery roots. |

The existing live and staging launchers expose an explicit `OnlineCapture`
mode that dispatches before their legacy maintenance branch. The coordinated
runner takes the same Windows kernel mutex as the selected deployment and existing
backup path. These are `Global\RatRaceStagingBackup` and
`Global\RatRaceLiveMaintenance`. It holds the mutex through hosted preflight,
the database/file capture and independent package verification. The isolated
launcher takes a per-root mutex using the same Windows primitive. Python and
PowerShell exclusion was exercised in both directions, including release after
a capture exception. Neither the old maintenance guards nor their schedules
were changed. Protected
artifacts use the existing restrictive ACL helper. A failed capture has no
completed manifest or temporary password file. The manifest is published by
rename after the source checks and exporter validation succeed.

### Rehearsal evidence

- The candidate's isolated source used real Django migrations, registration and
  account routes, PostgreSQL, the artifact packager and restore tooling.
  It captured the database, protected configuration, public media, avatar
  quarantine, reference/decompile and leaderboard fixtures, and an exact copy
  of the application release and its runtime version list. The restored release
  served readiness, signup and rebuilt static assets, with its idle
  worker healthy. Provider calls were blocked, mail stayed in memory, and
  Turnstile and avatar screening were simulated for the fixture.
- During a real `pg_dump` held at a test-only table lock, all 25 signup page
  and 25 liveness checks passed. Signup committed while the fence was held,
  then the restored database excluded that post-snapshot account. The capture
  deferred avatar mutation and released the fence afterward. Writer and
  isolated operation contention refused capture. An injected missing
  `pg_dump` left an unmarked artifact without a password file and a later
  capture succeeded.
- The final candidate run for release inventory `aa54c013d474` took
  4.94 seconds to capture 624 manifest entries, including the staged test
  wait. Signup took 0.60 seconds during capture. Restore through startup
  and application checks took 5.33 seconds. These are isolated synthetic
  measurements.
- A separate restore used the existing staging backup
  `backup-20261206T162536Z-65a2865e` and the archived release `8b7e1613`.
  Its 5,161 manifest entries matched, including the database dump, preserved
  private tree and protected configuration. All 5,145 populated database
  references to stored files resolved, with zero missing. The recovered
  release had zero pending migrations and zero unvalidated constraints.
  It served HTTP over loopback, rebuilt static assets and accepted sign-in
  after verifying a synthetic recovery account. Its captured public signup
  gate still returned HTTP 503. The existing package had no participant avatar
  or quarantine references. Those populated relationships were exercised
  separately in the candidate restore.
- The existing package took 40.64 seconds to verify, copy, restore, and start
  in isolation. It captures media and private data alongside the database and
  configuration. The matching application release came from Git, while the
  reference install, decompiled game and generated leaderboard packages were
  outside that older package. Restored provider credentials, provider grants,
  production role grants and reconstruction after host loss were outside
  this rehearsal.
- Production and public staging readiness passed at 22:43 UTC on releases
  `73712a56` and `914a2db4`. At the production origin, 20 signup and 20
  readiness requests passed between 22:46:05 and 22:46:27 UTC without a form
  submission. The latest production backup had 5,183 entries, completed
  6 December at 04:20:54 UTC and reaches the 30-hour cutoff on 7 December
  at 10:20:54 UTC. Its next scheduled capture is 7 December at 04:20 UTC.
  The staging schedule remains 04:00 UTC. Both integrity schedules were ready
  with a last result of zero.

Fifteen artifact and staging backup unit tests passed. A broader 150-test
Django run had six non-passing cases. The same four failures and two errors
reproduced against the unchanged parent commit in an isolated test directory.
The launcher follow-up passed 20 artifact, staging and mutex tests. A targeted
87-test Django run had two non-passing managed-page subcases, both reproduced
on `175cd6ee`. The synthetic PostgreSQL rehearsal also passed with the
deployment mutex, a live child process, and an `on_commit` callback checking
the database fence. A separate run of all 23 health and retention tests passed.

At the production and staging origins, the two follow-up probe windows
23:03:35–23:04:39 and 23:24:34–23:25:40 UTC each returned 20 successful
production signup, production readiness and staging readiness responses with
zero errors. The second window overlapped the representative online capture.

### Representative-volume online capture and restore

The rehearsal loaded the complete existing staging database and captured media
from `backup-20261206T162536Z-65a2865e` into a disposable source. It separately
copied and hash-verified the read-only staging reference tree of 156,157 files
and approximately 15.4 GiB, including the installed game and decompile. It also
copied the staging leaderboard root, which was empty, and seeded a small test
leaderboard asset. The isolated release, protected configuration and
dependency-version inventory were included. The original hosted staging
registration gate and credentials stayed untouched. Signup was enabled only
in the disposable database and delivery stayed in memory.

The representative candidate on release inventory `1a5a1f7c99d3` published
its coordinated manifest at 23:30:31 UTC. All 178,234 manifest entries were
verified. Capture plus package verification took 465.20 seconds, including
the deliberate test hold on a synthetic PostgreSQL table. The 25 signup and
25 liveness checks passed while the capture fence was held. Signup committed
in 0.59 seconds and the source had five accounts versus four in the restored
snapshot. Avatar upload and delete returned HTTP 503 under the fence; the
delete succeeded afterward.

The isolated restore took 875.50 seconds from archive restore through file
verification and application checks. All 5,147 populated database-to-file
relationships resolved. The recovered reference and decompile build both
matched `26486631`. The recovered release served signup, liveness and rebuilt
static files on loopback, and its seeded account signed in. Outbound network,
provider actions and background workers were suppressed for the restore of
existing staging data. These timings apply to this isolated volume and exclude
source preparation and cleanup. The disposable PostgreSQL instance exited,
and its protected scratch directory was removed after verification.

All hosted backup and integrity tasks remained enabled and returned zero on
their last runs. The live and staging checks completed at 23:35 and 23:15 UTC,
respectively. Next scheduled captures remain 7 December at 04:20 UTC live
and 04:00 UTC staging.

### Reproduce the checks

Run the following using the staging virtual environment and a permitted scratch
parent. Both modes create a protected temporary directory and a separate
PostgreSQL instance on an unused loopback port. The existing-package mode
copies and verifies the latest staging package and starts the release named
in its manifest. It leaves the package configuration inert, blocks outbound
Python connections and subprocesses before application startup, uses an
in-memory email backend and leaves workers off.

```powershell
$python = 'G:\RatRace_Staging\venv\Scripts\python.exe'
$scratch = 'G:\RatRace_Staging'
$pgBin = 'G:\RatRace_Staging\postgres\runtime\pgsql\bin'
& $python scripts/rehearse_online_backup.py --scratch-parent $scratch --pg-bin $pgBin
& $python scripts/rehearse_online_backup.py --scratch-parent $scratch --pg-bin $pgBin --existing-backups 'G:\RatRace_Staging\backups'
& $python scripts/rehearse_online_backup.py --scratch-parent $scratch --pg-bin $pgBin --representative-backups 'G:\RatRace_Staging\backups' --reference-source 'G:\RatRace_Staging\reference' --leaderboard-source 'G:\RatRace_Staging\leaderboard'
```

The hosted launcher refuses capture unless the serving web and worker have the
same release and runtime, match their current protected environments and report
coordinated readiness. It refuses unexpected parallel writer processes. The
read-only preflight against current staging rejected the mixed web/worker
releases as expected. Before adoption, deploy both coordinated writers and
rehearse the exact hosted configuration. Ad hoc file changes to shared assets
must participate in the same installation mutex or writer fence.

The reference installation and decompile tree are retained in a coordinated
package. Reacquiring an exact Steam build and reproducing decompiler output
would otherwise depend on the external depot, tool versions and inputs.
Generated leaderboard packages are retained alongside database job records
because the current leaderboard can change and an earlier published package can
be needed for reconciliation. The rehearsal's staging leaderboard directory
was empty before the synthetic test file was added. Static files are rebuilt
from the backed-up release. Steam authentication cache and provider credentials
outside the protected deployment environment remain environmental prerequisites.

The hosted task audit found one enabled application web task and one worker in
each environment, plus proxy, backup/check and retention-preview tasks.
The latter only read or maintain their protected artifact roots. No separate
scheduled application file writer was found. Direct presentation import holds
the writer fence outside its database transaction, presentation export and
deployment-check write probes acquire a shared fence, and raw leaderboard
snapshot writes require it. Hosted Python launchers suppress bytecode writes
into an immutable release when coordination is enabled.

## Coordinated backup recovery verification

A controlled backup test verified that the maintenance page remained
available while writers were paused and that normal service resumed
after the web and its worker were healthy. Continuous checks found
no unexpected responses. Public release controls were preserved.

The initial archive attempt stopped because a required permissions
helper was missing from the bundle. The helper was installed and
verified on a disposable folder. The approved retry completed, and a
separate integrity check verified the new backup after service recovered.

The new package restored into a separate disposable database. The
rehearsal verified the archive, media and protected configuration,
including offline decryption of stored credentials. Application and
worker-heartbeat readiness checks passed with external network access,
job execution and email disabled. The isolated database was stopped
and its disposable copies removed after recording the verification.
Public release controls were preserved throughout.

## Recurring live package restored in isolation, 2 December 2026

OSWALD restored `backup-20261202T042005Z-3d9af073`, the first regular 04:20 GMT
capture on live release `1528835`. Capture completed at 04:20:30, retention
preview passed at 05:20:01, and the hourly check at 12:35:03 verified the same
5,160 entries. All three Task Scheduler results were 0. The package passed
another full manifest check immediately before restore.

The new protected target was `G:\RatRace_LiveRestore_20261202T125423`, with
PostgreSQL bound to `127.0.0.1:55446`. The archive restored in a single
transaction. All 5,155 media files matched their hashes, and the empty
private-avatar tree matched its manifest. A fresh SCRAM application login had
CRUD and sequence access to the application schema, no schema creation or
cluster administration, and no access to the three inactive schemas. An
incorrect password was rejected. The archive's original roles and grants
were not restored.

Matching release code found 34 applied migrations and none pending. Six
encrypted provider records and four streaming tokens decrypted offline.
The restored Steam source recorded installed and decompiled build
`26486631`, with approved catalogue 42.22 review 1. The offline YouTube
sanitizer was exercised with zero connections, cached entries or revocation
jobs before and after. A non-empty sanitizer case remains covered by the
separate staging rehearsal below.

In-process requests returned HTTP 200 for home, About, Privacy and liveness.
Signup returned the construction HTTP 503. The actual idle worker command
produced readiness HTTP 503, then 200 for the matching release, then 503
after cooperative stop. It ran with external network and tool launches
blocked, email pointed at a dummy backend, and publishing off. No web listener
was started. The isolated cluster and its listener were stopped and verified
absent. Live and staging stayed ready on their original builds with identical
process IDs. The protected target retains `receipt.json` and `rehearsal.py`.

This rehearsal verifies local restore and idle readiness. It does not validate
provider grants, execute queued jobs, reconstruct the game/decompile or cached
Steam session, prove recovery after host loss, or establish a recovery-time
commitment. Reconcile current deletion and revocation work before reopening
any recovered service.

## Live scheduled maintenance, 2 December 2026

OSWALD uses the protected `G:\RatRace\backup-operations\live-v1` bundle.
Install from that bundle in Windows PowerShell with
`Install-RatRaceLiveBackup.ps1`. It registers these Task Scheduler tasks as
SYSTEM with highest privileges and ignores overlapping instances. The runner
also shares one mutex across capture, check and preview.

| Task | Europe/London schedule | Purpose |
| --- | --- | --- |
| RatRaceLiveBackup | Daily at 04:20 | Stop the two verified live application trees, capture and verify the package, then resume live and check readiness |
| RatRaceLiveBackupCheck | Hourly at :35 | Verify the newest complete package against its manifest and enforce a 30-hour freshness limit |
| RatRaceLiveRetentionPreview | Daily at 05:20 | Count eligible recurring backup packages and closed live routine logs, with deletion disabled |

The installer can add one-time Task Scheduler triggers for initial acceptance.
Receipts live in `G:\RatRace\backup-operations`; Application events 4100 and
4101 use source `RatRaceLiveMaintenance`. Coordinate operator deployments
outside the capture window. A capture uses the live web and worker task
definitions to resolve the current release and protected environment, and
requires an idle application database after stopping the writers.

Task Scheduler triggered the first capture at 01:28:45 GMT and recorded
result 0. The 01:29:40 receipt and event 4100 confirmed capture and restored
live readiness. Package `backup-20261202T012904Z-0e7c07d1` passed 5,160 manifest
checks. The PostgreSQL archive table of contents included provider records and
the Steam source, catalogue review, artwork job and catalogue entries. The
separate scheduled check started at 01:31:45 and confirmed the same manifest
at 01:31:47. The preview started at 01:32:45 and reported zero eligible
packages or logs at 01:32:46. Both returned 0 and logged event 4100. These
were time-triggered acceptance runs. The recurring triggers remain enabled.

Packages cover PostgreSQL, protected configuration and provider encryption
keys, live media including catalogue artwork, and private avatars. Steam
reference and catalogue records are in PostgreSQL. The installed game, Java
decompile tree and cached Steam session are outside the package. Recovery
requires reauthentication and reconstruction of the matching reference if
those files are lost. The packages are on the same host. The first recurring
package passed the isolated rehearsal above. Follow the recovery gate
below before any restored application can access providers.

## Executed isolated YouTube recovery rehearsal, 29 November 2026

Passed for the active application schema using current recovery code. Source
backup `backup-20261129T091752Z-392a3c25` contains release `2b0827f` data.
Protected receipt on OSWALD:
`G:\RatRace_Staging_YoutubeRestore_20261129-092615_ee54d63e\receipt.txt`.

- All 5,161 manifest entries verified; database and files restored separately
  from active staging into `ratrace_youtube_restore`, loopback port 55440.
- Restored schemas: `public` and inactive `rr_staging_prebaseline_570ca25`.
- In `public`, the restored snapshot contained 1 YouTube account, 20 cached
  videos and 0 revocation jobs. A clearly synthetic job was added only inside
  the isolated copy. Preview before apply: 1 account, 20 videos, 1 job.
  Preview after guarded apply: zero for all three counts.
- 191 data integrity checks matched. A synthetic approved RR1 submission
  retained its video ID, offsets, review note and result after sanitization.
- Provider calls were blocked and none attempted. No application service or
  worker was launched against the restored data. Restore-only permission was
  removed, and temporary PostgreSQL process/listener absence was verified.
- Current staging inventory before/after: zero pending closure requests and
  zero revocation jobs. Eury stayed connected with 20 cached videos, RR2 off,
  and staging ready on `061a1267`. Live and billing untouched.

Limitation: the inactive rollback schema still contains one historical YouTube
connection outside the sanitizer's configured `public` scope. It remains inert
in the stopped copy. Exclude or reconcile it before any recovery that activates
that schema. Original database owners/grants were outside this rehearsal.
This is evidence for isolated recovery and the sanitizer, not authorization to
reopen a restored service or proof of an automatic deletion-reconciliation ledger.

The first isolated launcher waited after database startup; that cluster was
stopped and the successful rehearsal used a fresh protected destination.

## Mandatory YouTube recovery gate (29 November 2026)

A backup contains historical credentials and deletion state. Do not start the
web service, worker, scheduler or outbound provider access against restored
configuration until the following offline steps are complete:

1. Restore only into a new isolated target. Verify backup integrity and apply
   the current schema using restore-only settings, including migration 0002.
   Do not copy the active deployment's database target into those settings.
2. Record and preserve current deletion requests and pending revocation work
   from the pre-restore service in protected incident evidence. If that state
   is unavailable, keep reopening blocked until recovery review resolves it.
3. Preview `manage.py sanitize_restored_youtube`. Verify the database target
   independently. Enable `YOUTUBE_RESTORE_SANITIZATION_ALLOWED=True` only in
   that isolated settings module, then run the command with
   `--apply --isolated-restore`. Remove the setting afterwards.
4. Preview again and require zero restored YouTube connections, cached videos
   and old revocation jobs. The command never calls Google. Participants must
   reconnect after recovery; submitted video references and results survive.
5. Reconcile the protected current deletion requests before reopening. Do not
   blindly replay backup revocation jobs: they can revoke newer grants. Pending
   current revocations require operator review and controlled requeue or manual
   resolution against current Google grants. Do not discard unresolved requests.
6. Reapply other account closures, evidence redactions and file deletions that
   occurred after the backup. The YouTube sanitizer does not perform these.
   Verify release gates and permit traffic only after the recovery review passes.
7. Inventory every restored schema, including inactive rollback schemas. The
   sanitizer uses the configured application schema; it does not sanitize all
   schemas in a PostgreSQL dump. Keep historical schemas inaccessible to the
   application, and exclude or reconcile their credentials before any activation.

This is an operator-enforced restore gate, not an automated deletion ledger.
The 29 November hosted rehearsal below exercised the safeguard in an isolated
copy with provider calls blocked. Its inactive rollback-schema caveat remains
part of the recovery gate. Never sanitize active staging or live.

Backups expire after 30 days through `host_artifacts.py`; hold markers suppress
expiry and therefore need explicit review. Downloaded participant exports are
user-controlled copies. Neither a held backup nor a downloaded export should be
represented as erased by ordinary connection cleanup.


## Executed coordinated staging restore, 26 November 2026

The owner authorized an isolated restore of the existing staging package.
OSWALD restored it into a new protected destination on PostgreSQL 18.4,
`127.0.0.1:55434`, database `staging_restore_rehearsal`. The rehearsal took
71 seconds, starting at 23:35:08 GMT. This is snapshot recovery evidence,
not a full application recovery-time target or launch approval.

- Source: `G:\RatRace_Staging\backups\backup-20261125T194208Z-dfa0f023`.
  This is the coordinated paused-writer capture from 25 November, release
  `f079ead`; it predates later staging migrations and interactive test records.
- New destination: `G:\RatRace_Staging_Restore_20261126-233508`.
  Non-secret evidence is in `receipt.txt` and `package-verification.txt` there.
- All 9,595 manifest entries matched source before/after and restored copy,
  including 9,572 media files, zero private files, the dump and protected config.
  Protected configuration matched byte-for-byte and remained inert. Destination
  ACLs were restricted, including the copied configuration.
- All 806 archive catalogue entries and 171 migration records matched.
  Restored baseline counts included 5 accounts, 211 RR 1 runs, 211 RR 1
  submissions, 31 RR 2 submissions and 2 Workshop records. No unvalidated
  constraints were found. Three streaming-account rows were restored.
- No application, mail, provider integration, worker or scheduler was started
  against the restored data. Original database ownership/grants and credential
  decryption were not tested. Restored rows alone do not prove usable tokens.
- The temporary cluster was stopped; its process and listener were verified
  absent. Artifacts were retained. No wipes, deletions or deployments occurred.
- Staging `80b4309` and live `6582cc4` remained ready before and after;
  existing services and tasks were unchanged.

This closes the isolated database/files/configuration restore gap for this
specific staging snapshot. Off-host recovery is a future improvement under the
owner's accepted host-loss risk. Credential decryption, original
ownership/grants, monitored recurring captures, accepted data-loss/recovery-time
targets and retention scheduling remain open. A restore of this older snapshot
cannot preserve writes accepted after capture; a real recovery needs explicit
reconciliation of later submissions, deletions and redactions.

## Executed file recovery result, 25 November 2026

OSWALD separately copied and restored live media/private/configuration to NEW
restricted directories. All 43 media files matched SHA-256 across source before
and after capture, backup and restored copy. Private avatar/reference/decompiled
directory structures matched, with zero files. Protected `acceptance.env`
matched byte-for-byte; both required key settings were present. Capture and
restore directories passed ACL checks. No app/provider used the copied config.

- Capture manifest: `G:\RatRace\backups\files-rehearsal-20261125-190240\file-manifest.txt`.
- Restore receipt: `G:\RatRace_File_Restore_20261125-190240\receipt.txt`.
- All three worker queues were empty before/after. This supports file stability,
  not a guarantee of an atomic cross-store snapshot.
- Live had zero streaming-account rows; real credential decryption is untested.
- Nine operational logs were inventoried separately and excluded from capture.
- Both environments still reported ready on their original releases. Only new
  restricted artifacts were created; existing application state was unchanged.

This file capture and the earlier database dump are separate recovery proofs.
These separate live captures do not establish a coordinated live rollback point.
The later coordinated staging restore is documented above.
Recurring backup, 30-day backup expiry and 90-day routine-log expiry remain open.

## Executed database-only result, 25 November 2026

OSWALD completed a fresh PostgreSQL 18.4 custom-format live dump and isolated
restore after the owner continued the work. Live and staging application data,
configuration, services and tasks were not changed. Only new restricted backup
and rehearsal artifacts were created. This is database-only recovery evidence,
not a coordinated media/configuration recovery point or candidate deployment.

- Dump: `G:\RatRace\backups\db-rehearsal-20261125-185122\database.dump`,
  232,310 bytes, catalogue validated (`archive-toc.txt` alongside).
- SHA-256: `3FF8224B7F1B56B19A93415305D909561CBBF9330140E7D13BE2101E2B5A8FBC`.
- New capture/initial rehearsal directories had inheritance disabled and access
  restricted to SYSTEM, Administrators and `OSWALD\admin`. The retry used the
  same restricted-storage requirement and a fresh target.
- Initial `G:\RatRace_Restore_Rehearsal` started on loopback port 55432, but
  inherited launcher output kept the command blocked. Only that new cluster
  was stopped; its PID file/listener disappearance was verified. Files retained.
- Successful retry: `G:\RatRace_Restore_Rehearsal_20261125-185423`.
  Redirecting launcher output to files resolved the hang. Non-secret receipt:
  `G:\RatRace_Restore_Rehearsal_20261125-185423\receipt.txt`.
- Restore matched all 129 migration records, audited aggregate counts and the
  seeded Workshop row fingerprint. Accounts, RR 1 runs/claims/submissions,
  RR 2 submissions and Workshop votes were zero. Source pre/post capture checks
  matched for those audited records; this is not a claim of full-table equality
  for changing runtime heartbeat state.
- The successful temporary cluster was stopped. Process, PID file and port
  55432 listener were verified absent. Both attempt directories and dump remain.
- Media, protected configuration, credential decryption, original database
  ownership/grants, off-host recovery and new candidate migrations were not tested.

The preparation below is retained as the plan and historical baseline. Its
unexecuted statements are superseded only for the database-only scope above.
Never reuse either existing rehearsal directory as an empty target or delete it
without a separately reviewed cleanup scope.

Baseline clarification: the single live Workshop row referenced below is the
required challenge-mod catalogue entry seeded by `0024_workshop_mods` (Workshop
ID `3554864233`). It is not a user submission. Live has zero accounts, participant
Workshop submissions, pending requests and votes. Restore comparisons may use
the seed row as an integrity check, not as proof that real intake has occurred.

Prepared 25 November 2026 from OSWALD inventory chat
`01a2139d-010f-7bf2-8277-5ac2e96d3fc8`. Original plan follows; see the executed
database-only result above for the later bounded backup/restore work.

## Verified preparation

Later elevation check resolved task visibility: the owner launched the actual
desktop executable elevated with `--do-not-de-elevate`. Desktop/backend and
approved unsandboxed commands retained High integrity, while sandboxed commands
remained restricted. All four tasks are enabled/running as SYSTEM, with 30-second
boot delay and 999 one-minute restart attempts. Live targets `6582cc4` (also an
enabled time trigger); staging targets `f079ead`. Actual restart/reboot recovery
and recurring backup/retention scheduling remain untested. This supersedes the
earlier task Access denied observation below.

- Live PostgreSQL 18.4: `127.0.0.1:5432`, database `ratrace`, service
  `RatRacePostgres`, data directory `G:\RatRace\postgres\data`.
  Staging uses `5433`, `RatRaceStagingPostgres` and
  `G:\RatRace_Staging\postgres\data`. Neither is a restore destination.
- Both installations have 18.4 `pg_dump` and `pg_restore`.
- Live database: 13.2 MB; media: 7.0 MB, 43 files. Staging database: 41.0 MB;
  media: 10.2 MB, 9,572 files. Both private avatar directories had zero files.
  G: had 283.8 GB free; C: had 56.8 GB free. Reference/decompiled data size
  and required log scope remain unmeasured.
- The live environment file explicitly grants SYSTEM, Administrators and
  `OSWALD\admin` access. Application secret and token encryption key are configured.
  Parent config/private/backups directories inherit broader local Users access.
  New capture and rehearsal roots need restrictive ACLs before copying data.
- Direct queries for all four expected web/worker tasks returned Access denied
  in the medium-integrity session. Installer source defines SYSTEM startup tasks,
  a 30-second delay and one-minute failure retries. Installed task definitions
  still need elevated read-only verification. Do not classify them as missing.
- No recurring live backup/pruning job is verified. Rolling backup retention
  policy is 30 days. This rehearsal does not authorize deleting old backups.

## Proposed destinations

### Elevated follow-up findings

The later elevated audit found no Rat Race scheduled task or service for recurring
database capture, 30-day backup expiry or 90-day log expiry. External or indirectly
named facilities remain possible, so this is not proof that no backup exists.
Live web/worker tasks also repeat every minute indefinitely from 18 October,
with `IgnoreNew`. Their origin was not established from the release installer.
Any future stop plan must prevent these triggers from relaunching writers;
no task changes are part of the present preparation.

Verified live tools are `G:\RatRace\postgres\runtime\pgsql\bin\pg_dump.exe`
and `pg_restore.exe`, version 18.4. Media totals 6,975,803 bytes in 43 files;
logs total 20,403 bytes in nine files. No files were observed at configured
`G:\RatRace\private\avatars`, `G:\RatRace\reference` or `G:\RatRace\decompiled`.
Database credentials are present in protected `config\acceptance.env` and can
be supplied to the child process without command-line disclosure. Do not echo
the file or persist credentials in a generated runner or report.

Maintenance exempts loopback requests. The worker writes heartbeats and can
claim reference, catalogue and artwork jobs. All three queues were empty at
inspection. Heartbeats alone do not invalidate a PostgreSQL snapshot, but an
empty queue is not a guarantee that file-changing jobs will remain absent.

Proposed bounded capture: retain maintenance, agree no loopback admin requests,
direct data edits, job submissions or media/config changes for the duration;
recheck queues, and compare file/config manifests across capture. Stop and
classify the result as database-only if cross-store consistency cannot be
established. Manifest equality is supporting evidence, not a substitute for
controlling writers. No service stop is required merely for heartbeat writes.
The restore root and port were rechecked unused; repeat checks at execution.

Capture into a new timestamped child under `G:\RatRace\backups`, protected before
data is written. Keep protected configuration out of ordinary report artifacts.
A same-volume backup supports rehearsal but not recovery from host/disk loss;
an independently protected off-host copy is a future improvement. The owner
accepted local-only host/storage-loss risk on 26 November.

Restore into a separate cluster rooted at `G:\RatRace_Restore_Rehearsal`, database
`ratrace_restore_rehearsal`, on loopback `127.0.0.1:55432`. The directory was absent,
the database name unused on both existing clusters, and the port unused/not
IPv4-excluded when checked. Recheck immediately before execution, including
resolved paths/reparse points. Fail if the root exists, never wipe or reuse it.
Use separate credentials and no new service or startup task.

## Reviewed sequence, not executed

1. Record the exact capture ID, source database identity, running release,
   executable paths and versions. Verify destination permissions and space.
2. Establish a consistent capture window. Maintenance mode does not hold worker
   or administrator writes. Identify all writers and coordinate a write hold
   or supported snapshot covering DB/media/private/configuration state before
   declaring a coherent rollback point. A service stop is not assumed authorized.
   A PostgreSQL dump alone is internally consistent; an independent file copy
   is not automatically consistent with that database snapshot.
3. Use verified PostgreSQL 18.4 `pg_dump` with custom format and explicit source
   host `127.0.0.1`, port `5432`, database `ratrace`. Supply credentials securely,
   never in logged command arguments. Record return code, timestamps and hash.
   Do not substitute a copy of the running PostgreSQL data directory.
4. Capture media/private files and matching protected configuration/keys with
   manifests and ACL evidence. Record release/dependency versions. Scope reference
   outputs and required logs explicitly. Keep SteamCMD session secrets outside
   ordinary application backups. Never publish secret values or file contents.
5. Initialize only the new independent cluster, bind it to loopback, and inspect
   the dump catalogue. Restore into its empty database with explicit port `55432`
   and `pg_restore --exit-on-error --single-transaction --no-owner --no-privileges`.
   Use a role capable of restoring the archive. These flags intentionally do not
   reproduce production grants/ownership; verify those separately before claiming
   full production recovery. Never use drop/clean against an existing cluster.
6. Keep application, workers, public tunnel and outbound integrations disconnected.
   Verify SQL/files first. Do not load the unchanged live environment file into
   an app: it still points to live database/storage/providers. Later app testing
   requires separately reviewed isolated configuration and suppressed integrations.
7. Compare migration ledger and aggregate counts with the captured baseline.
   Privately compare the live Workshop row's key and full row fingerprint and
   report only pass/fail. Current live baseline is one Workshop record and zero
   accounts/RR 1/RR 2 submissions. Reconcile at capture time; independent counts
   taken during writes are not a reliable snapshot baseline.
8. Verify media/private manifests, permissions and key preservation. Distinguish
   key presence from a successful safe offline decrypt test, and record whether
   encrypted records existed. Before any restored data returns to live, reconcile
   later deletions/redactions and accepted writes so recovery neither resurrects
   removed identities nor silently discards newer submissions.
9. Record a non-secret receipt: versions, times, hashes, restore/comparison results,
   duration and gaps. Leave cleanup/pruning separately scoped. Successful restore
   is not deployment approval or proof of candidate migration preservation.

Do not invoke the inspected staging deployment helper simply to make its backup:
it also changes configuration and replaces tasks. No standalone complete live
backup/restore runner has been verified. Exact executable paths, credential
mechanism, capture window and reference/log scope remain execution preconditions.

Accept the rehearsal only after a fresh archive restores without errors into the
independent cluster, data/file baselines match and secrets remain protected.
Then separately test the immutable candidate's populated upgrade and PostgreSQL
concurrency behavior. Fresh-install testing and RR 1 handover remain distinct.

## Isolated ownership and credential verification, 27 November 2026

OSWALD restored a verified staging backup from release `39a358b9` into a new
protected environment at `G:\RatRace_Staging_AccessRestore_20261127-180339`,
using an isolated PostgreSQL cluster on loopback port 55437. Archive ownership
and privileges were enabled during restore, rather than bypassed with
`--no-owner` or `--no-privileges`.

- Owners and ACLs matched current staging across 520 public relations, indexes
  and sequences; the public schema also matched. This is comparison with current
  staging metadata, not proof that cluster-role definitions were backed up.
- The archive had no explicit ACL or default-privilege entries. The rehearsal
  reconstructed the database owner and used a NOLOGIN application role.
- Under that role, 94 tables had CRUD privileges and 81 sequences were usable.
  Representative reads and writes passed; the test insert was rolled back.
- All three access tokens and three refresh tokens decrypted offline in memory
  with the backed-up encryption key. No plaintext credentials were printed or
  saved, and no providers were contacted. Decryption does not prove that tokens
  remain valid with their providers.
- The isolated cluster was stopped and its listener verified gone. Protected
  artifacts and `verification.txt` were retained. Staging and live remained
  ready on their original releases; no application deployment was performed.

Remaining recovery limits: cluster roles, passwords and memberships are outside
this database archive. Reconstructing a NOLOGIN role and testing its privileges
is not a restored application-login test. Document and rehearse login-role
provisioning and full isolated application recovery before claiming complete
recovery. No email, provider refresh or public application exposure is needed
for those checks. Off-host protection remains an accepted future improvement.

## Isolated application login recovery, 27 November 2026

Successful receipt:
`G:\RatRace_Staging_LoginRestore_20261127-180801\verification.txt`.
The isolated cluster used loopback port 55438 and matching `39a358b9` code.

The rehearsal recreated the database owner and a non-superuser LOGIN role
separately from the archive, with a fresh private SCRAM password. Archive
ownership and grants were retained. PostgreSQL rejected an incorrect password,
and Django successfully authenticated over TCP using the isolated credential.
This proves explicit role provisioning, not recovery of original role passwords
or memberships from the backup. Keep provisioning as a separate recovery step.

Django verified 190 consistent migration records with none pending. In-process
requests to `/`, `/mods/` and `/health/live/` returned HTTP 200; the Workshop page
contained the restored required mod. A sequence-backed insert succeeded inside
an isolated transaction, was rolled back and was verified absent afterward.

The initial smoke setup omitted the restored branding files. A fresh retry
verified and restored all 9,572 media files before rendering the pages; that
successful run took 43 seconds. This is a bounded rehearsal duration, not an
end-to-end recovery-time commitment. Restore the database, protected configuration
and media together before attempting application page verification.

The isolated cluster was stopped and its listener verified gone. No provider,
email, worker or public web service ran. Staging and live remained ready and
unchanged; artifacts were retained. Worker-dependent readiness and complete
service recovery remain outside this check, as does provider-side token validity.

## Isolated worker recovery, 27 November 2026

Receipt: `G:\RatRace_Staging_WorkerRestore_20261127-181139\verification.txt`.
The rehearsal used matching `39a358b9` code, a reconstructed non-superuser
application login, isolated storage and PostgreSQL on loopback port 55439.

The actual worker produced the following readiness transitions:

| State | HTTP readiness | Evidence |
| --- | --- | --- |
| Before startup | 503 | No heartbeat in the restored snapshot |
| Worker running | 200 | Two matching-release heartbeats, 15 seconds apart |
| After cooperative stop | 503 | Worker removed its heartbeat |

All other readiness checks passed throughout. Four job queues had no active
work before startup and their status counts matched afterward. Publishing was
disabled; rehearsal guards blocked provider network calls and worker tool
launches. These guards limit this proof to idle worker recovery and readiness,
not external job execution. Heartbeats and readiness results were real.

The logger exited 0 and sealed its streams with matching hashes. The run took
28.5 seconds. The isolated cluster was stopped and no rehearsal processes or
listener remained. Staging and live stayed ready on their original releases.
Artifacts were retained. Stale and wrong-release heartbeat cases were not
exercised in this run; neither was provider-side credential validity.

This closes the worker-dependent readiness gap from the preceding isolated
application rehearsal for the tested recovery path. It does not establish an
end-to-end outage recovery-time commitment or authorize production activation.

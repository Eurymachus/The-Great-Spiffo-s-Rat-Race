# Production Deployment Contract

## PowerShell preflight before Live maintenance

Run the following in the deployment PowerShell version against the final handoff
script and any generated PowerShell helpers after all substitutions. Supply their
paths in `$scriptPaths`. Stop on failure and repeat after edits.

```powershell
& ./deployment/windows/Test-RatRaceDeploymentScript.ps1 -Path $scriptPaths
```

Use `$homepageResponse` for the homepage probe. PowerShell treats `$home` as
read-only `$HOME`, which interrupted the pre-reopen checks for `ba9b54be`.
This static check complements the runtime readiness and data checks.

## Live coordinated web and worker handoff (7 December 2026)

The guarded paired handoff verified rollback package
`backup-20261206T042023Z-dd2d8d5e` and an empty migration plan. Candidate
`c387c8ef` used the active release-specific Python runtime and preserved
the signup email correction flag and release controls. The candidate
web started on idle port 8000 before the singleton worker changed. The
live proxy stayed on 8013 for both hostnames and selected port 8000 only
after candidate readiness passed. The previous web on 8014 exited
cooperatively. Both selected writers reported coordination enabled.

Public probes from 00:56:08 to 01:00:09 UTC recorded 180 successful
signup responses on each hostname, with no signup failures. Readiness
returned three HTTP 503s from 00:58:47 to 00:58:50 UTC during the 8.95-second
worker transition and slot selection. It recovered on the new web.
No maintenance route was selected.

For a paired code rollback, use the task XML saved under
`G:\RatRace\backup-operations\paired-deploy-c387c8ef-9e2e3258` while
holding the live maintenance mutex. Restore the previous singleton
worker, start and verify the old web on 8014, then select that slot before
draining the candidate. The handoff made no schema changes. If the old
writers are returned to service, scheduled capture must also return to
maintenance `Capture` mode until coordinated writers are restored.
The long-path-capable verifier remains necessary for existing online
packages.

## First live no-maintenance web handoff (3 December 2026)

At 23:29:53 GMT the public proxy began serving the staging-rehearsed
web release `543a572` on `RatRaceWebAlternate`, port 8011. The original
`715d2fd` singleton worker kept its process and heartbeat. The candidate
had no migrations, dependency updates, static asset changes or
release-setting edits. The previous web on port 8000 drained and sealed
cleanly. Its task is disabled with its release and environment intact.
For a compatible code rollback, re-enable and start that task while
8011 serves, verify `715d2fd` readiness, then select 8000 through the
proxy. No database restore is needed for this code rollback.

The live observer recorded 580 public probes over 144 seconds, including
91 seconds after the first candidate readiness response. All returned
their expected statuses, with zero branded maintenance responses and
zero 502s. P95 latency was 236 ms. Outside preview, signup and both RR1
ranking pages returned the normal construction 503. The complete
release-control record including IP preview and its allowlist matched
the preflight snapshot. Staging was unchanged.

The slot-aware backup check passed with 8011 selected at 23:31:05 GMT
against `backup-20261203T222101Z-5a3eacbd` (5,160 entries).
Direct and proxied readiness both reported `543a572`. No live capture
or application rollback was performed. Scheduled capture and recovery
from the alternate slot remain separate from this verification.

## Live slot-aware backup bundle (3 December 2026)

Live backup actions now use the protected
`G:\RatRace\backup-operations\web-slots-d68c89f` bundle. It uses the
slot-aware implementation reviewed in staging. The previous bundle and
the original capture, check and retention-preview task XML are retained
for rollback. The task triggers, principal and settings were compared
before and after changing the actions. Retention remains report-only.

The installed resolver selected `RatRaceWeb` on port 8000. The web
reported ready directly and through the persistent proxy on 8010. The
installed resolver also passed an isolated test for the alternate task
on port 8011, and rejected maintenance and unknown ports. The scheduled
integrity check passed at 22:55:03 GMT for
`backup-20261203T222101Z-5a3eacbd` (5,160 entries). The scheduled
retention preview passed and reported deletion disabled.

This was a tooling-only installation. Live and staging remain healthy
on `715d2fd` with their original web and worker process identities.
Construction, public release gates and IP previews were preserved. No
live backup capture, alternate origin switch or application deployment
was performed. The next eligible web-only release can use the standard
handoff with a reviewed worker-compatible candidate and an acceptable
verified checkpoint. The first live alternate-slot handoff and later
scheduled capture recovery from that slot remain production checks.

## Live IP preview release (3 December 2026)

Live runs `85c6550` on web port 8000 through the existing proxy on 8010.
The reviewed staging build adds the reusable IP preview controls.
Migration `administration.0007_releaseconfiguration_ip_preview` applied
atomically after checkpoint `backup-20261203T214859Z-ae9f0780` verified
5,160 entries. The migration starts the new setting off with an empty
list. The cutover compared existing release controls, provider records
and accounts before reopening the usual construction traffic.

The branded maintenance window ran from 21:48:54 to 21:49:32 GMT.
The first 564 continuous public samples included 152 expected
maintenance responses and zero unexpected responses. Live web and the
singleton worker passed full readiness. Staging remained healthy on
`85c6550` through its original listener on port 8002.

The apex-only Cloudflare rule adds the production ingress proof and
overwrites a forged caller value. Direct requests with a missing or
forged proof were refused. A proof on another apex route authenticates
ingress only. The application still checks the exact IP and each
feature's Admin preview flag. The temporary verification web was drained
and the regular origin stayed in service on slot 8000.

The operator enabled IP preview for the two owner-confirmed addresses.
Construction and Registration Admin preview were already selected.
Existing per-feature previews and public gates were preserved. Both
addresses returned the normal signup age gate with private, no-store
when sent through the live proxy under controlled ingress headers.
A real public Cloudflare request from outside the allowlist returned
the construction 503 with no-store. No account or email was created.
The www path still redirects to the apex and preserves the query.
The scheduled integrity check passed again at 21:55:49 GMT.

## Standard Windows deployment process

Live Cloudflare ingress uses the persistent `RatRaceOriginProxyExtension`
task on loopback port 8013 with web 8014 selected. The previous
`RatRaceOriginProxyParallel` task on 8012 and web 8000 are disabled but
can be restarted for rollback. The older proxy 8010 and web 8011 have
also exited and their tasks are disabled. Proxies 8010 and 8012 share their legacy
selector. The extension has a separate selector. Staging ingress uses the supervised parallel proxy on
8009 with 8007 retained for rollback, and uses extension web slots 8006
and 8008. Start and verify 8006 before routing staging back to 8007.
Keep the proxy running through application releases.
Live handoff and coordinated backup tools resolve the active proxy from
the connector's two live hostname routes and confirm its task and process.
They stop before changing the web slot when the routes disagree.
The updated backup runners resolve the selected web task from protected
proxy state and use its configured port for recovery readiness. An
installed backup bundle predating this change still assumes the original
slot. Live and staging now use slot-aware bundles. Verify capture recovery
after moving an environment to an alternate steady-state origin.

### Choose the release path

| Change | Standard path |
| --- | --- |
| No database changes | Prestart candidate web on the idle slot. Confirm runtime and session compatibility, static asset availability, the rollback checkpoint and a singleton worker transition. Switch only after full candidate readiness. Use maintenance if the checkpoint requires a writer pause or the worker or infrastructure transition prevents acceptable service. |
| Backward-compatible additive migration | Online deployment is an option only after testing the actual PostgreSQL version, migration SQL and locks, representative data volume and backfill, and old and new application and worker reads and writes against the expanded schema. Check the lock budget and abort/recovery procedure. If compatibility or bounded locking is unproven, use maintenance or split the change into compatible releases. |
| Incompatible schema, destructive change, data transform or infrastructure interruption | Prefer staged expand, migrate and contract releases when each step can safely coexist. Otherwise use planned maintenance. Examples include changing uniqueness semantics, code that assumes a different data shape, and replacing the only reachable listener. A rehearsal must cover the production-like upgrade and recovery path. |

A route-only proxy bootstrap is a separate infrastructure operation. Prebind
and verify the new proxy against the existing healthy listener, then change
the intended Cloudflare route while both listeners are available. Confirm
the public marker and traffic before retiring the old route or listener.
Keep the previous route value for immediate reversal. A route edit can
recover ingress but cannot undo an application migration.

### Prepare and observe every release

1. Pin the reviewed commit and compare it against the serving release.
   Review migrations, dependency pins, assets, runtime paths and process
   capacity. Prepare a separate release directory and candidate environment
   from the tested dependencies. Preserve protected settings, release
   controls and admin preview values. Confirm `migrate --plan` and
   `check_production_deployment` using the intended environment. Keep
   session keys and provider credentials in protected configuration.
2. Establish a verified rollback checkpoint. For schema or data changes,
   rehearse upgrade and restore on isolated production-like data. Record
   the package ID, manifest verification and how subsequent writes would
   be reconciled. Maintenance capture requires stopped writers. Coordinated
   online capture requires a matching fenced web and worker pair.
   A previous package is usable for a no-pause run only if its recovery
   point and coverage are acceptable for that release. Never describe
   an uncoordinated live copy as a consistent checkpoint.
3. Start continuous probes from a client hitting the public Cloudflare
   endpoint. Start at least 15 seconds before changes. Leave them running
   through the switch and for at least 30 seconds after normal traffic
   returns. The observer checks home, Privacy, readiness and the
   construction-blocked Mods route. Update the expected statuses in the
   probe if an independently authorized release changes those gates.

   ```powershell
   python scripts/observe_staging_cutover.py --origin https://tgsrr.com --seconds 300
   ```

   Size the duration for the real window or extend the observation before
   it expires. Capture JSON lines. The observer exits nonzero for any
   maintenance response as well as unexpected responses, so classify
   planned maintenance from the marker and status in the evidence.

### Handoff for a compatible release

The reusable Windows handoff entry point is
`deployment/windows/Invoke-RatRaceWebHandoff.ps1`. Use it as the
default for a compatible web-only release after the host's public proxy
route and updated backup bundle have passed a staging rehearsal. The
tool supports changes within its reviewed web-only path list and
requires an empty migration plan. It refuses changed worker code,
dependencies, migrations and static assets. Review templates for
behavior changes, verify session and database compatibility, and prepare
the exact committed candidate under the installation's `releases`
directory. The slot selector does not certify artifact provenance.

Select the exact most recent verified checkpoint and an acceptable
recovery window before running the handoff. A code rollback can switch
to the prior release against the current database while the schema and
data contract remain compatible. Restoring the backup would discard
later writes unless they are reconciled. Use planned maintenance if a
new coordinated checkpoint is required or compatibility is unproven.

The web-only path retains the existing singleton worker on its verified
release. Candidate web explicitly accepts that release's fresh
heartbeat using the protected `RATRACE_COMPATIBLE_WORKER_RELEASE`
setting. A missing, expired, malformed or unrelated heartbeat still
fails readiness. Because the worker stays running, the handoff avoids
the readiness gap between stopping an old worker and starting a new
one. A change that requires replacing the worker uses the separately
planned worker transition and its documented readiness gap.

`-Rehearse` on staging starts an intentionally broken idle-slot task,
proves the proxy refuses it, starts the valid candidate, switches
after full readiness, then restores the previous slot and drains the
candidate. Keep external probes running through the full sequence.
Staging uses proxy 8005 and slots 8002 and 8006 for this workflow.

```powershell
pwsh -File deployment/windows/Invoke-RatRaceWebHandoff.ps1 -Environment Staging -CandidateRelease $releaseId -Checkpoint $backupId -Repository (Get-Location).Path -Rehearse
```

On 3 December 2026, staging ran the public rehearsal with web and worker
initially on `715d2fd` and a candidate web on `543a572`. The purposely
broken task exited with code 1 while the old web remained ready. The valid
candidate passed full readiness with the unchanged `715d2fd` worker,
served public traffic from 22:38:36 to 22:39:06 GMT, then rolled back to
the original web. All 844 public samples returned their expected statuses.
None returned branded maintenance, 502 or an unexpected response. P95 was
247 ms and the observed maximum was 479 ms. The proxy supervisor and
slot-aware backup bundle are installed on staging. The scheduled integrity
check verified the current selected origin and proxy readiness without
taking a new backup. The production installation was untouched.

For advance preparation and for troubleshooting a handoff:

1. Start only the candidate web on the idle slot. Use
   `deployment/windows/Start-RatRaceScheduledProcess.ps1` with
   `-Process Web`, explicit `-ReleaseRoot`, `-EnvironmentFile`,
   `-PythonExecutable`, `-LogFile` and slot `-Port`. Give the candidate
   separate logs and process control. Verify the expected release at
   `/health/live/`, representative pages and assets, and candidate
   database and runtime access. Liveness alone is insufficient. Preserve
   old hashed assets and session compatibility through the drain.
2. Drain and stop the old worker before starting the candidate worker.
   Run only one worker. Check for active or queued work before the
   transition. Full `/health/ready/` requires a recent worker heartbeat
   from the same release. It can briefly fail on the old web during the
   worker exchange while ordinary pages remain available. Observe and
   report that gap. If a readiness gap or continuing writes are unsafe,
   use planned maintenance. On a failed candidate worker, return to the
   old worker if it still supports the active schema.
3. Check full candidate readiness and the exact release, then select the
   candidate. Use the release identifier reported by Django. This command
   changes the slot only if the candidate returns HTTP 200, ready status
   and the exact expected release.

   ```powershell
   $releaseId = 'candidate-release-id'
   . .\deployment\windows\RatRaceProcessHelpers.ps1
   $ingress = Get-RatRaceLiveIngressProxy 'G:\RatRace'
   & $ingress.Node $ingress.Script select $ingress.State $ingress.Port 8000 8011 8011 tgsrr.com $releaseId
   ```

4. Verify public traffic before stopping the previous web. Keep the old
   web available for a monitored, bounded drain. Requests in progress
   continue on their original slot. Check process identity, listener
   ownership and logger exit separately before stopping or replacing a
   slot. The proxy does not retry writes or support WebSocket upgrades.

### Planned maintenance and recovery

The signup email correction has a narrow online handoff path. Use
`Invoke-RatRaceWebHandoff.ps1 -SignupEmailCorrection` only for the
reviewed verification revision release. It accepts the single
nullable-column migration, bounds PostgreSQL lock and statement
waits, and leaves the old slot selected if migration fails.

The candidate verifies revisions as soon as it starts. It keeps
correction closed until the old web process has drained. A protected
file in the candidate release enables correction after that drain.
The rehearsal switch leaves the gate closed. Once corrections are
enabled, any rollback must keep revision-aware verification. The
pre-expansion release can resume before activation while revisions
are still empty.

The participant Activity column uses `-ParticipantActivity` for its
reviewed nullable timestamp migration. It uses the same bounded
PostgreSQL waits. The older web and worker ignore the new column,
and the candidate records page activity only after its schema is ready.

Open notification streams can keep a superseded web process alive after
its listener closes. If the handoff reports that the old slot did not
seal, keep correction disabled. Check the selected candidate and its
public signup response. After the request drain window, verify the old
task and its remaining connections, then stop only that out-of-rotation
process tree. Confirm the old task, listener and connections are gone
before opening the gate. Keep the serving web process and worker running.

### Planned maintenance and recovery

Select maintenance before stopping the only usable origin, quiescing
writers for a consistent checkpoint, or applying an incompatible change.
The proxy keeps serving a branded HTTP 503 with `Retry-After: 60`,
`Cache-Control: no-store` and `X-RatRace-Maintenance: 1`. This is
deliberate downtime. Keep public observation running and confirm the
response through Cloudflare before pausing services.

`rat-race-origin.mjs` loads its standalone maintenance page at startup.
Build the page into the candidate proxy directory alongside the script.
The build reuses the construction stylesheet and embeds both fonts and the
rat mark. Keep the script and generated page together when installing or
rolling back a proxy bundle.

```powershell
node deployment/windows/build-origin-maintenance.mjs <candidate-proxy-directory>
```

For a proxy update while signup is open, prestart the candidate on a
separate loopback listener and verify both normal routing and the fallback
on that listener. Restore its healthy application selection before any
Cloudflare cutover. Keep the old listener available for immediate rollback
and probe signup continuously through the route change. The existing
listener cannot pick up this change by replacing its files on disk.

The maintenance page is only served when the origin proxy has no usable
upstream. While the app is healthy, the former `/maintenance-preview/`
path passes through to the normal 404 handler. Verify the fallback on
an isolated listener with its own state file. The parallel
and canonical production proxies use the same production selection file.
Keep both listeners available for reversal while the rollout is under
observation. Retire or replace the older listener as a separate operation
after verifying that the deployment and backup tools resolve the active
listener.

For the request-drain proxy trial, staging has a parallel listener on
8007 and the existing listener on 8005. Both read the same staging
selection file. From an authenticated in-app Cloudflare session, edit
only the `dev.tgsrr.com` tunnel route from
`http://127.0.0.1:8005` to `http://127.0.0.1:8007`. Keep public homepage,
readiness, signup and admin sign-in probes running. Confirm the connector's
applied configuration before attributing edge responses to the candidate.
Use the existing staging preview to load the age gate, the signup form
and Turnstile while checking CSP in the browser. Revert only the staging
route to 8005 if checks fail. Keep both listeners running during either
direction of the switch so already-started requests retain their origin.

For a separately authorized live rollout, first check that the out-of-rotation
proxy on 8012 has no active traffic, then install the candidate there
without touching 8010. Keep both on the shared live selection file and
verify direct signup, CSP, readiness, and fallback in isolation. Change
the apex and www tunnel routes to 8012, monitor signup before, during and
after, and reverse both routes to 8010 if any gate or readiness check
fails. Verify that the connector has applied both routes and the backup
and deployment tools resolve 8012. Existing sockets stay owned by 8010.
Keep 8010 and its retired upstream running while any exchanges remain
unclassified. Never recycle the old listener just to obtain a clean
shutdown receipt.

### Independent staging extension

The extension rehearses adding web 8008 without touching staging web
8002. The normal staging proxy on 8007 retains its selector and web 8006.
The extension proxy on 8009 accepts 8006 and 8008 with its own
`origin-proxy/extension/slot.txt`. The deployment and coordinated
backup tools resolve the connector's active staging route, then resolve
the selected task from that route's supported port pair.

1. Start with staging ingress on 8007 and web 8006 ready. Install the
   protected startup task from the reviewed staging bundle with
   `Install-RatRaceExtensionProxy.ps1 -Environment Staging`.
2. Prepare the compatible web release with `Invoke-RatRaceWebHandoff.ps1
   -Environment Staging -PrepareStagingExtension` and the reviewed release,
   checkpoint and compatibility flags. It selects 8008 only for proxy
   8009 after an empty migration plan and exact-release readiness.
3. With public probes running, change only the staging route to 8009.
   Confirm public readiness and the scheduled integrity check. To
   rehearse rollback, route staging back to 8007 while 8006 remains
   running. Verify the earlier release and then reselect 8009.
4. Once the extension is selected publicly and rollback is verified,
   `Invoke-RatRaceWebHandoff.ps1 -Environment Staging
   -RetireStagingExtensionBaseline` uses the reviewed candidate and
   checkpoint to retire only web 8006 cooperatively. If rollback is
   needed afterward, start the existing 8006 task and verify readiness
   through 8007 before routing public traffic back.

Integrity checks support parallel processes. A coordinated capture
requires exactly one staging web process tree and refuses before
disabling tasks when another tree remains. Startup and recovery use
the registered supervised tasks, with the selection persisted in each
proxy's own file.

### Independent live extension

The supported live extension is proxy 8013 with web slots 8000 and
8014. It has its own selector and the supervised
`RatRaceOriginProxyExtension` and `RatRaceWebExtension` tasks. The retired
8011 task is outside this layout. Prepare with
`Install-RatRaceExtensionProxy.ps1 -Environment Live`, then use
`Invoke-RatRaceWebHandoff.ps1 -Environment Live -PrepareLiveExtension`
with the reviewed candidate, checkpoint and compatibility flags.
Preparation requires both live routes on 8012 and web 8000 ready.
It verifies an empty migration plan and full candidate readiness before
selecting 8014 only on the independent proxy.

Route both live hostnames to 8013 only after the direct signup, CSP,
readiness and held-request checks pass. Keep 8012 and web 8000 running
and leave their selector on 8000 for rollback. Keep the 8010 proxy and
retired 8011 task untouched while they still own requests. If rollback
is necessary, return both live hostnames to 8012 and verify the old
release and worker. Do not change only one hostname as a final state.

The protected live backup runner resolves the selected web task and
proxy port from the connector. Integrity checks can run with parallel
web processes. A coordinated capture refuses before maintenance while
more than one web process tree remains. The independent selector and
scheduled startup tasks are also used for recovery.

```powershell
. .\deployment\windows\RatRaceProcessHelpers.ps1
$ingress = Get-RatRaceLiveIngressProxy 'G:\RatRace'
& $ingress.Node $ingress.Script select $ingress.State $ingress.Port $ingress.Slots[0] $ingress.Slots[1] maintenance
```

1. Drain in-flight requests and jobs. Stop the scoped live web and worker
   and disable their launch triggers. Confirm no deployment writer,
   active job or other live database client remains before capture. Use
   the coordinated live workflow in
   [Backup and restore rehearsal](BACKUP_RESTORE_REHEARSAL.md).
   The protected `Run-RatRaceLiveBackup.ps1 -Mode Capture` wrapper
   restarts the old services on exit. When writers must remain paused
   throughout migration, call the existing protected `live_backup.py
   capture` command under the live maintenance lock with the explicit live
   `--environment`, `--backups` and `--logs` paths after verifying
   the scoped stop. That command refuses active jobs or other database
   clients and verifies the newly captured package. Do not start a
   competing scheduled capture during the deployment.
2. Apply only the reviewed migration plan. Reconcile code-owned roles and
   permissions with `manage.py bootstrap_roles` and prepare static files
   with `manage.py collectstatic --noinput` as part of the release
   procedure. The generic Windows `Prepare-RatRaceRelease.ps1` runs
   migration, role bootstrap and static collection in order. Any
   explicitly staged or transactional migration procedure must preserve
   those checks and avoid running an unreviewed migration twice.
3. Start candidate web and then the single candidate worker. Check
   liveness, full readiness, expected release, durable configuration,
   closed gates, records affected by the migration and representative
   routes/assets. Reopen only after full readiness. Use the slot selection
   command above with the candidate port. The 3 December migration reused
   port 8000, so the selected port in that command was 8000.
4. On failure before migration, restore the original web and worker,
   verify readiness, then select their port. After migration, restart old
   code only when bidirectional schema and data compatibility was proven.
   Otherwise retain maintenance while repairing forward or performing
   the rehearsed restore with the correct release and protected
   configuration. Account for all writes since the checkpoint before
   restoring. Public gates require separate authorization to open.

### Record completion

Verify the public release, proxy marker, expected route statuses and
assets, canonical redirect, one logical web and worker, enabled backup
schedules and preserved release controls. Verify staging or other
independent routes stayed intact when relevant. Record and push the
pinned build, migrations, checkpoint and verification, selected slot,
readiness and postchecks, observed latency, timeout and HTTP status
counts, maintenance interval and any remaining recovery limits. Count
construction-blocked responses separately from branded maintenance.
The 3 December rollout recorded zero 502s and about 76 seconds of planned
maintenance, plus two brief guard-related pauses. This establishes the
observed result for that rollout.
## Live origin adoption and website promotion (3 December 2026)

The Cloudflare routes for `tgsrr.com` and `www.tgsrr.com` now point to
`http://127.0.0.1:8010`. The persistent SYSTEM task
`RatRaceOriginProxy` owns that loopback listener, starts at boot and has
restart-on-failure configured. It initially forwarded to the unchanged
`14442b3` web on port 8000. The edge marker first appeared at 20:33:26
GMT. No origin errors were observed during the route edit. Staging stays
on 8002 and the scheduling hostname stays on 8765.

Live now runs `884b5b89580c48f516fced83ef90730ac8dfb6bf` with a
separate stage-pinned Python environment. The release includes signup
verification-mail recovery and the expanded Mods catalogue, review and
filtering controls. The live database and environment were preserved.
Construction, existing previews, closed public gates, provider records,
participant accounts and streaming connections were compared across the
cutover. Fresh rollback package `backup-20261203T203701Z-bcf3bc45`
verified 5,160 entries. Scheduled integrity check passed after cutover
at 20:38:51 GMT against the same package.

Two pre-migration guard failures each briefly returned branded
maintenance and restored the original app before stopping any writer.
The first detected a Windows console host. The second exposed a
culture-sensitive logger timestamp comparison. Both guards were corrected
and preflighted while public service stayed up. The final maintenance
window ran 20:36:34 to 20:37:49 GMT. When the old writers did not exit
within the cooperative timeout, the rollout stopped only their verified
tasks and Python processes. The fresh backup was captured with writers
stopped. Registry 0003 and 0004 committed atomically at 20:37:42, and the
new web and singleton worker passed full readiness before the proxy
reopened traffic. The web keeps port 8000, which the scheduled backup
runner expects for its post-capture readiness check.

Of 1,492 public samples from 20:32:18 to 20:38:30 GMT, 320 were expected
branded maintenance responses across four routes. There were zero
unexpected responses and zero HTTP 502s. P95 measured 223 ms and the
maximum was 1,137 ms. Post-cutover readiness returned release
`884b5b8` with one logical web and worker. Home, About and Privacy
returned 200. Registration, Mods, Rules and YouTube connect stayed
construction-blocked. The public Mods JavaScript matched the reviewed
file byte-for-byte. The canonical www redirect preserved path and query.

The direct origin on port 8000 can bypass the proxy's listener if
Cloudflare needs its prior route restored. That returns traffic to the
current build. Rolling the application back across the registry schema
change uses the verified pre-migration restore plan and requires
reconciling writes since the checkpoint.

## Staging traffic handoff investigation (3 December 2026)

During the search-icon release, Cloudflare reported host error 502 at
11:18:01 GMT. Its staging target was the single Uvicorn listener at
`127.0.0.1:8002`. The old process logged shutdown by 11:17:46.851 and
the replacement's bind log had been written by 11:18:34.584. The
roughly 48-second log gap brackets the reported error. The staging
installer takes the app offline for the coordinated backup and release
preparation before starting the replacement. At the time, live also used
a single direct listener on port 8000. Both public staging readiness and homepage
returned 200 afterward.

The subsequent search-focus deployment reproduced the interruption under a
one-second public edge probe. All four routes returned 502 for 54 consecutive
samples from 11:22:47.827 through 11:23:40.872 GMT. The next sample at
11:23:41.871 recovered, with readiness on the new build. This is a measured
baseline for the previous direct-origin process.

### Controlled staging trial (3 December 2026, GMT)

The staging rollback package `backup-20261203T112304Z-c37d3382` passed
the existing integrity verifier before each phase. The trial used the
deployed website release `884b5b8` in both isolated slots, with the
existing staging worker and database throughout. No application release,
schema migration or configuration change was applied.

The public bootstrap on port 8002 was aborted. The original web listener
closed, but its logger did not report a clean exit within 30 seconds.
Task Scheduler initially still considered the original web task running.
Recovery stopped and restarted that exact task. Public probes recorded
96 HTTP 502 samples per route between 19:31:56 and 19:33:31. Readiness
returned at 19:33:32. Public bootstrap and shutdown need a separate
maintenance procedure before live adoption.

The follow-up bound the proxy to private port 8005 while the original
public listener stayed on 8002. An intentional bad candidate startup
was refused at 19:34:42, leaving slot 8003 selected. The valid 8004
candidate passed full same-release readiness and took traffic at
19:34:55. The previous slot sealed and exited at 19:35:25 after a
30-second drain window. Candidate application access logs confirmed
that probes reached the replacement. The proxy unit test also held a
request open across a switch and verified that it completed on the old
backend. It tested Host and HTTPS forwarding and the deliberate
maintenance response.

All 720 loopback samples returned the expected status. Time to headers
was 172 ms at p95 and 269 ms maximum, with the readiness probe also
reading its JSON body. The trial wrapper reported an observer-exit error
after sampling. Independent review of the complete JSON log found no
unexpected status, cache hit, maintenance response or missing release.
Both temporary web slots and the proxy were removed. The original
staging web and worker tasks were healthy and enabled. Live readiness
still reported `14442b3` and its listener PID was unchanged. All 165
isolated website regression tests and the proxy handoff test passed.
This trial separated web switching from an application upgrade.
Authenticated session continuity, a cross-release worker swap and the
migration/restore path remain separate checks. The public edge did
not route through the trial proxy, so the loopback result does not
establish interruption-free Cloudflare cutover.
### Origin proxy implementation and live adoption

The production preflight on 3 December restored the verified live package
`backup-20261203T042007Z-a9333cd2` into an isolated PostgreSQL cluster.
All 5,160 manifest entries matched. The exact candidate applied registry
0003 and 0004, mapped the required TGSRR variant and preserved the
Workshop row count. The other application tables remained identical.
A separate rollback restore matched all 97 baseline tables. The initial
rehearsal used a legacy live virtual environment that lacked
`django-countries`. The active live task environment already included it.
The candidate was prepared in a separate environment pinned to the
verified staging dependencies and passed `pip check` and Django checks.

The isolated restore also exercised the real database heartbeat with one
heartbeat publisher at a time and no worker jobs. Old web/new web readiness
was 200/503 with the old publisher, 503/503 after it stopped and 503/200
with the new publisher. This verifies readiness gating and the deliberate
gap. The rehearsal did not start the production worker or execute jobs.

**First proxy bootstrap:** prebind the proxy on a free loopback port and
initially select the existing healthy web listener as a slot. Keep the
current listener running. Through the proxy test Host, HTTPS, readiness,
ordinary routes and the maintenance response. Then edit only the intended
hostname's Cloudflare published route service URL to point to the new
port. Keep the previous service URL and listener available while public
probes confirm the `X-RatRace-Origin-Proxy: 1` marker and expected
statuses. If that fails, revert the route URL while both listeners are
still up. Before stopping the original listener, account for route
propagation across connectors. No DNS or tunnel service restart is needed
for the published-route edit.

The staging prebind test proxied the existing web without stopping it.
The proxy returned 200 with its marker, then a deliberate 503 with
Retry-After and no-store, then 200 after selecting the original service.
Public staging remained 200 directly on that service.

On 3 December the owner coordinated a monitored Cloudflare route edit for
`dev.tgsrr.com` from port 8002 to the prebound proxy on 8005 and back.
The public proxy marker first appeared at 20:28:10 GMT and disappeared
after reversal at 20:29:46. All 768 probes returned expected statuses,
including 384 through the proxy, with 242 ms p95 latency and 462 ms
maximum. The sample includes 43 seconds after reversal. The original
staging web process never stopped and the temporary proxy was removed.

`deployment/windows/rat-race-origin.mjs` uses the host's Node.js runtime.
It binds only to loopback and accepts exactly two configured backend ports.
A protected local state file selects the backend for each new request.
Selection checks the candidate's reported readiness and exact release
before atomically replacing the file. Existing requests finish against
their original backend. The proxy preserves Host and Cloudflare forwarding
headers. Upstream failure before response headers returns a Rat Race
maintenance 503 with Retry-After and no-store. It does not retry requests,
including writes. The implementation serves HTTP requests and streaming
HTTP responses. WebSocket upgrades are outside its scope.

For the live review candidate, pin application
`884b5b89580c48f516fced83ef90730ac8dfb6bf`. Compared with deployed
`14442b3`, this includes signup mail-failure recovery, Steam-backed Mods
catalogue metadata, per-ID review and run checks, and the Mods layout,
filter and focus revisions. The live database would need
`registry.0003_workshop_catalogue_cache` and
`registry.0004_workshop_mod_variants`. The latter replaces uniqueness by
Workshop ID with uniqueness by Workshop ID and Mod ID, maps the official
`TGSRR` variant and clears decided items' metadata attempt timestamps.
Older code can assume one row per Workshop ID. Once sibling rows exist,
reversing the uniqueness change can also fail. Treat this promotion as
a planned maintenance deployment with a coordinated, verified checkpoint
and a restore-based rollback plan. Rehearse upgrade and restore against
isolated live-derived data before any production migration. Account for
writes since the checkpoint before selecting restore.

## First live phase: administration behind construction (27 November 2026)

The owner approved this deployment sequence. This records the plan, not an
instruction to change live now. Installing the application and opening it to
the public are separate steps.

1. Provision the protected host configuration, database access, Django signing
   key, participant-token encryption key and separate provider-configuration
   key ring. Set the live origin, host paths and essential service settings.
   Keep keys out of Git, release packages and database records.
2. Deploy the accepted immutable application release, apply migrations,
   bootstrap roles and approved seed content, collect static assets, and start
   matching web and worker services. Establish the initial superuser through
   the host setup procedure.
3. Keep the public construction page in place. Allow the admin login and
   authorized administration routes; deny ordinary users access to the admin.
   Keep registration, Workshop intake, RR 1.0 intake, RR 2 and automated public
   publishing disabled throughout preparation. Verify the construction gate
   on direct public URLs as well as the home page.
4. Configure the seven live integrations through the superuser-only provider
   configuration admin: Discord, Twitch, YouTube, Microsoft Graph, Turnstile,
   OpenAI and Steam Web API. Live currently has no provider configuration to
   import, so create its records with live credentials and register the live
   OAuth callbacks. Do not copy staging records, credentials or keys. The
   environment import command is only for an environment that already has
   credentials. See [PROVIDER_CONFIGURATION.md](PROVIDER_CONFIGURATION.md).
5. Connect Steam through the existing administrative connection flow, complete
   any required Steam Guard interaction, prepare the selected game reference,
   decompile the matching build and import/review the catalogue and required
   game data. Verify the resulting build identity and import status. Do not
   import development participants or test runs; the real RR 1.0 spreadsheet
   handover remains a separate approved operation.
6. Complete administration-side acceptance: provider configuration and permitted
   live integration checks, roles, content, game reference/catalogue, worker
   health, release controls and backup/recovery readiness. Capture a coordinated
   backup pairing encrypted database records with protected recovery keys.
   Confirm any setup or authentication routes required by administrators work
   without removing the public construction gate. Resolve bootstrap gaps before
   treating this phase as ready; this plan does not certify those routes yet.
7. Only after administration-side preparation is complete and accepted, perform
   a separate owner-authorized public opening. Remove construction mode and
   enable the agreed community features deliberately. Recheck direct routes and
   feature controls; RR 1.0 intake and RR 2 retain their existing separate gates.

An admin-ready deployment is not a public launch. Failed or incomplete setup
leaves construction mode in place. These steps do not authorize a wipe or reset
of existing production data.

## Current rollout: community first, RR 2 dormant (25 November 2026)

The agreed sequence and first-release audit are in
[FIRST_RELEASE_READINESS.md](FIRST_RELEASE_READINESS.md). Ship RR 2 code and
migrations behind a server-enforced disabled production switch. Open accounts
and Workshop requests first, then RR 1.0 claims/updates after the verified
spreadsheet handover. The final RR 2 contract and statistics decisions do not
block this release if their functionality is properly isolated.

Rehearse clean installation repeatedly on isolated hosted staging before the
first production launch. Preserve staging infrastructure and protected secrets;
reset application data only through a separately authorized, scoped procedure.
Once real production accounts or submissions exist, all later releases preserve
them. RR 2 activation requires a populated-upgrade rehearsal, not another clean
production database. This sequence supersedes the combined-launch ordering in
earlier notes. No reset, migration or deployment is authorized by this record.

## Fresh-install baseline decision (27 November 2026)

The owner has now approved replacing pre-launch project migration history with
a clean installation baseline. Existing local/staging data need not be upgraded.
Preserve credentials and host configuration before rebuilding these environments.
The migration-history preservation instructions below are historical and are
superseded for this baseline only. Later migrations must preserve post-launch
data. See MIGRATION_BASELINE.md for the setup inventory and recovery boundary.
Live remains untouched until a separately executed admin-first deployment.

## Required RR 2 launch gate: consolidate the data contract (21 November 2026)

Before enabling live Rat Race 2 functionality, simplify the mod and website together
onto one supported launch schema. Earlier RR 2 development formats are not a
permanent compatibility obligation. This gate is pending, not completed.
The wider cleanup is audit-only during active development; implementation waits
until the code has settled. Launch admits fresh challenge runs and explicitly
approved rollbacks of tracked checkpoints. Rollback approval, lineage and
integrity protections are distinct from partial collector coverage. Arbitrary
mid-save bootstrap is not a supported launch entry path.

The initial community deployment starts with a clean production database, initialized through
the launch migrations and required setup/approved seed data. Do not clone a
development or staging database or carry over test runs, submissions, claims or
rehearsal imports. Both RR 1.0 and RR 2 challenge-run datasets are empty at
deployment. Import the real RR 1.0 results only AFTER deployment and its readiness
checks, when the team selects the spreadsheet handover date. Preserve the source
spreadsheets until that import is verified. The handover does not close RR 1.0.
This initialization happens once, before real accounts or submissions exist.
The later RR 2 deployment upgrades that database without replacing it.

- Freeze and document one launch data contract shared by collection, persistence,
  export, validation and approved-run normalization. Remove redundant section
  schema fields and obsolete development decoders, conversion paths, missing-field
  fallbacks and compatibility-only tests. Keep validation of the launch contract.
- Retain explicit version identification so unsupported input is rejected clearly.
  Any distinct package/event version that remains must serve a documented encoding
  or integrity purpose, not imply support for multiple historical data contracts.
  Do not renumber an incompatible format to an identifier already used by test
  exports, which would make them indistinguishable from launch data.
- Reset RR 2 development runs, submissions, derived authority and disposable
  caches through an explicitly scoped rollout procedure. Inventory targets and
  any retained test evidence first; do not treat this as a whole-database wipe.
  Preserve Rat Race 1.0 import/claim/update functionality and maintenance support.
  Protection of RR 1.0 records, accounts, site content and unrelated production
  data applies once those records exist after deployment; it does not require
  carrying development records into the clean initial database. Database migration history needs
  its own safe deployment treatment; a schema reset does not mean deleting it.
- Keep coverage flags required for genuinely incomplete observations during
  supported operation, plus recovery and integrity safeguards. Remove only
  compatibility that exists solely for obsolete development data.
- Prove a fresh launch run can save/reload, export, import, receive approval and
  populate cumulative/daily authority. Verify obsolete development exports are
  rejected clearly, reset scope is correct and preserved data remains intact.
  Update fixtures, contract documentation and deployment/rollback instructions.

The policy is approved for final rollout. Recording it does not execute a reset
or authorize deleting current data now. See the matching decision in `DECISIONS.md`.

## Deferred final contract audit and cleanup (22 November 2026)

Timing: continue developing and testing until the owner confirms the final
mod/export contract is settled. Then run a fresh audit against that code, perform
coordinated cleanup, and complete RR 2 activation acceptance. Do not start wider cleanup
from this inventory now. Entertainment is a separately authorized workstream;
recheck its finished contract without duplicating its implementation.

### Provisional audit inventory

Paths below are relative to the repository root. Lua run modules live beneath
`Contents/mods/Great Spiffo's Rat Race/42.22/media/lua/`, in client or shared
`TGSRR/Run/`. Findings describe the inspected development worktree, not a promise
that these branches remain present at final audit.

- Export acceptance: `ExportCodec.lua` accepts legacy format 3;
  `apps/website/registry/run_exports.py` accepts formats 3/4 and projection schemas
  1/2, with schema-dependent outpost validation. Retire obsolete acceptance paths
  together. Use a previously unused identifier for the incompatible launch
  contract, rather than making old test exports indistinguishable from launch.
- Saved state: `Identity.lua` automatically removes incompatible development
  state, supports mid-save bootstrap, and introduces missing collector counters
  with partial flags. Review `Runtime.lua`, `DevelopmentResetPrompt.lua` and
  `tests/lua/development_reset_test.lua` together. Reject unsupported saved state
  instead of silently restarting a partial run. Preserve fresh initialization
  and separately approved rollback/recovery handling.
- Collector compatibility: trace `DistanceTracker.lua`, `CookedFoodTracker.lua`,
  `FarmingTracker.lua` and the other collector initializers, then `DayTracker.lua`,
  `DailySnapshot.lua`, `Exporter.lua` and website `run_authority.py`. Remove
  obsolete missing-baseline initialization, bootstrap-only partial flags and
  historical missing-section/daily-map fallbacks. Fresh launch collectors must
  initialize their required state; missing required persisted state must not be
  silently accepted as zero or partial. Trace each flag before removing it.
- Nested schemas: assess cooked food, farming, literature, generator knowledge,
  locations, milestones, temperature, chosen region and death evidence. Remove
  redundant versions across producers, validators and normalized database fields.
  `death_evidence.py` retained schema-1 classification alongside schema 2 at audit;
  keep the final agreed classifier rather than historical classification branches.
  Review `chosen_region_schema`, death-summary `schema` and root contract
  provenance deliberately, not by indiscriminately deleting version columns.
- Tests: replace general format-3/schema-1 builders in `test_run_exports.py` and
  codec self-test fixtures with actual launch-contract fixtures. Retain
  `testdata/format3_event2_projection1.txt` only if useful for explicit rejection
  coverage. Review distance, death, bootstrap and collector compatibility tests.
  No separate general-purpose RR 2 export converter was found in inspected paths;
  most compatibility was in parallel decoders, defaults and initialization.
- Documentation: reconcile `RUN_EXPORT_AUTHORITY_CONTRACT.md`,
  `MOD_EXPORT_CHECKLIST.md` and current-focus notes with the settled contract.
  Older format descriptions and historical acceptance statements are not the
  final launch specification.

### Preserve separately from obsolete compatibility

- Approved rollback authorization, checkpoint lineage, recovery decisions,
  superseded evidence, ledger continuity and integrity checks. A rollback is not
  a reason to label collectors as having partial historical coverage.
- Checksums, ordered block boundaries, immutable submissions, atomic approval,
  exact-prefix verification, cache rebuilding and complete authority rebuilding
  when continuity cannot be established. These remain operational safeguards.
- Event, block/package, file, recovery and cache identifiers that serve distinct
  encoding or integrity purposes. Document their purpose without retaining
  multiple historical data contracts.
- Observation-specific unknowns, such as unavailable last-living thermal evidence,
  and supported recovery observations that cannot reconstruct death-time readings.
  Review these individually. Preserve intentional sparse zero/false semantics,
  Lua empty-table encoding, raw identifiers and catalogue registry provenance.
- RR 1.0 import, claim, participant-update and maintenance functionality, with
  source spreadsheets retained until the later handover import is verified.

### Migration and reset complications

- Registry migration 0029 loads `data/legacy_hall_of_fame.json` into an obsolete
  table; 0032 deletes that table and creates the current legacy-run models without
  transferring those rows. This is a historical packaged-file dependency and
  unnecessary transient work, not evidence that fresh migration leaves RR 1.0 runs.
- Migration 0047 imports current application code for historical preapproval
  backfilling, after an empty-submission guard. Removing old decoders can affect
  populated upgrade paths even where fresh installation skips that work.
- Coverage backfills and the passenger-distance add/remove sequence need not be
  deleted merely because launch starts clean. Decide migration history treatment
  separately, preserving applied dependency nodes and documenting supported
  upgrade/rollback paths. At audit, the 0075 merge depended on entertainment and
  0080; recheck the actual graph after concurrent changes. Numeric order alone
  does not establish execution order. Do not blindly erase or renumber migrations.
- Any separately authorized development reset must inventory run submissions,
  evidence revisions, run-owned authority, submission/block links, shared verified
  block caches and local ledger/recovery files, including retained test evidence.
  It must not become a whole-database wipe. A development reset is not required
  to populate the independently created clean production database.

### Implementation and acceptance order after the contract settles

1. Re-audit the settled code and agree a field-by-field contract matrix covering
   required state, sparse defaults, observation-specific unknowns and rollback
   evidence. This is the recommended first action when the cleanup gate opens.
2. Coordinate saved-state validation, exporters, website decoders, normalization
   and any necessary model changes. Remove obsolete acceptance, bootstrap paths,
   redundant nested versions and compatibility-only tests together.
3. Prove a fresh run saves/reloads, exports active and deceased states, imports,
   receives approval and populates cumulative and daily authority. Test approved
   rollback evidence, unauthorized rollback rejection, corruption handling and
   clear rejection of obsolete development saves/exports. Desktop tests alone
   do not prove in-game lifecycle behavior.
4. Verify fresh installation remains supported, then rehearse upgrading the
   earlier community release with representative accounts, Workshop requests,
   RR 1.0 claims/results, credentials and pending reviews. Prove preservation
   and document application/database rollback compatibility. Empty-install
   success alone does not satisfy the populated-upgrade gate.
5. Upgrade existing production without replacing its database or erasing real
   records. Verify readiness and protected data, then enable RR 2 only after
   its separate acceptance. Initial clean community deployment and the RR 1.0
   handover follow FIRST_RELEASE_READINESS.md and can precede this work.

These notes record audit findings and future acceptance requirements only. They
do not execute or authorize a current reset, migration application or deployment.

## OSWALD Cloudflare Tunnel maintenance (26 October 2026)

The host's shared tunnel connector was upgraded from **2026.7.3** to
**2026.10.4** following the [eMudhra certificate compromise notice](https://blog.cloudflare.com/emudhra-certificate-compromise).
The target was verified against the [official stable release](https://github.com/cloudflare/cloudflared/releases/tag/2026.10.4).
Follow [Cloudflare's update guidance](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/update-cloudflared/)
and re-check the latest supported version for future maintenance.

### Installation and preserved configuration

- Windows MSI installation, tracked by WinGet as `Cloudflare.cloudflared`.
- Executable: `C:\Program Files (x86)\cloudflared\cloudflared.exe`.
- Service: `Cloudflared`, automatic startup, running as `LocalSystem`.
- Remotely managed tunnel; the service uses `tunnel run --token-file` with
  `C:\ProgramData\cloudflared\token`. Never print the token or unredacted
  service/process command lines. The token remains protected by its existing ACL.
- Service recovery settings, executable path, startup type, service account and
  token-file configuration were compared before/after and remained unchanged.
- Metrics/readiness bind to `127.0.0.1:20241`. `/ready` reports connector
  readiness; `/metrics` exposes the version of the running process. The local
  `/config` endpoint exposes the active remotely managed configuration: treat it
  as operational configuration and do not publish its full contents.

The active ingress configuration was inspected before upgrading. It contains:

| Public hostname | Origin |
| --- | --- |
| `tgsrr.com` | `http://127.0.0.1:8000` |
| `www.tgsrr.com` | `http://127.0.0.1:8000` |
| `dev.tgsrr.com` | `http://127.0.0.1:8002` |
| Catch-all | `http_status:404` |

No HTTPS origins were configured, so origin certificate-chain replacement was
unnecessary. TLS verification was not disabled. Reinspect actual configuration
before each future upgrade; do not assume this route inventory remains current.

### Upgrade procedure used

1. Established the public/local baseline and inspected the running service,
   package registration, token-file mechanism and active ingress configuration.
2. Downloaded the official `cloudflared-windows-amd64.exe` for 2026.10.4 and
   verified GitHub's published SHA-256:
   `411b16d40c8d872243efeb52c550053d00af0a8a97fbb32e730fb8aba429eaa8`.
3. Created an administrator/SYSTEM-only backup directory at
   `C:\ProgramData\cloudflared\security-upgrade-20261026`. It retains the
   previous executable, service registry export, protected token backup, active
   configuration, package-manager log and final verification receipt. Do not
   expose these backup contents or restore the vulnerable binary as routine
   rollback.
4. Started the verified new binary as a separate manual-start LocalSystem
   service named `CloudflaredSecurityUpgrade`, display name
   `Cloudflared Security Upgrade Replica`, using the same protected token file
   and metrics bound to `127.0.0.1:20242`. This follows Cloudflare's requirement
   for distinct Windows service names/display names. No new tunnel or DNS
   record was created.
5. Required replica readiness and identical active configuration before stopping
   the original service. The replica had two ready edge connections before
   cutover. New requests can use the replica; stopping a connector can still
   interrupt existing long-lived HTTP/WebSocket/TCP sessions.
6. Upgraded through the existing package-management mechanism:

   ```powershell
   winget upgrade --id Cloudflare.cloudflared --exact --source winget --version 2026.10.4 --silent --disable-interactivity --accept-package-agreements
   ```

   Specify `--source winget` to avoid unrelated Microsoft Store source prompts.
   Select a freshly verified version for future updates. Do not substitute
   `cloudflared update` for a package-managed installation.
7. Verified the installed executable and original service settings, restarted
   `Cloudflared`, and verified its actual process executable path plus the
   running version in metrics. Compared active configuration and token hash/ACL
   against baseline. Checked public staging readiness before stopping and
   removing the temporary service.
8. Confirmed the original connector has four ready edge connections and the
   temporary service is removed. Retained the secured backup for audit.

### Verification and coverage

- Running service executable and `build_info` both report 2026.10.4.
- Final elevated OSWALD inventory found one running cloudflared process and one
  automatic `Cloudflared` service. Docker inventory succeeded and found no
  running cloudflared containers. The separate temporary service is absent.
- Original service startup/recovery configuration, token hash/ACL and active
  ingress configuration match their pre-upgrade values.
- Public staging returns HTTP 200 and readiness passes all components on
  application release `0ec0ba7`. No application was redeployed or restarted.
- `tgsrr.com` returns HTTP 503, matching its pre-upgrade public baseline.
  `www.tgsrr.com` also returns HTTP 503 after the upgrade and uses the same
  origin. Raw local HTTP checks still redirect with HTTP 301, as before;
  origin requests with forwarded HTTPS headers return staging 200/live 503.
- This records OSWALD's connector. Other account tunnels/connectors on other
  machines have not been inventoried or verified through the Cloudflare
  dashboard and must not be considered covered by this host upgrade.

This document defines the production shape of the Rat Race website. Codex may
provision, release, diagnose, and maintain the host, but the deployed platform
must continue operating independently after a deployment task ends.

## Runtime boundary

Production runs these independently supervised services:

- A reverse proxy providing HTTPS and forwarding to the ASGI application.
- The Django ASGI application using the selected production settings profile.
- One `run_reference_update_worker` process.
- PostgreSQL for durable application data.
- Shared runtime state: PostgreSQL for the native Windows profile, or Redis
  for the cache-backed container profile.

A host scheduler may enqueue routine reference updates. It must not replace the
continuously supervised worker.

`compose.production.yml` retains the web, reference worker, PostgreSQL, and
Redis topology for the container alternative. The current rollout uses native
Windows and the isolated hosted staging described below. Compose binds the web service to
the VM loopback interface only. The selected host HTTPS or tunnel layer must
forward to that listener. WhiteNoise serves versioned static assets from the web
container. Persistent uploaded and generated catalogue media is served by the
application's explicit `/media/<path>` route from `MEDIA_ROOT`, including for
the direct-Uvicorn/Cloudflare-Tunnel deployment. The route precedes application
catch-alls, resolves real paths beneath `MEDIA_ROOT`, rejects traversal and
symlink escapes, preserves MIME types, and sends ordinary public cache headers.

## Production settings

`config.settings_production` is the common production boundary;
`config.settings_windows_production` selects database runtime state and
`config.settings_windows_staging` adds the isolated staging controls.
They validate the complete environment before Django starts. Missing integrations
are startup failures because production is expected to provide every documented
website capability.

The application is served through ASGI. `POSTGRES_CONN_MAX_AGE` must therefore
be `0`; startup validation and the deployment check both reject positive values.
Each request closes its database connection instead of accumulating persistent
connections in the ASGI process. Do not compensate by raising PostgreSQL's
`max_connections` setting.

`.env.example` is the non-secret inventory. Real values must be supplied by the
host's secret and configuration mechanism and must never be committed.

## Required host software

- A supported Python release and all packages in `apps/website/requirements.txt`.
- PostgreSQL client tools suitable for backup and restore.
- Redis only when selecting the cache-backed runtime-state profile.
- SteamCMD, including a persistent installation directory and Steam session.
- Java and the pinned Vineflower JAR used by reference decompilation.
- A reverse proxy, service supervisor, and scheduler appropriate to the host.

The container image installs Java and SteamCMD. Place the approved pinned
Vineflower JAR at `deployment/runtime/vineflower.jar` on the host before building
or starting the services. That runtime directory is intentionally excluded from
Git.

## Persistent state

Back up and preserve:

- PostgreSQL.
- Uploaded media.
- The private avatar quarantine directory.
- Project Zomboid reference and decompiled-build directories.
- Deployment configuration and secrets through the host's secure mechanism.
- Operational logs required for diagnosis and audit.

SteamCMD session material is sensitive host state. Preserve it securely when
appropriate, but do not place it in ordinary application backups or the
repository. Collected static files are release output and can be rebuilt.

SteamCMD, Project Zomboid, Java, and Vineflower filesystem locations come only
from the protected `STEAMCMD_EXECUTABLE`, `PZ_REFERENCE_ROOT`,
`JAVA_EXECUTABLE`, and `VINEFLOWER_JAR` settings. Decompiled build/job outputs
live beneath `PZ_REFERENCE_ROOT/tgsrr_decompiled`. The reference-source
administration displays these resolved paths but cannot edit or override them.
`PZ_DECOMPILED_ROOT` is no longer read. Before the first decompilation after
upgrading, move retained build/job directories beneath the derived directory or
allow the worker to create a new validated output there. Existing database path
values require no migration and are ignored operationally.

`MEDIA_URL` is always the root-relative `/media/`. `MEDIA_ROOT` remains
persistent deployment state and must not point into an immutable release or
collected-static directory. WhiteNoise does not serve this media tree.

## Health contract

- `/health/live/` confirms that the application process can answer and reports
  its release identifier.
- `/health/ready/` verifies PostgreSQL, configured runtime state, persistent storage, and a recent
  heartbeat from a reference worker running the same release.

Health responses expose component status only. They must not reveal paths,
credentials, exception details, or participant data.

## IP preview ingress

Release controls can grant per-feature Admin preview eligibility without
staff sign-in to anyone sharing an exact listed public IP. Leave the master
toggle disabled during setup. Retain the existing per-feature flags and
public gates. To test signup during construction, the Construction and
Registration Admin preview flags must both be selected. The visitor still
uses regular signup, verification and sign-in flows. Access to authenticated
pages still requires the visitor's own account.

Before activation, configure a separate random 32-byte lowercase hex
token for the environment as `IP_PREVIEW_EDGE_TOKEN` in protected
application configuration. Use a hostname-scoped Cloudflare [request
header transform](https://developers.cloudflare.com/rules/transform/request-header-modification/)
to **Set static** `X-RatRace-Preview-Ingress` to that value, overwriting
caller-supplied values. Keep the token out of source control, logs, chat
and responses. Use Cloudflare's `CF-Connecting-IP` with the existing
trusted Cloudflare setting. Keep the app and origin proxy loopback-only.
A raw client IP header, untrusted forwarding headers, or a loopback
request without the matching edge token cannot grant preview access.

Before enabling, verify that the edge supplies its client address and
overwrites the proof, that a spoofed address or missing proof fails, and
that Cloudflare does not cache preview responses. The app sends
`Cache-Control: private, no-store` for eligible requests. Ensure any forced
cache rule bypasses dynamic application pages. Keep staging and production
tokens separate. Do not activate on an unverified ingress chain.

Confirm the tester's current public IP in the intended browser. The site's
`/cdn-cgi/trace` reports it in the `ip=` line. The tester should share
only that address. Browser VPNs, carrier networks and shared office or
household connections can change or share the address. The admin list
accepts one exact public address per line and does not accept CIDRs.

Disable IP preview at the top of Release controls to withdraw eligibility
on subsequent requests. The list remains for reuse. Disabling leaves
test accounts and authenticated sessions in place. Remove test accounts
or revoke specific sessions separately if needed. Removing the edge proof
also makes the exception fail closed.

## Release sequence

The steps below describe general release obligations. For the live proxy and
maintenance procedure, use the
[standard Windows process](#standard-windows-deployment-process). For native
Windows releases, use the explicit staging/production paths and scripts
in FIRST_RELEASE_READINESS.md; container/image steps are not Windows commands.
Back up and pause writes before incompatible migrations. The local candidate's
staging wrapper rejects active scoped web/worker processes before preparation;
it does not stop writers for the operator. The generic preparer also requires
an explicit write pause. Do not assume these safeguards exist in older deployed
scripts. See BACKUP_RESTORE_REHEARSAL.md for the prepared recovery rehearsal.

1. Fetch the approved commit into a new release directory.
2. Supply `.env.production` through the host's protected deployment storage.
3. Put the pinned Vineflower JAR in `deployment/runtime/` and build the images.
4. Back up durable state.
5. Prepare the release with a one-shot website process. Run migrations, then
   `python manage.py bootstrap_roles`, then build static files. Role bootstrap
   is idempotent and mandatory after every migration so fresh and existing
   databases reconcile the code-owned role and permission definitions. On a
   Windows deployment, use `Prepare-RatRaceRelease.ps1` to enforce this order.
6. Run `python manage.py check_production_deployment` in a one-shot website
   container. This also proves that stored provider credentials remain
   decryptable with the supplied Fernet key.
7. Restart the web and worker services onto the same release identifier.
8. Confirm liveness, readiness, and the production acceptance journey.
9. Move traffic only after those checks pass. For the first live deployment,
   preserve the construction page and follow the administration phase above;
   application readiness alone does not authorize public opening.
10. Retain the previous release and its compatible configuration for rollback.

Database migrations require an explicit rollback assessment. If a schema change
is not backward compatible, restoring the previous application also requires the
documented database restore path.

## Human-controlled actions

Codex must stop for owner authority when work requires new production
credentials, Steam Guard interaction, DNS or TLS ownership, live traffic
switching, destructive data changes, or approval of public policy wording.

## Repository work remaining before launch

- Record host-specific service, scheduler, backup, restore, and rollback commands
  after auditing the host.
- Add a production-shaped acceptance runner.
- Complete retention automation and the final privacy review.
- Exercise the legacy import and claim journey with representative data.
- Create production from approved setup/seed data, not a development database
  snapshot. See FIRST_RELEASE_READINESS.md for the complete current blocker list.

## Windows staging deployment

The persistent acceptance environment mirrors the production layout beneath a
separate installation root, `G:\RatRace_Staging`. Production defaults remain
`G:\RatRace`; staging must pass explicit identity and port values:

- deployment name `RatRaceStaging`;
- web port `8002`;
- PostgreSQL port `5433`;
- tasks `RatRaceStagingWeb` and `RatRaceStagingWorker`;
- service `RatRaceStagingPostgres`;
- hostname `dev.tgsrr.com`.

`Install-RatRaceStartup.ps1` validates that every supplied release, environment,
Python, PostgreSQL, and log path stays beneath its `InstallationRoot`. Process
cleanup is installation-root scoped so staging cannot terminate production. A
cutover stops both deployment tasks, terminates only Rat Race launcher process
trees beneath that installation root, and fails if an old tree remains. It then
requires both requested task trees to run the selected release and waits for the
readiness endpoint, including the matching worker heartbeat, before succeeding.
Use `Install-RatRaceStagingStartup.ps1 -ReleaseRoot <release>` for the standard
staging identity, paths and ports; this keeps the elevated invocation short and
repeatable. Routine deployment requires one UAC confirmation and continues to
replace the two staging tasks for the selected immutable release.
The standard staging installer invokes `Prepare-RatRaceRelease.ps1` with the
release, protected staging environment file, and staging Python executable. The
preparation command applies migrations, reconciles all standard roles, and
collects static files before the web and worker processes are replaced.
As of the 25 November launch checks, this wrapper requires elevation and rejects
active staging web/worker processes before preparation. Pause incoming writes,
stop and prevent automatic restart of the scoped tasks/process trees, and verify
the backup/recovery point before calling it. The generic preparer does not stop
writers; it must never be called against a populated live database while writes
continue. This guard has been tested with process fixtures, not by deploying.
Create the protected staging environment with
`New-RatRaceStagingEnvironment.ps1` only after its isolated PostgreSQL fragment
exists. Cloudflare routing and any optional Access policy are configured last,
after the local staging readiness endpoint passes.

Update individual non-secret deployment values such as `RELEASE_ID` or an
explicit staging feature switch with `Set-RatRaceEnvironmentValue.ps1`. This
preserves the protected environment and its existing secrets instead of
regenerating the complete file.

### Current deployed staging state (2026-08-14)

- Release `1676dba` is deployed beneath `G:\RatRace_Staging\releases`.
- The isolated PostgreSQL cluster is registered as `RatRaceStagingPostgres` and
  listens only on `127.0.0.1:5433`.
- `RatRaceStagingWeb` serves `127.0.0.1:8002`; `RatRaceStagingWorker` runs the
  reference-update worker. Release `1676dba` is currently running, but updating
  the scheduled-task actions to this release still requires an actual elevated
  Windows PowerShell session. No reboot was performed during installation.
- The protected environment is `G:\RatRace_Staging\config\staging.env`. It has
  staging-only Django and encryption secrets, filesystem roots, callback URLs,
  database credentials and Turnstile test keys. Staging defaults
  `STAGING_EMAIL_ALLOW_ALL` to `true`, permitting invited testers to
  self-register with arbitrary email addresses.
  Graph mail still uses the dedicated Rat Race sender, and the ordinary
  Turnstile and registration, resend and password-reset rate limits remain
  enforced. Set it to `false` to restore `STAGING_EMAIL_ALLOWLIST` enforcement.
- Only the working Microsoft Graph mail configuration is reused from the
  protected production environment. OpenAI, Twitch, Discord, YouTube, and Steam
  provider credentials remain explicitly unconfigured until each integration
  is set up and tested deliberately.
- The database began empty, all migrations were applied, and the deterministic
  repository presentation package imported 8 pages and 8 images. No production
  participant or run data was copied.
- The existing Cloudflare tunnel publishes `dev.tgsrr.com` to
  `http://127.0.0.1:8002`; Cloudflare created the corresponding proxied CNAME.
- Staging is intentionally public for team acceptance rather than protected by
  Cloudflare Access. Normal account verification still applies. Every staging
  response sends `X-Robots-Tag: noindex, nofollow, noarchive`, `robots.txt`
  disallows all crawling, browser titles begin `[DEV]`, and every ordinary and
  administration page carries a persistent development/test warning.
- Local staging readiness and the public staging homepage returned HTTP 200;
  production readiness remained HTTP 200. GSA services were not modified.
- Open staging email registration is enabled, allowing testers to complete the
  ordinary self-registration, verification and password-recovery journeys
  without administrators maintaining a recipient list.

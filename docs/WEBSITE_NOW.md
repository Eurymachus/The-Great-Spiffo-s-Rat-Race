# Website: Current Focus

## Local preview reference catalogue (10 December 2026)

- Found the local catalogue contained only the 21 locations and 13 outposts.
  Run skill evidence was intact, but public progress requires skill catalogue
  entries and therefore omitted Skills entirely.
- Installed Steam build had advanced to `27293603`, identified by Core as
  `42.23.0-RC4`. Local reference job 6 completed the matching decompile at
  `tgsrr_decompiled/build-27293603-job-6`; older decompiles were preserved.
- Approved local catalogue review 1 for version `42.23`: 5,343 additions,
  including 35 skills, 95 traits, 25 occupations, 5,093 items, 34 animals and
  61 fluids. Installed the bundled 35 skill icons and 38 health artwork assets.
- Browser verified the local test run now displays Skills `1 / 35`, with
  7.2% overall skill progress. Artwork reconciliation job 1 completed in
  approximately 18 minutes: 4,775 wiki images, 326 exact game world sprites,
  and 36 protected manual icons. All 5,175 populated asset files exist.
  All 35 skills, 95 traits and 25 occupations have artwork.
- Remaining artwork exclusions: 198 hidden character overlays, seven
  placeholder icons requiring suitable world artwork, and one missing wiki
  image. Detailed report: `outputs/local-reference-preview-20261210/artwork-report.json`.
  Final checks: local HTTP 200 and one logical reference-worker process tree.
- Bulk import encountered SQLite writer contention and stopped the local
  worker; the canonical launcher restarted it and artwork processing resumed.
- Pre-import SQLite backup: `outputs/local-reference-preview-20261210/before-catalogue.sqlite3`.
  This is local preparation only; hosted services and mod source are unchanged.

## Local presentation and content matched to staging (10 December 2026)

- Imported a fresh read-only export from staging release `0fce1cbe`,
  transferred in `6231d130`, plus sanitized public Workshop rulings from
  `6e919c90`. Hosted runtime, data and canonical remote branch were unchanged.
- Staging presentation SHA-256:
  `16a586f61d471f8473b5764d2ace231973e610cccff411963689a5020ac2e9f1`.
- Re-export verified exact themes, branding, eight image hashes, page bodies,
  layouts, challenge modes and exploit rulings. Navigation matched after
  normalizing generated IDs/order, including labels, hierarchy and targets.
- Current staging mode settings explicitly require evidence for all three
  modes. Local release controls and their admin previews were preserved.
- Imported the two published Mods rulings and public cached Steam metadata
  by Workshop ID and mod ID. Private review data, identities and votes were
  excluded. No hosted accounts or runs were copied.
- One pre-existing hidden empty text block fails current importer validation.
  The first import rolled back; the local import then preserved that exact
  inactive block via a one-off validation adapter, without changing shipped
  code or making the block visible.
- Before browser verification, table fingerprints confirmed accounts, runs,
  release controls and operational tables unchanged. All original uncommitted
  files still match their preservation hashes apart from reconciled docs.
- Home, Rules, Exploits, Mods and all four mode pages returned HTTP 200 under
  local admin preview. Browser review verified homepage styling, menu groups
  and ranking layout. Django checks passed. Application source matches
  staging `0fce1cbe` apart from the pre-existing local RC3 test adjustment.
- Intentional differences: local accounts/runs/statistics, release switches,
  service settings, notification state and local game/reference catalogue.
  Staging has 5,376 active catalogue entries and 5,137 imported assets; these
  were not imported over the local RC3 reference environment.
- Recovery: `outputs/local-website-sync-20261210/` contains SQLite backups,
  original presentation export, per-table fingerprints and before/after data.
  Local remains on port 8001; future UI iteration is local first.

## Local website synchronized (10 December 2026)

- Canonical local branch fast-forwarded to committed OSWALD checkpoint
  `56d8848e`, including the run/profile redesign rollback. No hosted
  deployment, live change or staging change was made.
- All pre-existing uncommitted files outside the two reconciled documents
  matched their saved SHA-256 hashes, including mod work and the local
  RC3 event-evidence test adjustment. Local and incoming DECISIONS and
  WEBSITE_NOW sections were retained.
- Recovery copies, original patches and an integrity-checked pre-migration
  SQLite backup are in `outputs/local-website-sync-20261210/`. The named
  documentation stash is retained as an additional recovery point.
- Eight pending local migrations applied. Canonical launcher serves port
  8001 with HTTP 200, current CSS and one logical reference-worker tree.
- Focused rankings/public-run/event-evidence verification: 35 of 36 passed.
  The remaining assertion expects `Back to RatRacer`, which differs from
  the restored run template. No profile redesign was introduced to satisfy it.
- Select `DJANGO_SETTINGS_MODULE=config.settings_test` before invoking tests.
  The current manage.py imports checkpoint code before parsing --settings,
  so that command-line option alone initializes the default closed gates.
- Local SQLite data is retained; hosted test runs were not copied locally.
  Future UI iteration is local first, with staging reserved for review.

## Local RC3 reference completed (9 December 2026)

- Existing local queue/decompilation pipeline job 5 validated installed
  42.23.0-RC3, Steam build `27261418`, at
  `tgsrr_decompiled/build-27261418-job-5` under the local game installation.
- Local reference-source installed/decompiled IDs both read `27261418`.
  RC2 `build-27118762-job-4` remains intact. No catalogue import, website
  settings change, deployment or hosted action was performed.
- [Compatibility audit](../diagnostics/rc3-compatibility-audit/README.md)
  records the mod's required indirect save-metadata fix and runtime checks.

## Rankings navigation design agreed (9 December 2026)

- One flat Rankings dropdown with non-clickable edition headers: Rat Race 2.0
  (Standard, CDDA, Sprinters), then Rat Race 1.0 (Standard). No nested submenu.
- Each edition/mode has its own page with Leaderboard and Hall of Fame tabs
  updating the table in place. Keep the selected edition/mode clear and data
  separate. For-fun offshoots retain their own boards.
- OSWALD deployed staging web and worker release `48bbe29c`; deployment and
  rollback are recorded in remote commit `901663fe`. Its 27-test suite passed,
  and all four authenticated views rendered against hosted staging data.
- Sign in at `https://dev.tgsrr.com/admin/login/` with a staging superuser,
  then visit `/rankings/rr2/standard/`, `/rankings/rr2/cdda/`,
  `/rankings/rr2/sprinters/` or `/rankings/rr1/standard/` on that host.
  Signed-in desktop/mobile browser interactions remain for owner review.
- Live remains `c387c8ef`, with readiness and signup HTTP 200 verified by
  OSWALD. Existing construction and edition release controls were preserved.
  The remote implementation was imported locally on 10 December 2026.

## Rules and Exploits launch preparation (9 December 2026)

- Owner confirmed Rules cover Rat Race 2.0. Standard is the primary official
  challenge; CDDA and Sprinters are for-fun offshoots. Recorded in DECISIONS.md.
- RULES_LAUNCH_REVIEW.md holds participant wording for review and the remaining
  gates. The older victory paragraph omits mandatory Expeditions; their exact
  deliveries and implementation are still pending and must not be presented
  as finalized. Avoid a fixed count of 35 dynamically discovered skills.
- OSWALD prepared commit 7a93adda to render existing managed edition and
  fair-play guidance alongside the Exploits catalogue. Six focused tests passed.
  Included in staging release `48bbe29c`, but not imported locally or live.
- Live Rules and Exploits remain closed. No content or release controls were
  changed on hosted environments. Review participant wording before publication.

## Local RC2 decompilation completed (5 December 2026)

- Canonical local dev on port 8001 and one logical reference worker ran
  decompilation job 4 through the existing queue. Status: Updated. Installed
  and decompiled build IDs now both read 27118762 (42.23.0-RC2).
- Validated output: `tgsrr_decompiled/build-27118762-job-4` beneath the local
  Project Zomboid installation. Build marker and key game sources verified;
  previous RC1 output preserved. This did not update the installed game.
- Local SQLite was behind `operations.0005`; applied that existing migration
  after an integrity-checked backup in `outputs/rc2-decompile/`. Other pending
  local migrations were not part of this task. Live/staging were untouched.

## Racer profile and run redesign rolled back (10 December 2026)

Staging web and worker are back on `0fce1cbe`. The guarded paired
rollback verified checkpoint `backup-20261210T040010Z-c1c8879b` and
restored the task actions saved by the `1e52bc80` rollout. The existing
profile, run and rankings templates and served assets match the restored
release. The compact rankings button and original occupation icon are
still present.

Development reverts `d722be52` and `d6698203` preserve the rollout and
redesign history. Further profile, run and navigation work is on hold
pending discussion with the project owner.

Twenty focused tests passed. Read-only staging checks confirmed the
construction gate and Truman McLain's existing approved run. Signed-in
visual review was unavailable. Production remained ready on `c387c8ef`
with signup returning HTTP 200.

## In-place tracker submission validation (10 December 2026)

Staging web and worker run `fc10e0b7`. Missing or invalid evidence is
shown above the selected evidence tab while the export, file selection
and timing fields stay in place. When all configured modes require
evidence, empty selections stop before a network request. Where optional
modes exist, the server reads the export and enforces the selected mode's
rules without reloading the page. Hosted settings currently have no
optional-evidence modes. The regular HTML response remains available.

The 60-test Django run, blocked-dialog regression and isolated JavaScript
interaction checks passed. Hosted form rendering, served assets and
readiness passed without submitting a run on staging. Signed-in browser
interaction was not directly checked. The previous `0707ef16` task XML
is under `G:\RatRace_Staging\backup-operations\paired-deploy-fc10e0b7`.
Live remained on `c387c8ef` with signup returning HTTP 200.

## Edition and mode rankings on staging (9 December 2026)

Staging web and worker run `0707ef16` through proxy 8009. The separate
Build column was removed from the mode boards. Eligible runs show the
build button before the sortable survivor name. Hosted normal, sample
and empty markup and served assets passed. The hosted boards had no
eligible build buttons. The test fixture and script checks covered the
build dialog, sign-in prompt and focus restoration. Previous
`ec4e9590` task XML is under
`G:\RatRace_Staging\backup-operations\paired-deploy-0707ef16`.

Release `ec4e9590` centered Rank and Build
headers and values are centered. Build's text label uses the same bold
weight as the sortable headers. Hosted sample markup, served CSS and
readiness passed. The previous `2a3e0159` task XML is under
`G:\RatRace_Staging\backup-operations\paired-deploy-ec4e9590`.

Release `2a3e0159` made headers
left-aligned with a fixed-width sort caret. Available metric columns use
the order Outposts, Kills, Skills, Days and Updated. The Rat Race 1.0
Hall of Fame omits Updated as configured. Hosted column markup, sort
values, the stylesheet and readiness passed. The previous `841a3a8f`
task XML is under `G:\RatRace_Staging\backup-operations\paired-deploy-2a3e0159`.

Release `841a3a8f` made the sorted
column highlights its full header cell. The white Progress info button
opens edition-specific weighting help separately from sorting. Hosted
markup for all four boards, served assets and readiness passed. The
previous `622cf17a` task XML is under
`G:\RatRace_Staging\backup-operations\paired-deploy-841a3a8f`.

Release `622cf17a` gave the Show
controls have a compact right-aligned row between the flat tabs and the
table. The table and footer share the frame. Hosted markup for all four
boards, the served stylesheet and readiness passed. The previous
`aceb82eb` task XML is under
`G:\RatRace_Staging\backup-operations\paired-deploy-622cf17a`.

Release `358720c6` strengthened inactive
ranking tabs use a stronger olive-toned fill, inset outline and readable
text. Popover subheadings use the same eyebrow class as the edition label.
Staged markup, served CSS and readiness passed. The prior `1b250df5`
task XML is under `G:\RatRace_Staging\backup-operations\paired-deploy-358720c6`.

Release `1b250df5` made Rankings opt
out of the shared tab crossfade and its temporary height adjustment.
The tab URL fragments still select boards without targeting a panel
element. The Show buttons stay on the right and sorting uses the column
headings. Descriptions below the tabs were removed and the scoring
popover uses styled subheadings. The shared Mods and Rankings popover
stays hidden during measurement and receives focus after positioning.

The guarded release verified checkpoint `backup-20261209T040014Z-37374c30`
and retained the `67b1adc6` rollback task XML under
`G:\RatRace_Staging\backup-operations\paired-deploy-1b250df5`. All four
hosted sample and empty views and their updated assets passed. Focused
script checks verified popover reveal order and single-panel tab
switching without animation or height adjustments. The RR1 boards have
different configured columns, which were preserved. Signed-in visual
behavior was not browser-verified. Live was ready on `c387c8ef`, with
signup returning HTTP 200.

The previous staging release `67b1adc6` introduced the current layout. All four mode
pages use the Mods page shell, mode-only headings, content-width tabs,
and a heading information popover with the selected board's scoring
explanation. The table toolbar places sort buttons on the left and page
size buttons on the right. Search was removed. Sorting and paging
preserve each recorded rank. Entry count defaults to 20 and is saved in
the visitor's browser. Previous and Next page through the board and are
hidden when everything fits on one page.

The rollout verified checkpoint `backup-20261209T040014Z-37374c30` and
saved the previous `9b40a8da` task XML under
`G:\RatRace_Staging\backup-operations\paired-deploy-67b1adc6`. All four
hosted sample and empty views and their assets passed. The 28 Django
tests and isolated JavaScript checks passed, including arrow boundaries,
stable ranks, synchronized header sorting and shared page size. A signed-in
staging browser tab was unavailable. Production remained on `c387c8ef`,
ready, with signup returning HTTP 200.

Staging superusers can open any mode page with `?preview=sample` for 46
fictional Leaderboard rows and 27 fictional Hall of Fame rows, or with
`?preview=empty` to check the table headings without results. Remove
the query parameter to return to actual standings. The examples are
generated in memory. To remove the fixture code, remove the preview
parameter handling in `mode_rankings`, the corresponding table-tag
branch and the staging banner. No database cleanup is needed.

The guarded deploy verified checkpoint `backup-20261209T040014Z-37374c30`
and retained the previous `090336be` task XML under
`G:\RatRace_Staging\backup-operations\paired-deploy-9b40a8da`. Hosted
normal, sample and empty views and served assets passed. The Django
suite passed 28 tests and an isolated JavaScript check exercised search,
pagination, stable ranks, cross-tab sort and page sizing. Signed-in
desktop and mobile layout were not reviewed in-browser. Production stayed
on `c387c8ef`, ready, with signup returning HTTP 200.

Staging release `090336be`
adds gold edition headings on compact dark bands and a stronger divider
before Rat Race 1.0. Hosted markup and the served stylesheet were verified.
The previous `48bbe29c` task XML for this follow-up is saved under
`G:\RatRace_Staging\backup-operations\paired-deploy-090336be`.

The flat Rankings
menu links to `/rankings/rr2/standard/`, `/rankings/rr2/cdda/`,
`/rankings/rr2/sprinters/` and `/rankings/rr1/standard/`. Each route
has Leaderboard and Hall of Fame tabs. The Hall of Fame link can be shared
with the `#hall-of-fame` fragment. The previous ranking URLs still respond.

Sign in at `https://dev.tgsrr.com/admin/login/` with an active staging
superuser, then open the preview URLs in the same browser session. The
existing construction and edition preview switches already allow this.
Anonymous browser access still shows the staging construction page.
All four authenticated views rendered against hosted data in a read-only
server-side check with both tab controls and the grouped menu. Signed-in
desktop and mobile browser interaction remains for owner review.

The guarded paired deployment verified checkpoint
`backup-20261209T040014Z-37374c30`, confirmed an empty migration plan, and
drained the former staging web and worker. The previous `c387c8ef` task XML
is saved under `G:\RatRace_Staging\backup-operations\paired-deploy-48bbe29c`
for rollback through the paired staging procedure. Live still reported
`c387c8ef`, ready, with signup returning HTTP 200. Release controls were
preserved. The staging bundle also contains the prepared Exploits guidance
from `7a93adda`.

## Rat Race 2.0 Rules and Exploits preparation

The Exploits route renders the existing managed **Exploit rulings authority**
section ahead of the structured published rulings. That section is the
editorial source for edition scope, accidental discovery and asking before
relying on uncertain behaviour. Keep its existing section name when editing
its blocks. The older managed ruling blocks remain available for reference.
Use the structured Exploit ruling records for the individual public entries.

Rules copy for review uses **Standard is the primary official Rat Race 2.0
challenge. CDDA and Sprinters are offshoots for fun.** Active mode records
allow those modes to exist, and ranking blocks can filter by mode. Any
official ranking or bounty eligibility decision needs its own explicit
configuration and verification. The draft win condition needs to reflect
the accepted Expeditions direction once its detailed requirements are settled.

## Integrity check contention reporting (7 December 2026)

The installed staging and live integrity checks now report a qualifying
capture overlap as a skipped invocation in event 4102. The previous
integrity receipt stays intact. Stale, failed, prolonged and abandoned
cases still alert. Capture actions and scheduled times were preserved.
See [reporting semantics and rollback](BACKUP_RESTORE_REHEARSAL.md).

## Production coordinated online backup enabled (7 December 2026)

Live web and worker run `c387c8ef` with coordination enabled. The proxy
stayed on 8013 for both public hostnames and now selects port 8000.
The previous web exited cleanly. Public signup probes passed across the
handoff. Three readiness probes returned 503 during the worker switch.

The installed live `OnlineCapture` and integrity-check rerun both
returned 0 for `backup-20261207T005949Z-8f643764` (179,537 entries).
The hourly check at 01:35 encountered the active capture mutex, and the
installed rerun recorded success at 01:44:59 UTC. Scheduled capture
remains at 04:20 UTC with hourly integrity at :35 and retention preview
at 05:20 UTC. See [backup evidence](BACKUP_RESTORE_REHEARSAL.md) and
[paired rollback](PRODUCTION_DEPLOYMENT.md).

## Hosted coordinated staging backup validated (7 December 2026)

Staging web and worker are both on `c387c8ef` with coordination enabled.
Staging proxy 8009, web port 8008, public release controls and backup task
triggers were retained. The real hosted capture produced
`backup-20261207T000701Z-c1d4f807`. A synthetic signup committed during the
fence and was excluded from the full restored checkpoint. Account sign-in,
all 5,146 populated file references and build `26486631` were verified.
The production release, routes and backup schedules were left unchanged.

Both installed staging backup actions now use the long-path-capable
`coordinated-c387c8ef` bundle. The installed integrity check returned 0
and recorded success at 00:43:47 UTC for the hosted package. Existing
triggers, task settings and capture mode were preserved. See
[the hosted rehearsal](BACKUP_RESTORE_REHEARSAL.md) for validation and
action rollback.

## Online backup candidate and recovery (6 December 2026)

The opt-in file-writer fence and isolated capture passed a complete application
backup and restore on a representative synthetic staging source. A signup
committed during the PostgreSQL snapshot and was absent from the restored
checkpoint. Both the public avatar and private quarantine relationships
survived restore. The recovered release and its idle worker started, and
readiness, sign-in, signup and static asset checks passed. See
[the backup and recovery rehearsal](BACKUP_RESTORE_REHEARSAL.md) for the
writer audit and hosted rollout gates.

Production and public staging remain on their existing releases and scheduled
backup paths. The next scheduled production capture is 7 December at 04:20 UTC.
The opt-in hosted launcher now shares the existing deployment mutex. It
requires coordinated web and worker processes on the same release before it
can capture. The current mixed-release staging preflight refused it as expected.
The representative online rehearsal restored a newly captured 178,234-entry
package and verified 5,147 database-to-file relationships and build `26486631`.
Capture and independent package verification took 7 minutes 45 seconds.
Restore through account checks took 14 minutes 36 seconds. The live and staging
backup schedules remain on their existing maintenance-based mode.

## Legacy production paths retired (6 December 2026)

After approval to drop the remaining obsolete connections, scope
checks matched the old proxy and web process identities and kept them
separate from live 8013/8014 and its worker. Repeated read-only database
samples found no open transactions or other active operations on the
legacy web processes. Their tasks were disabled and both web processes
were asked to stop cooperatively.

After the grace interval, only the obsolete proxies were stopped.
Four downstream connections on 8010 and two on 8012 were dropped.
Both old web processes, 8011 and 8000, then sealed with exit code 0.
No old listener or established connection remained, and no active web,
proxy, worker or database process was stopped. All 30 public signup
and readiness probe pairs passed from 22:05:03 to 22:05:36 UTC.

The old tasks, selectors, releases and protected configuration were
preserved. To restore rollback, enable and start the old web 8000 task
and proxy 8012 task, verify release `090a0bbb` and its retained worker
through 8012, then reroute both live hostnames only if authorized.

Full-backup preflight passed with one live web and one worker. The
scheduled integrity check and direct verification passed against the
existing package. Both schedules remain enabled. No capture or
maintenance was started. The next coordinated capture still uses the
normal maintenance and writer-pause process.

## Online backup feasibility and legacy follow-up (6 December 2026)

At the refreshed live inspection, 8010/8011 each had four established
connections and 8012/8000 each had two. Three distinct recipients on
8011 and two on 8000 still showed advancing notification polls. No
sample showed active non-notification SQL on those cohorts. This did
not identify each HTTP request. No retired process qualified for an
unambiguous cleanup. All 82 public signup and readiness probe pairs
passed, from 21:53:29 to 21:56:28 UTC.

The existing coordinated package still verifies with a 30-hour
freshness cutoff of 7 December at 10:20:54 UTC. Both production tasks
remain enabled. The next capture at 04:20 UTC will refuse before
maintenance if the extra trees persist. No production capture ran.

An isolated PostgreSQL 18.4 fixture using the staging binaries proved
one candidate online approach. It acquired an exclusive session-level
file-writer lock before starting a repeatable-read transaction,
exported that transaction's snapshot, used `pg_dump --snapshot` and
copied synthetic media and quarantine while holding the lock.
A separate signup-like transaction committed during the capture.
A cooperating file writer was refused until the lock released. A
separate `pg_restore` recovered the pre-snapshot signup and matching
file digests. The post-snapshot signup remained in the source, as
expected. Neither serving database was accessed. The disposable
cluster was shut down.

Before using this approach for the site, inventory and fence every
file writer, including avatars, admin uploads, generated artwork and
background file cleanup. Acquire the writer lock before any file
change and keep it through the matching database commit or rollback.
An older process that can still write files cannot participate safely
until it is retired or upgraded. Keep protected configuration stable
during capture, validate database references against the copied files,
and rehearse a full application restore on staging. Test normal signup
during capture and release of the lock on interruption. The current
coordinated capture guards and schedules were not changed.

## Legacy connection and backup follow-up (6 December 2026)

At 21:46 UTC, the 8010 → 8011 path had six established connections
and 8012 → 8000 had three. PostgreSQL sessions scoped to the retired
PIDs repeatedly ran notification queries for four distinct recipients
on 8011 and three on 8000. No sampled legacy session showed active
non-notification SQL. This identifies notification activity and the
affected accounts, but does not prove the HTTP request type for each
socket. No legacy process or socket was stopped.

Affected clients can close or reload their old signed-in tabs when
their work has finished. Recheck the proxy pairs and the old 8011
exit receipt afterward. Once 8000 has no outstanding requests, retire
it cooperatively while keeping its task and 8012 selector for rollback.
Before routing back to 8012, prestart 8000 and verify readiness.

The scheduled integrity check passed on `73712a56` against
`backup-20261206T042023Z-dd2d8d5e`. Both backup tasks remain enabled.
Capture is next scheduled for 7 December at 04:20 UTC. The capture
guard sees four live writer trees and expects one web and one worker,
so it refuses before maintenance while the older web trees remain.
The last package reaches its 30-hour freshness cutoff at 10:20:54 UTC.

The supported full capture stops writers and verifies that PostgreSQL
has no other live client before capturing the database and media.
A fresh coordinated package cannot be taken through this path while
signups continue. Keep the current package and schedules intact. A
zero-outage replacement needs a staging-tested cross-store snapshot or
a file-mutation hold that preserves a consistent PostgreSQL and file
checkpoint, plus a restore rehearsal before replacing the current
capture. A standalone database dump cannot replace the full package.

## Notification retirement fix live on independent extension

Both production hostnames now route to the supervised proxy on 8013.
Its independent selector points to web 8014 on `73712a56` with retained
worker `8271ae5`. The application tree matches the staging-tested
candidate. The handoff verified the exact checkpoint
`backup-20261206T042023Z-dd2d8d5e`, an empty migration plan, normal signup,
CSP and Turnstile sources. An isolated fallback returned the expected
branded 503 before public routing changed. A synthetic held request
returned HTTP 200 from 8000 after new requests reached 8014.

From 21:25:21 to 21:30:36 UTC, all 1,072 public probes returned their
expected statuses, including 224 after both routes applied. All 268
signup and resend probes per route returned 200, and all 268 www probes
preserved the canonical 301. There were no failed probes or extension
proxy errors. Registration stayed open and release controls were unchanged.

Deployment and protected backup tooling both resolved 8013 and the
supervised 8014 task. The scheduled integrity check passed against the
existing checkpoint. No new capture ran. The capture guard refuses
before maintenance while the additional web trees remain. The rollback
proxy on 8012 remains ready on `090a0bbb` via 8000.

At verification, 8010 and retired 8011 each retained six established
connections. The disabled 8011 task was still running without a listener.
The 8012 proxy and its 8000 web each had three established connections.
All older tasks and sockets were left alone. The new notification code
does not change those earlier requests. Graceful notification retirement
and browser reconnect were verified on staging, not by retiring a live
web during this rollout. Staging stayed on proxy 8009.

## Independent staging slot rehearsed (6 December 2026)

Staging serves `914a2db4` on web 8008 through the supervised proxy on
8009, with separate persistent selection and the retained worker
`875fe76`. Preparation left legacy selection 8006 and the disabled
8002 task untouched. Attempting to prepare again with 8008 occupied
was rejected before any task change.

From 21:06:12 to 21:13:11 UTC, 1,396 public responses matched expectations
through 8007 → 8009 → 8007 → 8009. Registration remained closed to
anonymous visitors and the Turnstile CSP stayed in place. While public
staging served from the rollback route, the out-of-rotation 8008 task
exited with code 0 and recovered under a new scheduled process.

A held ordinary readiness request finished on 8006 after the extension
selected 8008. The old authenticated notification stream kept sending
heartbeats until the final retirement was explicitly requested. After
public re-selection, 8006 exited cooperatively with code 0. A disposable
protocol client reached clean EOF, reconnected through 8009 and received
the refresh event and the fixture notification once. This was a protocol
test; the preceding staging handoff separately proved real browser
reconnect. The disposable participant and current test session were removed.

The staged backup tasks retained their schedule and now resolve the
connector's active route and web task. Integrity checks passed before
the switch, while the extension was selected, and after old-slot
retirement. Final read-only backup preflight found one web tree. No new
capture was run. The legacy proxy stays available; to roll back again,
first start its existing 8006 web task and verify readiness through 8007.
Production remains on `090a0bbb` through 8012 with signup open. The staging
extension does not yet define a production slot, proxy, or recovery layout.

## Notification fix live handoff blocked by occupied standby slot

The exact staging-tested release `67de82a6` is prepared on the live host.
Its affected files match staging, the production migration plan is empty,
and checkpoint `backup-20261206T042023Z-dd2d8d5e` verified. The installed
web and worker passed their compatibility check.

The live standby task, `RatRaceWebAlternate`, still owns the running
retired `8b7e1613` process on slot 8011. At preflight it was disabled
with no listener or exit receipt and had seven established connections.
The old proxy on 8010 also had seven established inbound connections.
The standard handoff cannot reuse that task while it is running. No
candidate service was started and `090a0bbb` was not retired. Public
readiness and signup stayed healthy on 8012 with the existing worker.
Four signup probes returned 200 and the www route preserved its 301.

The running 8012 proxy accepts only web ports 8000 and 8011 at startup.
The selector rejects a third port, and the serving proxy would return
maintenance if its shared selector named one. The web handoff and backup
tools also assume two named web tasks and the same port pair. An unused
loopback port alone is insufficient.

A non-disruptive extension would need a separate proxy with its own
selector and a new supervised web task. Rehearse that layout on staging
first, including backup verification, recovery to the old selection,
readiness-gated ingress switching, and held-request drain. Preserve the
existing live selector, proxy and tasks while bringing up the parallel
path. Production tooling would need to resolve and validate the new task,
slot and selector before switching ingress. The existing old notification
streams would still require a natural close or separate request-level
cleanup proof. No third-slot production changes have been made.

## Signed-in browser notification handoff on staging

Through proxy 8007, staging switched from `f881fa9e` on port 8002 to
identical application code in `67de82a6` on 8006. The owner kept the
signed-in in-app browser on the account page. PostgreSQL connection
metadata matched one notification polling session for the test
account to the old web PID before handoff, then to the new web PID
after handoff. Queries on the new slot advanced between samples.
The proxy recorded one outstanding request at retirement and then
a drain. The retired task was disabled and sealed with exit code 0.

All 135 public staging probes from 20:03:30 to 20:04:17 UTC matched
their expected statuses. At 20:04:36 UTC one authorized staging-only
in-app notification changed the account's server unread count from
seven to eight. The same in-app browser tab updated its badge from
seven to eight without a reload or navigation. Opening the bell then
showed exactly one item titled `Staging test: notification reconnect`.
No email was sent. Live systems and release controls were unchanged.

## Staging notification stream retirement trial

The notification iterator now honors the existing private web stop
signal before opening and after each three-second poll delay. Every new
stream sends the existing summary-refresh event after its readiness
event, including on browser reconnect. The menu keeps its existing
native EventSource, ID-based notification deduplication and periodic
summary fallback.

Four isolated notification tests passed. A candidate with separate
static assets was rejected by web/worker compatibility checking before
selection. The revised candidate `75781aaf` uses the common static root
and retains that guard. Staging selected it for the drain rehearsal.

Through proxy 8007, the compatible handoff moved staging to `f881fa9e`
on 8002. A held ordinary readiness request returned 200 from the old
release after the new release was ready. The old authenticated notification
stream reached HTTP EOF, the proxy reported two outstanding requests
and then a drain, and the retired process sealed with exit code 0.
The reconnected client got the refresh event and read one synthetic
notification created during reconnection and one after it, each exactly
once in the summary. All 90 public readiness/signup probes returned
their expected statuses. A separate staging test used Node's native
EventSource through an isolated local bridge. After controlled EOF, the
same EventSource automatically reconnected once and refreshed its summary.
Both disposable accounts and sessions were removed. An authenticated
in-app browser check remains pending.

Production remains unchanged. Existing live streams use the earlier
iterator, so changing release controls, expiring sessions, or resending
the old stop signal would not retire them. Closing or reloading an
affected signed-in tab can end its stream without server intervention.
Confirm a drop in the paired connections and verify that all requests
have drained before retiring either process. Targeted forced closure
would require request-to-socket evidence for the individual streams.
The unidentified ninth response prevents treating the whole old proxy
as notification-only.

## Retired live notification streams diagnosed (6 December 2026)

The connector's read-only goroutine profile showed nine HTTP handlers
waiting for the next chunk of an origin response body. Socket tuples
paired nine connector connections with the old proxy on 8010. The old
proxy had eight upstream connections to retired web slot 8011 and one
to the current web slot. The profile does not expose per-stream socket
tuples or URLs.

Read-only PostgreSQL sampling matched sessions to the retired web PID
by client port. Eight sessions advanced notification queries across
three consecutive four-second intervals. The exact retired release
polls notifications every three seconds and sends a Server-Sent Events
heartbeat after 18 seconds without a change. The stream has no maximum
lifetime and does not observe the cooperative stop request. The combined
evidence strongly implicates notification streams for the eight retired
web connections. The heartbeats explain why the proxy's 120-second
idle timer does not end them. The ninth response was not identified and
individual response URLs were not recovered.

No connection or production process was stopped. For the existing
release, retain the retired processes while their streams remain open.
A future staging fix should make the notification iterator observe
retirement or enforce a bounded lifetime, and verify that the browser
reconnects through the active proxy and refreshes notification state.
Exercise a held notification stream alongside ordinary signup traffic
and verify the old web task emits a clean shutdown receipt. Such a
change would apply to future processes and would not close these
existing streams retroactively.

## Request-drain proxy live (6 December 2026)

Both live Cloudflare routes now use `a12b2d84` on 8012. The connector
configuration and live socket samples confirmed the new listener.
Staging stayed on 8007. The standby proxy matched the staging code hash
and the original production maintenance asset. Its existing SYSTEM task
remains enabled at startup. Both live proxies share the unchanged web
selection on 8000, running `090a0bbb` with the retained worker.

The monitored window from 18:57:12 to 19:00:19 UTC covered 650 public
requests, including 210 after both routes applied. All 130 signup probes
returned 200 and all 130 www probes preserved the canonical 301. Readiness,
homepage and resend matched expectations, with no maintenance, 502s or
unexpected results. A separate 16 signup probes passed while a socket
sample verified Cloudflare peers on 8012. Installed deployment and backup
helpers both resolved 8012. The scheduled integrity check passed against
`backup-20261206T042023Z-dd2d8d5e`; no new backup was captured.

At 19:00:59 UTC the old proxy on 8010 still had nine established downstream
connections. Eight upstream connections still reached retired slot 8011.
That task remained disabled with no listener and no exit receipt. The
connections could not be classified at request level, so both processes
were left running. Rollback remains available by routing both live
hostnames back to 8010. No release control, live web or worker changed.

## Staging web-slot drain verified (6 December 2026)

Staging switched from `d90f9e03` on 8006 to `39ec7cac` on 8002
through the active 8007 proxy. The compatible worker `875fe76` stayed
running and the migration plan was empty. One synthetic readiness
request held across selection returned 200 from the original release
after a fresh request returned 200 from the new release. The proxy logged
two requests at retirement and then a drain event. The retired task
was disabled, recorded a cooperative exit code 0 and had no listener.

From 18:42:10 to 18:42:58 UTC, all 156 public responses matched their
expected status, including the closed public signup gate. Candidate proxy
stderr stayed empty and CSP still permitted Turnstile. Production stayed
ready on `090a0bbb` with signup open. No live process or connection was
changed.

The owner submitted the real browser Turnstile challenge through 8007.
At 18:51:01 UTC the challenged request reached credential verification
and received the expected rejection for the nonexistent test account
(request `c8d7320e2fff4bb0b0fe0daacb1863da`). Its failure counter advanced
from three to four and one accepted one-time token record appeared.

## Parallel staging proxy serving public traffic (6 December 2026)

Cloudflare now routes only `dev.tgsrr.com` to the `a12b2d84` proxy on
8007. The connector's configuration and its established peer on 8007
confirmed the route. Both staging listeners remain running. Four
post-switch socket samples showed no established upstream or downstream
connections on the original staging listener on 8005. That listener is
available for rollback.

From 18:18:00 to 18:19:09 UTC, 224 public probes returned their expected
statuses, including 136 after the connector applied the switch. There
were zero unexpected results or proxy maintenance responses. Public
signup remained gated and retained the Turnstile CSP. Staging readiness
reported `d90f9e03` and a healthy worker. Candidate stderr stayed empty.
The switch kept the same staging web slot selected, so this observation
did not generate a web-slot drain event. The held-request and timeout
checks were performed in the isolated proxy test. Browser CAPTCHA
acceptance through the new public listener remains pending.

Both production hostnames still point to 8010. Live `090a0bbb` returned
ready and signup returned 200. No production process or connection was
changed.

## Parallel staging proxy prepared (6 December 2026)

The `a12b2d84` proxy is running under `RatRaceStagingOriginProxyParallel`
on loopback port 8007. It shares the staging slot selector and reports
ready on `d90f9e03`. Direct checks matched the external staging homepage,
readiness, signup gate and admin sign-in statuses. The candidate retained
the expected CSP and Turnstile sources. Previous fixture tests covered a
held request across selection, idle socket closure and timeout isolation.

The Cloudflare connector still routes `dev.tgsrr.com` to 8005. No route
was changed. The cutover and external browser acceptance require an
authenticated in-app Cloudflare session. Both staging listeners are
running. Production stays on `090a0bbb` via 8010 with signup open.

## Retired proxy drain investigation (6 December 2026)

Live remains on `090a0bbb` via the existing proxy on 8010. At 17:53 UTC
eight established upstream sockets still linked that proxy to retired
slot 8011. The old task was disabled and had no listener. Uvicorn had
entered shutdown and was waiting for connections to close. Earlier
Windows socket ages ranged from 54 minutes to over 11 hours. A controlled
request on the installed Node version showed an ordinary free pooled
socket close after about five seconds with the original timeout setup.
Normal idle pooling alone did not reproduce the production symptom.
The running proxy has no per-request accounting or safe idle-only
control. These checks could not separate active or stalled HTTP exchanges
from a proxy/socket lifecycle defect. No sockets or live processes were
force-closed. Public signup and readiness probes returned HTTP 200.

The candidate uses one upstream connection per request and records
retirement counts and drain completion without logging request data.
An isolated test held an old-slot request across selection, confirmed
new-slot signup, observed immediate closure of completed upstream sockets,
and exercised the idle timeout while signup remained reachable. A
loopback shadow proxy using the real staging web slot matched its
readiness, CSP and access-gate responses. The public staging proxy was
not replaced.

For a future rollout, first test the candidate on a parallel staging
listener. Keep the existing listener available, verify direct candidate
headers and readiness, then switch staging ingress with public probes
running. Repeat the parallel-listener procedure on live only after
staging signoff and authorization, retaining the original listener for
rollback. Neither a candidate proxy nor a routing switch can classify
connections already owned by the current proxy. Leave that proxy
running while its old exchanges remain unclassified.

## CSP and IPv6 preview live (6 December 2026)

Live selected `090a0bbb` on port 8000 with the retained worker `8271ae5`.
Checkpoint `backup-20261206T042023Z-dd2d8d5e` passed integrity verification,
and the migration plan was empty. Before selection, the candidate served
signup and resend with the expected nonce and Turnstile policy. Cloudflare
served the same enforced CSP on signup, login and resend after selection.
Public signup remained open. Staging remains ready on `d90f9e03`.

From 17:02:50 to 17:04:16 UTC, 217 public probes returned HTTP 200,
including 73 signup probes. There were no maintenance responses, 502s or
timeouts. The disabled prior slot stopped listening, but its cooperative
shutdown receipt did not seal within the handoff deadline. The attempted
rollback was refused because that listener had already closed. The new
slot remained ready and selected. The old task was not forcibly terminated.

The follow-up at 17:07 UTC verified that the disabled old task owns a
distinct web process tree with no listening socket. Its Uvicorn log stops
at waiting for connections to close. Ten established connections from
the active proxy still reached the old process, and all 14 PostgreSQL
sessions belonging to it were idle. HTTP request inactivity could not be
established, so the old process was left running. Live readiness and
public signup still returned HTTP 200.

At 17:34 UTC eight established connections remained, each with a matching
socket on the active proxy. The installed proxy uses Node's default
upstream agent and has no runtime interface to distinguish or close idle
sockets for a retired slot. Its 120-second upstream timeout is an idle
timeout and does not establish a drain deadline. The handoff's fixed
wait does not verify request completion before attempting shutdown.
The old tree was left in place while those connections remain unclassified.
All 12 signup and all 12 readiness probes returned HTTP 200 without
maintenance. The owner also reported that live worked in their browser.

The approved home IPv6 /64 replaced its one matching exact IPv6 entry
on live. The exact IPv4, all other release fields, and the disabled live
IP preview master switch were preserved. Missing or invalid ingress proof
was rejected in the production-profile check. Real browser Turnstile
acceptance on live remains pending.

## Staging IPv6 preview and signup (6 December 2026)

Staging serves `d90f9e03` on port 8006 with CSP enforced and the existing
worker `875fe76`. The verified checkpoint was
`backup-20261206T162536Z-65a2865e`. Live stays on `8b7e1613` with signup open.

The owner's confirmed home IPv6 /64 replaced its single redundant exact
IPv6 entry on staging. The exact IPv4 entry and all other release settings
were preserved. Eighteen focused tests passed. Read-only requests against
the deployed staging code and settings confirmed the age gate and CSP for
the exact IPv4 and two rotating IPv6 addresses. An adjacent prefix and
missing or invalid ingress proof received the construction response.

The signed-in admin and theme signup previews no longer call live field
validation. Anonymous IP preview still requires age eligibility and runs
interactive validation after the age gate. The owner reported successful
browser signup and sign-in on staging on 6 December. Screenshots relayed
by the owner showed a signed-in account at 16:56, successful Turnstile with
the email retained at 16:58, and the dashboard after sign-in at 16:59 GMT.
This was owner browser acceptance. Server-side logs were not independently
inspected for these submissions.

## Staging CSP trial (6 December 2026)

Candidate `243202fe` adds a staging-only policy to Django HTML.
Public pages allow same-origin scripts, a per-response nonce for the
existing bootstrap, and Cloudflare Turnstile scripts and frames. Django
admin receives the object and base restrictions while retaining its
existing scripts and video embeds. Live settings have no CSP change.

Sixteen targeted tests passed using the staging Python runtime and an
isolated SQLite database. The wider run also reported three failures
in admin dashboard, operator copy and YouTube media refresh tests. All
three reproduced on the unchanged release. Turnstile provider responses
were simulated. Browser verification with real Turnstile remains pending.

Staging now serves `243202fe` on port 8002 with the existing compatible
worker `875fe76`. Live remains on `8b7e1613` with registration open.
Staging construction and registration gates and the existing IP preview
settings carried forward. The unauthenticated staging signup and sign-in
checks from a non-preview connection returned the construction response.
The enforced CSP passed through the staging proxy and edge. Real browser
acceptance needs an already-authorized staging preview connection.

The 5 and 6 December staging captures stopped before the database dump
because the installed `web-slots-543a572` bundle omitted
`Protect-RatRaceArtifact.ps1`. The helper was restored from the pinned
release and hash-verified. The standard scheduled capture and independent
integrity check passed for `backup-20261206T162536Z-65a2865e`. No backup
was deleted or restored.

The sampled public and direct signup responses had no CSP. Cloudflare
added its email decoder to the public browser-style response and returned
403 for a generic client. The direct live response returned 200 without
the decoder. These observations show differing responses at the edge.
Apple has yet to provide the request details needed for correlation.

## Account diagnostics live (5 December 2026)

- Promoted the staging-reviewed account diagnostics release `8b7e1613` after verifying the existing rollback checkpoint. No migrations. The standby web slot took traffic with the compatible singleton reference worker retained. The previous web task is disabled following a scoped drain and shutdown. Email correction stayed enabled, and registration and YouTube connect remained open.
- 660 public probes over 164 seconds recorded zero maintenance responses, zero 502s and zero unexpected results. All 165 signup probes returned HTTP 200.
- A synthetic invalid verification request returned HTTP 400 and its generated request ID matched the active web log. The synthetic link value was absent from the inspected logs. No mail was sent. Staging tested provider outcomes using fixtures, including 18 isolated PostgreSQL tests covering concurrency. Provider acceptance is separate from mailbox delivery. Earlier uncorrelated errors and historical log archives predate this release.

## Account diagnostics recheck (5 December 2026)

All 18 isolated PostgreSQL tests passed, including the two skipped
SQLite concurrency cases. A fresh 35-second staging comparison
recorded 140 public and 140 direct-origin probes with no unexpected
results. The earlier timeout batch did not recur and its cause
remains unconfirmed. The rotated staging log and mocked provider
checks passed again without sending email.

Automatic review rejected the attempt to promote `8b7e1613` after
the relayed approval because it requires trusted user authorization
for that exact production release. No live command executed.
Live remained ready on `c174cbeb`, with signup and YouTube open.

## Account diagnostics verified on staging (5 December 2026)

Staging runs `8b7e1613`. Account lifecycle events include UTC time,
a generated request ID, operation and outcome. When an account is
known, the event can include its internal ID. Mail failures include
the exception class and numeric provider status when available.
An accepted send means backend acceptance. A zero-send password
reset result is now recorded as failed acceptance. Public resend
and reset responses remain generic.

The hosted web disables raw Uvicorn request URLs and sanitizes
Django request and security warnings. A staging CSRF probe matched
its response request ID against the new slot's rotated web logs
without recording the probe query or password. A mocked provider
check under the installed settings distinguished a provider error,
no acceptance and acceptance. No real mail was sent.

Twenty-nine focused tests passed with two PostgreSQL-only skips.
The staging handoff recorded 388 probes with one batch of four
timeouts, zero 502s and zero maintenance responses. A separate
100-probe steady-state check was clear. The origin of the timeout
batch was not established.

Existing protected log archives can contain token-shaped paths;
the new format cannot reconstruct the older uncorrelated failure.
Automatic review rejected live promotion because it did not
recognize authorization for the account-audit release. Live remains
on `c174cbeb`, with signup and YouTube open.

## Reference worker dashboard fixed (5 December 2026)

Live and staging serve `c174cbeb`. The dashboard compared the worker
heartbeat with the web release alone. Both retained worker tasks
were already running with the configured compatible releases and
current heartbeats. Reference and artwork queues had no queued or
running jobs.

The dashboard now shares readiness's compatibility check and labels
a compatible retained worker as healthy. Missing and unexpected
heartbeats remain visible warnings. Seven focused checks passed,
and rolled-back admin fixtures verified the rendered live and
staging cards against their actual retained workers.

The web-only handoff restarted no worker. The correction gate stayed
active during overlap because both web builds use identical verification
code. Scoped cleanup retired the old live web. The rollout observed
380 expected staging probes and 616 expected live probes, with no
502s or maintenance. All 154 sampled live signup requests returned 200.

## Participant activity dots live (5 December 2026)

Staging and live serve `9347204c`. The participant admin list shows
green for a recorded page navigation within five minutes and red
otherwise. Hover and keyboard focus show the UTC timestamp or
No activity recorded. Reduced motion turns off the green pulse.
Status is evaluated when the list loads.

The only activity data stored is a timestamp, updated no more than
once a minute for authenticated document navigations. Anonymous
requests, API calls, background polling and prefetches do not count.

The single nullable timestamp migration applied online under bounded
PostgreSQL waits. Staging rehearsed failed startup and rollback.
Three focused tests passed on both SQLite and isolated PostgreSQL.
A staging browser verified hover, focus and both motion preferences.
Staging and live admin checks used rolled-back fixtures.

The rollout recorded 720 staging and 628 live probes with no 502s,
maintenance responses or unexpected results. All 157 sampled live
signup requests returned 200. Signup and YouTube stayed open. The
old web needed scoped shutdown after switching, then signup email
correction was re-enabled. The worker stayed running.

## Smaller header verification resend link live (5 December 2026)

Staging and live serve `6f54b4c5`. The compact resend link renders at
14.4px beneath the 16px password recovery link. The 390px sign-in
layout and full-page link stayed unchanged. Live resend returned 200.

Across 360 staging and 608 live probes, all responses matched
expectations, including 152 live signup responses. There were no
502s or maintenance responses. Registration and YouTube stayed
open. The old web required scoped shutdown after the switch, and
the signup correction gate was restored after that task stopped.

## Header sign-in verification resend live (5 December 2026)

Staging and live serve `4aeafd6c`. The desktop sign-in dropdown now
offers Resend verification email directly below Forgot your password.
The existing mobile Sign In shortcut opens the full page, which still
offers resend. Browser layout checks passed at 1280px and 390px.
The live resend route returned HTTP 200.

The template handoff needed no migration or maintenance. All 400
staging and 600 live probes returned expected results, including 150
live signup responses. The old live web needed scoped shutdown after
its listener closed. Correction was re-enabled after the old task
stopped. The retained worker kept running and registration and
YouTube connect stayed open. No verification email was sent.

## Signup email correction live (4 December 2026)

Staging and live serve `1c89177`. Pending signup confirmation shows
the submitted address and lets the original browser correct it.
Changing an address rotates its verification revision and invalidates
obsolete links. Delivery failure preserves the correction and offers
resend.

The bounded nullable-column migration applied while the old live web
served requests. The new web accepted signup before correction
was enabled. The old live task did not produce its normal drain
receipt and had remaining proxy connections after it stopped
listening. We kept correction disabled, waited out the request drain
window, and stopped only the out-of-rotation old process tree.
Correction opened after the old web and its connections were gone.
The existing worker stayed running. The verified checkpoint was
reused, with no capture or maintenance during the live handoff.

The staged failure and reversal rehearsal and final handoff recorded
680 expected public responses. The live handoff and gate activation
recorded 724 expected public responses, including 181 HTTP 200 signup
responses. There were no 502s or maintenance responses. Registration
and YouTube connect stayed open. Submission gates stayed closed.
Rolled-back staging and live fixtures verified address display,
correction and link invalidation with in-memory mail.

## Signup correction staging retry and lock rehearsal (4 December 2026)

Staging preflight still stopped before changing anything. The command
runner had a medium-integrity Windows token with Administrators
marked deny-only, even after the desktop app was relaunched. It could
not read protected staging proxy state. Staging and live remained
ready on the previous release, with live signup and YouTube open.

On isolated PostgreSQL, the new column returned SQLSTATE 55P03
when an old writer held a conflicting lock and the DDL waited no more
than its 250 ms lock budget. Old reads still worked. After the writer
released its lock, the Django migration applied with a 500 ms lock
timeout and an old-column query still worked.

The proxy regression confirmed that in-flight requests stay on the old
slot after switching. The current tooling has no supported barrier
that keeps corrections off until old verification handlers drain.
An uninterrupted live rollout needs that barrier and a rehearsed
expand with a short production lock budget. No production migration
or route switch was attempted.

## Pending signup email correction candidate (4 December 2026)

Candidate `875fe76` allows the original signup browser to see and
correct the pending email address. Correction requires an inactive,
pending registration in that session and applies resend limits. Every
address change rotates the verification revision, so returning to an
older address cannot revive its links. Failed delivery keeps the new
address and offers resend.

Fifteen focused SQLite checks and four isolated PostgreSQL checks
passed. PostgreSQL SQL adds one nullable UUID with no default or
data rewrite. The staging deployment stopped before backup, migration
or cutover because the Windows process lacked administrator access to
the protected staging origin state. Both environments remained ready
on the prior application, and public signup stayed open.

Production promotion requires a rehearsed expand and cutover. Check
the actual PostgreSQL lock budget with a bounded lock timeout before
adding the column. Switch and drain all old verification handlers
before allowing corrections. The existing web-only script excludes
these model, migration and authentication-path changes. A single
mixed-version handoff could verify an obsolete address. No production
deployment or maintenance was attempted.

## Maintenance page limited to outages (4 December 2026)

The public preview route was removed from both production proxies.
Anonymous GET and HEAD return 404 on the live hostname and through
the www canonical redirect. The normal homepage and signup stayed
available and YouTube connect remained open.

Cloudflare now uses the updated canonical listener. The parallel
listener was refreshed out of rotation and remains available for
rollback with the same behaviour. Deployment tooling confirmed the
canonical listener is active. The isolated staging rehearsal verified
the unchanged branded fallback and HTTP 503, Retry-After, and no-store.

The recorded cutover window covered 675 public probes over 2 minutes
14 seconds, with no maintenance responses, 502s or unexpected results.
The production application, database, and release controls stayed in
place. No production maintenance was selected for the check.

## Public maintenance preview and proxy handoff (4 December 2026)

Both production Cloudflare hostnames moved to the prepared persistent
proxy. The original listener remains running for rollback. Public
homepage and signup stayed available and YouTube connect remained open.
The public maintenance preview returns the same page as the fallback
with HTTP 200 and no-store, without putting the site in maintenance.

The cutover evidence covered 3,160 requests over 10 minutes 31 seconds,
with no 502s, maintenance responses or unexpected results. The owner
visually verified the public preview. Live application build and
release controls stayed unchanged.

Deployment tooling and the installed backup bundle now resolve the
serving proxy from the connector's live routes and reject split routes.
Lookup passed under the scheduled PowerShell runtime, and the
non-capture integrity check passed. The backup schedules stayed in
place and no coordinated capture was started.

## Standalone origin maintenance page (4 December 2026)

The proxy candidate uses the construction page's styling, fonts and
rat mark with temporary maintenance copy. Its generated page contains
all assets. HTTP 503, Retry-After and no-store are unchanged.

The isolated staging proxy forwarded the current app, served the
fallback and returned to the healthy slot. The same artifact rendered
offline at desktop and 390px, with no horizontal overflow at 390px.
The proxy test also exercised missing state and an unavailable app
slot. Neither public proxy was replaced. Public signup and YouTube
connect remained open on live.

The existing production proxy hardcodes the old page. Install the
candidate through a parallel listener and monitored ingress handoff.
Avoid restarting the existing public listener while it carries traffic.

## Primary streaming channel live (4 December 2026)

Live and staging now run `8271ae5`. The production cutover preserved
the owner's current release controls. Public signup returned HTTP 200
after maintenance. Workshop submissions, RR1 claims and updates, and
RR2 stayed closed. The release-control fingerprint matched before and
after deployment.

The coordinated rollback checkpoint passed verification. The data-only
migration applied successfully and found no production rows needing
adjustment. Branded maintenance lasted about 49 seconds. Across 750
public probes there were no 502s or unexpected responses. One web and
one worker were ready, and staging remained healthy.

The live account page rendered Primary as a non-interactive status.
A rolled-back fixture verified idempotent selection and fallback
without provider requests. The revised stylesheet returned HTTP 200.

## Primary streaming channel on staging (4 December 2026)

Staging runs `8271ae5`. Primary is a status indicator. Setting the
same channel again leaves the selection in place. A data-only repair
selects the earliest connected Twitch or YouTube channel for existing
accounts missing a valid primary. Valid choices are preserved. A
disconnect or consent loss falls back to an eligible remaining channel.

SQLite passed 32 focused checks and PostgreSQL passed 27. The staging
checkpoint verified. The data repair applied on the first attempt.
A verification path error returned staging to the prior app; a retry
activated the new app with the repair already applied. A rolled-back
fixture verified the rendered indicator, repeated selection and
fallback. No real provider connection was changed. Staging registration
and submissions remained closed.

Production deployment paused before cutover. Live was already serving
public signup with HTTP 200, in conflict with the instruction to leave
current release controls unchanged and keep public registration closed.
Workshop, RR1 claims and updates, and RR2 remained closed. The primary
channel migration was not applied to live.

## Sign-in protection live (4 December 2026)

Live now serves `7047ccd` with one ready web and worker. Staging
confirmed a real browser Turnstile submission server-side: the
disposable identifier advanced from three to four password failures
and a single-use acceptance was recorded. The release included the
shared network limits, the account-wide Turnstile threshold, and
email retention through the challenge.

Authentication settings and middleware required the planned cutover.
A fresh coordinated rollback checkpoint passed verification, and no
migration was applied. Branded maintenance lasted about 50 seconds.
The public cutover sample covered 660 requests with no 502s or
unexpected responses. Registration and submissions stayed closed,
the release-control fingerprint matched, and staging stayed healthy.

Live served the widget and revised form. A rolled-back probe verified
threshold and single-use enforcement with simulated verification.
Real provider acceptance was exercised on staging. Existing sessions
retain their original backend, covered by the isolated regression test.
No account was created and no email was sent.

## Sign-in challenge email retention on staging (4 December 2026)

Staging build `7047ccd` keeps the submitted email through the
participant, compact and admin challenge forms. The password field is
empty on the initial challenge and on retries. The compact handoff
posts the email with CSRF and clears its password before navigation.

The coordinated rollback checkpoint passed verification. No migration
was applied. The staging origin served the updated handoff and static
script, with no-store and an empty password field. Focused tests passed
23 checks with two PostgreSQL-only skips. Live stayed on `543a572`
and registration and submission gates remained closed. A real browser
submission still needs server-side Turnstile confirmation before promotion.

## Password sign-in Turnstile (4 December 2026)

A shared account counter requires Cloudflare Turnstile after three
wrong-password failures within 15 minutes of the first failure.
Email case and Unicode compatibility forms share the same counter.
Participant and admin sign-in share the counter across networks and
web slots. Password checks for one account are serialized on PostgreSQL.
A successful eligible sign-in clears the account counter. Challenge
failure and retries do not extend the window. Network attempt limits
remain in effect, and password recovery uses its existing controls.

Sign-in uses the configured Turnstile credentials and requires Siteverify
to return the request hostname and the password_sign_in action. A valid
token is consumed only once by sign-in in the shared database. Missing
credentials, invalid tokens and provider failures stop challenged
password checks until a valid challenge is completed or the window ends.
The widget must be configured for the deployed hostname. Existing Django
sessions remain supported through the legacy authentication backend.

This change is scoped to staging. Since it changes authentication
behaviour, stage both web and worker with a verified checkpoint and
branded maintenance rather than mixing old and new password routes.

Staging runs `8dc8e0a` with one ready web and worker. The coordinated
rollback checkpoint passed verification before cutover. No migrations
were needed. Origin checks and an unchanged release-control
fingerprint confirmed registration and submissions stayed closed.
Live remained on `543a572`.

Fourteen isolated PostgreSQL checks passed, including the concurrent
password-check limit. SQLite passed 23 checks with two PostgreSQL-only
skips. A rolled-back staging probe rendered the widget, blocked a
fourth password check across networks, admitted one password check
with simulated verification, and rejected token replay. Real browser
completion against Cloudflare remains unverified.

## Sign-in throttling on staging (4 December 2026)

The staging candidate adds shared fixed-window limits to public,
compact and admin sign-in. A network gets 30 attempts in 15 minutes
and a submitted account gets eight attempts on that network. Hosted
client addresses require the authenticated ingress proof. The limits
return generic errors, leave password recovery available and do not
lock an account across networks. Isolated PostgreSQL tests verified
that concurrent requests cannot exceed the attempt budget.
Staging runs application `6850e5d` with one ready web and worker.
A coordinated checkpoint passed integrity verification before the
branded maintenance cutover. No migration was applied. The deployed
Django stack returned HTTP 429 on the ninth invalid admin sign-in
attempt for a disposable identifier, with Retry-After and no-store.
The probe transaction was rolled back. Seven focused PostgreSQL
tests passed, including concurrent requests. The SQLite regression
run passed 25 checks with one PostgreSQL-only skip.

Post-cutover origin checks confirmed public sign-in and signup
remained behind construction, and the release settings fingerprint
matched the preflight value. Live stayed on web build `543a572`.
Public edge verification was unavailable from the shell.

## Registration-only launch readiness (4 December 2026)

The owner previously completed live signup, received the verification
email, activated the account and signed in. The current audit used
read-only live checks and isolated tests, with no mail sent or accounts
created. The signup age gate, field validation, verification recovery
and release previews passed 65 targeted checks. A read-only projection
of the proposed launch settings showed signup, sign-in, resend, About
and Privacy with both editions' closed ranking routes out of navigation.
Local mobile and desktop renders fit the viewport and the mobile menu
opened. The render did not load the external Turnstile widget.
The signed-in live desktop homepage and Mods page rendered normally.
Mods identified RR2 as in development, kept RR1 under its own rules,
and showed new Workshop requests as closed. The live browser viewport
override did not take effect, so anonymous live browsing and live mobile
layout remain unverified.

Public sign-in attempt protection is a launch blocker. The application
limits signup, field validation, resend and password reset. The sign-in
form has no application-level attempt limiter. Read-only Cloudflare
dashboard review confirmed the zone has no rate-limiting rules and its
only custom security rule applies to the separate scheduling host. Prior Outlook and
Hotmail evidence confirms mailbox delivery with Junk placement still
unresolved. The resend and thanks pages explain how to check Junk or
Spam. No new inbox-placement claim was made.

For the registration-only release, turn Construction off, turn
Registration on and disable IP preview for ordinary public testing.
Keep Workshop submissions, RR1 claims and updates and rankings, Rules,
RR2 and YouTube connect off. Preserve the saved per-feature Admin
preview settings. No switch was changed during this audit.

## Live no-maintenance web handoff verified (3 December 2026)

Live web now serves `543a572` through port 8011. The `715d2fd` singleton
worker continued running, and the old web on port 8000 drained cleanly
with its rollback task retained. Across 580 public probes over 144
seconds, there were zero maintenance responses, 502s or unexpected
statuses. Registration, public submissions and all other release
settings including IP previews matched the preflight snapshot.

Scheduled backup integrity passed on the alternate task using the
existing checkpoint `backup-20261203T222101Z-5a3eacbd`. No new
capture ran. Staging remains on `715d2fd`. See the
[live cutover receipt](PRODUCTION_DEPLOYMENT.md#first-live-no-maintenance-web-handoff-3-december-2026).

## Slot-aware backup tooling installed on live (3 December 2026)

Live backup capture, check and retention-preview task actions now use
`web-slots-d68c89f`, with previous task XML retained for rollback.
Live remains on `715d2fd` with the same serving web and worker.
Public registration and submissions remain closed, with IP preview
preserved. The selected live task on port 8000 and proxy on 8010
reported ready. Scheduled integrity and report-only retention preview
passed without a fresh capture. The next compatible web-only release
can use the [standard handoff](PRODUCTION_DEPLOYMENT.md#handoff-for-a-compatible-release)
when its checkpoint and compatibility checks pass.

## Compatible code-only handoff rehearsed on staging (3 December 2026)

Staging served candidate web `543a572` through its Cloudflare proxy while
the prior `715d2fd` worker remained healthy. A deliberately broken
candidate was refused. The valid candidate served for 30 seconds, then
the proxy restored the original web. All 844 public probes returned
expected statuses with zero maintenance responses or 502s. The staging
proxy remains supervised on port 8005, currently selecting the original
`715d2fd` web on port 8002. Live remains `715d2fd` with no host changes.

The [standard deployment process](PRODUCTION_DEPLOYMENT.md#handoff-for-a-compatible-release)
now provides a guarded code-only handoff command. The staging scheduled
backup integrity check passed after adopting the slot-aware bundle and
confirmed readiness through the selected origin and proxy. No new backup
was captured for the rehearsal. Production adoption still requires its
own authorization and backup-bundle update.

## RR1 rankings follow release control on live (3 December 2026)

The owner verified both RR1 pages with Admin preview off and on in
staging. Live now runs the same build, `715d2fd`. RR1 claims and updates
and public registration are closed. RR1 Admin preview is off on live.
Both ranking pages returned the RR1 closed message even through
approved-IP Construction preview. Outside preview, the two rankings and
signup still returned construction 503. Existing release settings and
staging were preserved.

The code-only release needed no migrations. Branded maintenance lasted
about 57 seconds, with zero 502s or other unexpected results in 604
public probes. One live web and worker are ready. Rollback checkpoint
`backup-20261203T222101Z-5a3eacbd` verified 5,160 entries and passed the
post-deployment scheduled integrity check.

The post-rollout audit confirmed that both hosts are healthy on
`715d2fd`. Construction is on. Public registration, Workshop submissions,
Rules, RR1 claims and updates, RR2 and YouTube connect are off on both
hosts. IP preview and Construction and Registration Admin preview
remain on. RR1 Admin preview is off on both hosts.

## RR1 rankings follow release control on staging (3 December 2026)

Staging `715d2fd` gates the Rat Race 1.0 Leaderboard and Hall of Fame,
their legacy redirects and navigation under RR1 claims and updates.
Both ranking routes returned the RR1 closed page with Construction
preview available and RR1 Admin preview off. Isolated tests from the
packaged release verified access and navigation when RR1 Admin preview
is selected. No saved release switches changed. The owner can review
both states with RR1 Enabled left off.

No migrations were needed. Verified staging rollback package
`backup-20261203T221603Z-7cca075e`. One staging web and worker are ready.
Live stays on `85c6550`.

## Live IP preview for signup acceptance (3 December 2026)

Live `85c6550` has IP preview enabled for two confirmed exact addresses.
The verified production ingress proof is separate from staging. The
approved addresses qualify for the existing per-feature Admin preview
flags, including Construction and Registration. Global registration and
submission gates remain closed. Both addresses reached the regular
signup age gate through the live proxy, and an unmatched public request
still received construction 503. The deployment checks did not submit
the form. The owner subsequently confirmed that live signup,
verification email delivery and activation, and sign-in all worked.
Disable IP preview in Release controls after the test. Accounts and
sessions remain.

Migration administration.0007 applied after verified checkpoint
`backup-20261203T214859Z-ae9f0780`. Live and staging are healthy on
`85c6550`. See the [cutover receipt and ingress runbook](PRODUCTION_DEPLOYMENT.md).

## Reusable IP preview controls on staging (3 December 2026)

Staging `85c6550` adds the IP preview toggle and exact public IP list
at the top of Release controls. Two owner-confirmed addresses are saved,
the master toggle is off and the staging ingress proof is verified.
Construction and Registration Admin preview are already selected.
Preview still follows each feature's existing flag, and testers
use the normal signup age and verification flow. Turning it off withdraws
IP eligibility without deleting accounts or sessions. See the
[IP preview runbook](PRODUCTION_DEPLOYMENT.md#ip-preview-ingress).

Migration administration.0007 applied after verified checkpoint
`backup-20261203T212807Z-37f81f3c`. Twenty-three isolated website tests
and the local proxy header-forwarding test passed. Staging is ready with
one web and worker. Anonymous signup and an invalid proof both returned
construction 503 with no-store. Live remains healthy on `884b5b8`.

The hostname-scoped Cloudflare rule passed the real staging ingress
check. The app accepted a normal edge request and one with a forged
caller proof, confirming Cloudflare overwrote the latter. Direct
loopback checks with a missing or forged proof were rejected. Signup
returned construction 503 and no-store for all four probes because
IP preview stayed off. The temporary observer was removed from the
serving configuration and staging readiness was verified afterward.

## Live website release and standard deployments (3 December 2026)

Live runs `884b5b8` with signup verification recovery and the revised
Mods catalogue and review flow. Both live Cloudflare routes use the
persistent proxy on port 8010. Staging runs the same application build
on its original port 8002. Construction and the closed registration and
submission gates are preserved.

The [standard deployment process](PRODUCTION_DEPLOYMENT.md#standard-windows-deployment-process)
defines when to prestart and switch an idle web slot and when to serve
branded maintenance for a writer pause or incompatible change. The live
promotion recorded zero 502s, about 76 seconds of maintenance and two
brief pre-migration pauses. Verified rollback checkpoint
`backup-20261203T203701Z-bcf3bc45` passed the post-release integrity check.
This supersedes the live deployment status in the staging notes below.

## Per-Mod-ID Workshop review on staging (3 December 2026)

Staging `fb3cf1d` reviews an exact Workshop ID and internal Mod ID pair.
The catalogue groups IDs with the same Workshop item and ruling. RR2
approval routes unresolved mod evidence to a moderator. Workshop and run
submissions remain closed. Live stays on `14442b3` pending review.

## Steam-backed Mods catalogue on staging (3 December 2026)

Staging build `baa68a1` pins Required and optional Recommended mods above
search. Steam category and subscriber caches refresh in the staging worker.
The official mod cached Hardmode and 3,270 subscribers on its first refresh.
Approved active-run snapshots could not support a trustworthy usage count
on staging, so the page shows Usage not yet available. Live remains on
`14442b3` pending review.

## Signup verification recovery on staging (3 December 2026)

Staging build `d7fa987` tells participants when a verification email could
not be sent and offers resend while keeping the account pending and inactive.
The recovery and subsequent resend passed isolated tests. Registration stays
closed on both hosts. Live remains on `14442b3` pending review.

## Registration readiness audit (2 December 2026)

Registration remains closed and the owner deferred the Rat Race 1.0 handover
until people register. Live signup GET and POST returned construction 503.
The normal account flow passed isolated checks. A simulated mail failure
returned 500 after saving a pending signup, and resend recovered it.
Priority before opening is a recoverable verification-delivery error flow.
See the live rollout plan for gates, delivery evidence and remaining checks.

## Revised admin navigation live (2 December 2026)

Live and staging build `14442b3` puts Game data, Website content, and Settings and
operations after Rules and mods in both admin menus. Game data separates
Catalogue, Map data, and Imports and updates, including the game reference
source and related jobs. The menus share ordering and permission filtering,
and group headings use the admin theme accent, a shaded strip and a divider.
Desktop and mobile staging checks passed. Live admin and readiness checks
passed after promotion. Verified live rollback checkpoint:
`backup-20261202T224722Z-d1d9f2b0`.

## Stock page headers and Rules release control live (2 December 2026)

The earlier live promotion `24dfd19` introduced the shared
headers cover the dashboard, profile, settings, Mods, both editions'
rankings, Rules and Exploits, and the missing and closed pages. Rules and
Exploits have an independent release control immediately after Workshop
submissions. Both new live Rules switches are off. Construction remains on
and existing public gates and previews were preserved. Live readiness
passed with one web and one worker after the two Rules migrations. Verified
rollback checkpoint: `backup-20261202T143619Z-f43d6efa`.

## Live Steam reference and scheduled backups (2 December 2026)

Live source 1 is authenticated. The installed public Steam build and recorded
decompile both identify `26486631`. Catalogue 42.22 review 1 was approved at
01:59 GMT on 1 December and artwork job 1 completed. The owner accepted the
remaining 205 expected artwork omissions. These results supersede the earlier
live Steam preflight. The owner saved the separate Steam Workshop Web API key.
Live name search and exact-ID lookup both found the official challenge mod.

Live daily backup capture, hourly integrity verification and daily retention
preview are scheduled on OSWALD. The first scheduled capture verified 5,160
entries in `backup-20261202T012904Z-0e7c07d1` and restored live readiness.
The separate scheduled integrity check and report-only preview both passed.
See the [maintenance and recovery record](BACKUP_RESTORE_REHEARSAL.md).

## Steam branch discovery (1 December 2026)

Implemented an explicit worker-backed Steam branch refresh, build IDs,
installed-branch display, protected-branch labels and retained last-successful
metadata. Installation remains a separate POST action. Migration operations.0005
adds metadata fields and supports discovered branch names. The broader 63-test
operations run found two unrelated run-registry layout assertion failures;
Steam branch tests passed; both layout failures reproduced on the previous build.
All 30 focused tests passed locally and on OSWALD. Staging runs `1528835` with
the styled refresh control, readiness HTTP 200 and one web/worker. Real worker
job 3 returned public (26486631), 42.19 (24929653), 42.21 (25485521), legacy41
(24928713) and pre-release (27032869), with no protected branches returned.
Installed public build 26486631, manifests and decompiled reference stayed
unchanged. Browser review confirmed populated choices and separate actions.
Final checkpoint `backup-20261201T001825Z-0b7ed878` passed 5,161 checks.
After owner review, live also runs `1528835` with operations.0005 applied.
The authenticated branch form rendered and readiness passed. Live Steam
authentication and reference installation are still pending.

## Google verification submitted (30 November 2026)

Owner approved submitting the corrected Google package with the existing demo.
Rat Race Production (`top-vial-516118-f2`) now shows data access under review;
branding is verified. Scope remains `openid` plus `youtube.readonly`. See
`docs/YOUTUBE_VERIFICATION_DEMO.md` for the receipt. Await Google's response at
`dev@sentineltech.co.uk`. Construction and all closed public release controls
remain unchanged. This supersedes the unsubmitted status in older entries.

## Live Steam and catalogue preflight (30 November 2026)

Live source 1 has no configured Steam account, installed build or matching
decompile. No update, decompile, catalogue-review or artwork jobs exist. The
catalogue has 34 existing entries. SteamCMD, Java and Vineflower are present.
The Steam Web API environment key fails the format check and has no encrypted
record. The owner must connect Steam in live admin with administrator
reconfirmation and Steam Guard if prompted. Update, decompile and catalogue
review preparation can follow. The configured branch default is Stable.

## Clarified YouTube evidence policy (30 November 2026)

Public-only applies to API picker discovery and caching. The owner explicitly
allows participants to paste unlisted links. Provider checks accept accessible
public/unlisted supplied IDs without caching them in the picker; private and
unknown visibility remain missing. Privacy/form wording explains deliberate
unlisted sharing. This supersedes the broader public-only restriction below.
OSWALD deployed `668389ec` to staging after verifying all 5,161 entries in
`backup-20261130T194919Z-12faf525`. All 55 focused tests passed. Readiness
returned HTTP 200 with one web and one worker. No migrations applied. The
privacy notice served the revised wording and public gates remained closed.
Switches, previews, providers and connections matched the baseline. After owner
approval, OSWALD promoted the same build to live and verified readiness, public
privacy wording and closed intake. Discovery receives upload metadata before
applying the public-only picker filter. Google verification remains unsubmitted.

## Public-only YouTube evidence (30 November 2026)

Owner requires public videos only. Refresh drops unlisted/private videos;
picker and form choices exclude cached nonpublic or unknown-visibility items.
Provider VOD checks mark nonpublic YouTube evidence missing rather than valid.
Manual links without provider verification still require moderator checks.
Privacy and form copy describe public evidence. OSWALD deployed `0a7da0e7`
to staging after verifying all 5,161 entries in
`backup-20261130T192740Z-eedb513e`. All 55 focused tests passed on OSWALD.
Readiness returned HTTP 200 with one web and one worker. No migrations applied.
The staging privacy notice served the updated language, and public intake,
RR2 and YouTube connect remained closed. Existing switches, previews, providers
and connections matched the baseline. Live stayed on `57a8fd74` with the same
process IDs and settings. Google review remains unsubmitted. Correct the saved
scope justification about unlisted access before submission.

## Construction homepage HTTP success (30 November 2026)

During construction, exact homepage GET/HEAD requests return HTTP 200 with
the existing construction content and no Retry-After header. Other blocked
routes and homepage writes retain HTTP 503 and Retry-After. No release switches
or page copy changed. Ten focused maintenance/access tests pass, including
homepage HEAD, query strings, POST rejection and blocked YouTube/submission
routes. After owner approval, OSWALD promoted staging-tested `57a8fd74` to
live and confirmed the same results over anonymous HTTPS. Google branding checks
must not be retried without owner confirmation.

## Construction font loading (30 November 2026)

Preload Derelict Rough and Oswald SemiBold with matching anonymous font requests.
The construction shell uses font-display block for these two faces, giving them
a short browser-controlled loading window instead of immediately painting Impact.
Body text stays readable; fallback remains available if font loading is slow or
fails. Live and staging run `3621cd32`. Both preloads and font-face URLs match,
and the downloaded bytes match the repository fonts. HTTP serves both with the
generic octet-stream type. Construction and public release gates remain closed
for intake. See the [live rollout record](LIVE_ADMIN_ROLLOUT_PLAN_2026-11-29.md).

## Shared About footer modal live (30 November 2026)

Both public shells now include an About the Rat Race footer link and the same
server-rendered description of the challenge, evidence, Workshop suggestions
and optional Discord/Twitch/YouTube connections. Twitch and YouTube are
described as read-only. JavaScript opens the shared branded dialog; `/about/`
provides the complete open dialog over the appropriate homepage without JS.
Only exact GET/HEAD `/about/` bypass construction. Other release gates remain
unchanged. Nine construction/access tests and JavaScript syntax checks passed.
OSWALD deployed `9d789399` to staging. Anonymous About GET and HEAD return
HTTP 200 with the full dialog over construction. The homepage footer links to
About and public intake stays closed. Normal-shell rendering passed in an
isolated test. Browser review confirmed opening and closing. Staging now runs
`a5305588` with a single header Close control and About-specific styling
matched to the Workshop submission dialog. After owner approval, the same
dialog is available on live in `3621cd32`. The heading, kicker, single Close
control, privacy link and versioned assets were verified over public HTTPS.
Google settings were untouched.

## YouTube connection release control (30 November 2026)

Added independent YouTube connect and admin-preview switches, both off by
default. Closed public connections show Currently Unavailable in account
settings, including reconnect. Connect and callback routes enforce the same
policy. Preview is restricted to active superusers. Existing connected accounts,
media access and disconnect are unchanged. Enable public connections after
Google verification; enable admin preview for further consent demonstrations.
Migration administration.0005 adds the switches without changing existing ones.
Live and staging run `365d35a5` with both new switches off. Fifteen release-control
and admin-preview tests passed, including blocked OAuth entry and callback
and allowed disconnect. Deployed staging checks verified the admin row and
unavailable UI. After owner review, live checks confirmed the new controls,
closed routes and preservation of the existing YouTube link. The test profile
enables YouTube connect for unrelated integration tests.

## Privacy modal live during construction (30 November 2026)

The privacy URL now renders a homepage backdrop and automatically opens the
shared privacy dialog. Construction uses the independent construction shell,
without public navigation, even for preview administrators. When construction
is off, it uses the published managed homepage. The complete policy is rendered
in an open dialog before JavaScript runs, providing readable no-script content
and real homepage links. JavaScript enhances it to a modal with scrolling content,
header/footer controls and URL history. Close on direct entry replaces the URL
with `/`; linked opening supports Back and Forward. Policy copy is unchanged.

Seven maintenance/privacy tests and JavaScript syntax checks passed. Isolated
browser checks covered desktop, 390px mobile, close, reopen, Back and Forward.
After owner review, live runs the staging-accepted `07f8d4de`. Readiness
returns HTTP 200. Anonymous privacy GET and HEAD return HTTP 200 with the full
policy over construction and no primary menu. The modal, action toast and
notification assets are served. Construction and the existing admin previews
remain in place. Public intake, RR2 and publishing remain off.

## Privacy and notification presentation ready for staging review (30 November 2026)

The construction footer now links to the existing privacy notice. Only GET and
HEAD on the exact privacy URL bypass construction; public intake stays closed.
Public-site Django action messages use the shared toast, including soft navigation,
with a readable no-JavaScript fallback. Error and warning toasts remain until
dismissed. Field validation remains beside its fields. The notification popover
has a branded header, All/Unread controls, scrolling list and persistent footer.

Eleven focused privacy, action-feedback and notification tests passed. JavaScript
syntax checks passed. A synthetic browser preview confirmed desktop and 390px
mobile layouts and the country-update toast. Staging runs `85441b56` with
readiness HTTP 200. Signed-out privacy GET and HEAD return HTTP 200, and the
construction footer links to the notice. The notice's configured logo and
favicon load as PNGs. Live remains on `4114051` pending owner review.
The broader RegistrationTests run was stopped after it did not complete; its
result is not counted as a pass. Local browser startup also exposed an existing
outdated development database schema, so visual checks used an isolated fixture.

## Canonical production hostname (30 November 2026)

Use `https://tgsrr.com` for live admin, account links and provider callbacks.
Cloudflare redirects HTTP and HTTPS requests for `www.tgsrr.com` to the HTTPS
apex with the path and query intact. Live and staging readiness returned HTTP
200. Anonymous live access remains behind construction. Twitch browser OAuth
passed on the apex, and the owner confirmed live Discord connected. The
encrypted production YouTube client passed offline validation. A fresh live
connection with the authorized Google test user is next. Staging Discord's encrypted record passed
offline validation. A fresh staging Discord OAuth flow remains to be verified.

## Release controls layout deployed to live (30 November 2026)

The Release controls admin form displays the existing switches in a table with
Enabled and Admin preview columns. Row descriptions sit under their names, with
one expandable explanation for admin preview. The existing form and release
policy continue to own validation, persistence and permissions. The owner
reviewed staging and approved live deployment. OSWALD now runs
`4114051cb10456fa5a169123279b2f051cbef44b` with the existing live database and
release switches. Construction remains on. Public intake, RR2, publishing and
all admin previews remain off. See the [live rollout receipt](LIVE_ADMIN_ROLLOUT_PLAN_2026-11-29.md).

## Live provider acceptance (29 November 2026)

OSWALD runs `33cc694f`. The owner signed in and accepted the admin logo.
Graph is encrypted and passed authentication and delivery to both test
mailboxes. General Outlook Inbox placement remains open. Turnstile is encrypted
and passed browser/server acceptance. Construction is on. Public intake, RR2,
publishing and all admin previews are off.

The owner saved a restricted live OpenAI moderation key in encrypted storage.
Offline validation passed, and the deployed adapter approved a synthetic image
after HTTP 200 from OpenAI. The avatar upload UI remains untested. Twitch
app authentication passed. Browser OAuth acceptance is next. Discord, YouTube
and Steam Web API still need live setup. See the
[live rollout record](LIVE_ADMIN_ROLLOUT_PLAN_2026-11-29.md).

## Admin logo deployed and accepted (29 November 2026)

Owner confirmed live superuser creation and successful admin sign-in. The logo
file is intact; construction intercepts its public media URL. Commit `33cc694f`
adds `/admin/branding/logo/` behind the existing active-staff admin permission
check, serving only the configured logo or favicon with private/no-store caching.
Both admin logo locations use it. Four focused tests passed locally and on
OSWALD. Direct owner confirmation in OSWALD unblocked deployment. Live now runs
`33cc694f`, web and worker ready. Staff-session verification returned the correct
PNG with private/no-store caching; anonymous requests redirect to admin sign-in.
The owner's live browser screenshot confirms the logo renders and release
`33cc694` is running. Construction remains on, public intake/RR2 off. No schema
changes; staging untouched. Verified rollback backup:
`backup-20261129T205214Z-41b0d8d9`. Next: live provider configuration/acceptance.

## Live application deployed, owner bootstrap next (29 November 2026)

Direct OSWALD approval unblocked execution. Live runs cc16cf5 with one web/worker
ready, fresh baseline32 migrations and no pending migrations. Construction on;
all public intake, RR2, publishing and admin previews off. Admin login reachable,
public routes503. Staging unchanged. Verified rollback and derived presentation
checksum are recorded in [rollout receipt](LIVE_ADMIN_ROLLOUT_PLAN_2026-11-29.md).
Owner must create the first superuser interactively on OSWALD, then complete
provider, Steam/catalogue and recurring maintenance acceptance. No password in chat.
Earlier blocked/preflight entries below are historical, not current rollout status.

## Live rollout approved, execution blocked (29 November 2026)

Owner approved admin-first live installation, fresh database setup and brief
interruption, with construction on and all public intake/RR2 off. Automatic
approval review in the OSWALD execution task rejected the cutover command because
relayed permission was not accepted as direct owner authorization. Command did
not run: no backup or live changes; live6582cc4 and stagingcc16cf5 remain ready.
Direct owner confirmation in that OSWALD chat is required to resume. No password,
provider key or Steam Guard input has been requested yet.

## Read-only live preflight (29 November 2026)

[Deployment and rollback plan](LIVE_ADMIN_ROLLOUT_PLAN_2026-11-29.md) records
healthy old live release6582cc4, disposable pre-launch database (owner confirmed),
fresh-baseline requirements and protected rollback pairing. The generic live
process matcher defect is resolved in `cc16cf5f`, with local/host regression tests
and zero overlap in actual live/staging process trees. Staging deployed cleanly;
all 12 live process IDs and task definitions were unchanged.
Live configuration and recurring maintenance need provisioning during the separately
authorized rollout. No live changes made. Next: owner review of the prepared live rollout plan.

## Current handover checkpoint (29 November 2026)

See [the final staging handover record](RELEASE_HANDOVER_2026-11-29.md) for the
pinned `cc16cf5f` application, verified presentation export and current settings:
construction on, public intake/RR2 off, all five admin previews on. Approved
copy/policy/reviewer ownership is complete; older outstanding wording below is
historical. Microsoft mailbox review found no reply after the 28 November 14:18
escalation. The 18:15 GMT unattended backup check passed (exit 0, event 4100),
closing the 17:15 missed-check follow-up; all 5,161 entries also passed independent
verification. No repair, manual task launch, deployment or settings change was made;
live untouched. Live provisioning and public opening remain separately authorized.


## Branded error responses (29 November 2026)

Deployed `4c81ccf7` to staging. Public 403 and CSRF rejection pages use the site
layout, safe explanatory copy and Return to home. Existing admin permission
layout is preserved. HTTP 400 and 500 use a standalone construction-style brand
shell without request context processors or database-backed navigation. Status
codes are retained, responses are no-store and exception details are not shown.
Six tests passed locally and on the staging host. Deployed handlers were rendered
without deliberately failing the public service; 400 and 500 also passed with
database access blocked. Anonymous construction remains HTTP 503. Initial drain
timeout recovered, retry succeeded; one web and one worker ready. Release flags
and provider connections preserved. Live untouched.

## Branded missing pages (29 November 2026)

Deployed `ee115bbd` to staging. Missing pages now retain the site layout and
show Page not found with a Return to home link, HTTP 404 and no-store caching.
`/participants/` is not a participant directory; individual profile routes remain
unchanged. Four error-view tests passed locally and on staging, covering missing
routes, missing profiles, construction protection and existing admin permission
behaviour. Read-only admin preview confirmed the branded 404; anonymous visitors
still receive construction with HTTP 503. Initial web drain timed out, recovery
and retry succeeded. One web and one worker ready; release flags and provider
connections preserved. Live untouched.

## Submission presentation alignment (29 November 2026)

Toolbar refinement deployed in `c9e8701d` (layout `ed4c544f`): compact source
tabs align left with persistent outlines, rounded tops and active top accent,
following admin_record.css run-local-tabs. Shared stopwatch sits at the right
of the same row. Popover opens below; evidence section and outer submission card
allow it to extend without clipping. Browser checks at 1440x1000 and 390x844
confirmed tab placement, timing input, Done and fully visible footer. Five focused
duration tests passed. Two initial web-drain attempts recovered; final layout
and clipping follow-up cutovers succeeded. Staging one web/one worker ready,
release flags and provider connections preserved. Live untouched.


Source tabs deployed in `0b7196f3`: From my channel and Paste a video link
replace the radio selector. Active tab uses an amber underline and joins its
panel; timing remains shared beneath. ARIA tab/panel relationships, one tab stop,
Arrow keys and Home/End navigation preserve source isolation and error reveal.
51 focused tests and JavaScript syntax passed locally. Browser checks at
1440x1000 and 390x844 verified keyboard switching, inactive fields disabled,
selected states, shared timing and no mobile horizontal overflow. Staging is
ready with one web and one worker after drain timeout recovery and clean retry.
Release flags and provider connections preserved; live untouched.


Evidence-source refinement deployed in `283ae2ce`: channel picker and manual
broadcast URL are separate alternative panels. Source switches disable inactive
inputs and supporting clips, including clips returned by an in-flight refresh.
Existing server validation still rejects conflicting sources. Removed Additional
broadcasts from this submission UI. Supporting clips now uses a two-column row
with Add clips aligned at the right and errors on their own row.
Shared Video timing sits beneath both sources. Its stopwatch opens upward to
avoid section clipping, with a styled header, content body and footer matching
the site's dialogs. Clear is secondary and Done primary. Browser checks at
1440x1000 and 390x844 verified source isolation, clips opening/selection, shared
timing retained across switches, focus tooltip and no mobile horizontal overflow.
No run was submitted. All 51 focused duration/submission tests passed locally.
Staging final assets and connected preview verified, one web/one worker ready;
release flags and provider connections preserved. Earlier drain timed out and
recovered before final clean cutover. Live untouched.


Latest refinement deployed in `0374c018` (implementation `f696129b`): replaced
Video timing card with a 44px stopwatch button beside the streaming channel.
Click/tap opens an anchored popover with HH:MM:SS Start and optional End,
Clear and Done. Values remain in the form; hover or keyboard focus shows the
chosen range, and the button highlights when timing is set. Escape and outside
click close it. Timing validation opens the popover for corrections.
Browser checks at 1440x1000 and 390x844 confirmed desktop/mobile placement,
range retention, keyboard-focus tooltip, Escape and Clear. Mobile popover stays
inside the viewport without shifting the form. Five duration tests and JS syntax
checks passed locally and on OSWALD. Authenticated staging preview returned 200;
one web and one worker ready. Release flags and provider connections preserved.
Rollback backup `backup-20261129T131816Z-b90f8247` verified. Live untouched.


Compact-heading refinement deployed in `517f2e94`: headings now sit above the
bordered card bodies. Replaced font glyphs and their extra circles with an 18px
outline SVG info icon matching VELMA's Lucide Info style, retaining 44px hit
targets. VELMA reference: prototype/components/ui/alert-type-icon.tsx (read only).
Browser checks at 1440x1000 and 390x844 confirmed compact equal-height bodies,
external headings, mobile help within the viewport, click opening and Enter
closing. Five focused tests passed locally and on OSWALD. Staging recovered
from the initial web-drain timeout and deployed on retry with the verified
backup below. Release flags and provider connections preserved. Live untouched.

Presentation refinement deployed in `0d01c8b2`: two equal-width, equal-height
desktop cards, Streaming channel and Video timing, replace the three-column
row below. Both duration fields are grouped in the timing card. Shortened
channel copy and moved guidance into floating native details disclosures with
44px labelled controls. Cards stack below 700px; timing fields wrap when needed.
Browser review at 1440x1000 and 390x844 confirmed card alignment, mobile stacking,
help placement, click toggling and keyboard Enter toggling. Five duration tests
passed locally and on OSWALD. No form submitted or provider changed. Deployment
recovered from the initial web-drain timeout and completed on retry with the
verified rollback backup below. Flags and connections preserved, live untouched.

Final owner clarification implemented in `e526f632` and `e7a072d2`: channel
connection/selector, start time and optional end time share one desktop row;
all three stack below 700px. The picker remains below the row when connected.
Inputs now use HH:MM:SS durations, including hours above 24, with seconds retained
internally. Existing seconds-based callers remain compatible. Shared RR1 and
evidence-edit form hints also use the duration format. Blank end means through
the end of the video. Invalid ranges and oversized pasted values produce field
errors, including safe redisplay. All 51 focused tests passed on OSWALD.
Deployed `e7a072d2` after verified rollback backup below; initial web drain timed
out, recovery and retry completed. Browser checks at 1440x1000 and 390x844
confirmed the three-column row, mobile stack and valid 27:00:01/blank-end input.
No run submitted. One web and one worker ready, flags and connections preserved.
Live untouched. This supersedes the earlier separate timestamp-row layout.

Timestamp follow-up: deployed `18a715d8` with 180px timestamp inputs grouped
on the left on desktop and stacked below 700px. Help text remains beneath each
field; additional broadcasts retains full width. Browser measurements confirmed
both inputs at 180px at 1440x1000 and 390x844, with matching desktop y positions
and matching mobile x positions. Mobile visual check passed. CSS specificity
matches the shared number-input rule so the scoped width wins. Cache version
updated. No form submitted or behavior changed. Staging recovered from an initial
web-drain timeout, then deployed with the verified rollback backup below.
Release flags and provider connections preserved; live untouched.

Desktop follow-up: `2b4fbf09` top-aligns the submission Return to dashboard
action with the header content, matching the profile action. Bumped the CSS
version to refresh cached styling. Deployed to staging using the verified
rollback backup below; the first web drain timed out, staging recovered and
the retry completed. In-app browser checks at 1440x1000 and 390x844 confirmed
desktop top alignment and the retained mobile action below the description.
No form submitted. Release flags and provider connections preserved; one web
and one worker ready, anonymous construction response still 503. Live untouched.

Owner chose a dedicated submission page using the profile page's spacing and
navigation, not a modal. Fixed a CSS cascade conflict where the generic card
padding added a second inset around the submission sections. The submission
card now uses the participant page width, compact Dashboard / Submit a run
breadcrumb and Return to dashboard link. Numbered form steps remain, with
reduced narrow-screen nesting and padding. The shared admin preview banner is
now a compact expandable summary, preserving the detailed list and public-closed
message without dominating mobile screens. Form behavior and release gates are
unchanged. Six preview tests passed locally and on OSWALD.

Deployed `e05cca65` after verified backup `backup-20261129T131816Z-b90f8247`.
The first backup encountered a cooperative shutdown timeout; staging recovered
and the retry/cutover completed. No migrations. In-app browser visual review
at 390x844 and 1440x1000 confirmed the updated card spacing, breadcrumb, return
link and collapsible banner. No form was submitted. Temporary viewport override
was reset. One web and one worker ready; owner-set release/preview flags preserved,
anonymous access remains construction (503), Eury connected with 20 videos.
Live untouched.

## Per-feature admin preview implementation (29 November 2026)

Added five database-backed, off-by-default Allow admin preview controls next to
the public switches. Only active authenticated superusers qualify. Construction
and individual features are independent. Viewer-aware navigation, managed pages,
rankings and participant pages follow those controls; provider callbacks can
pass construction for an authorized superuser. Normal authentication, state,
CSRF and feature validation remain. Privileged responses are private/no-store.
Public and admin templates show the preview banner. Registration is form preview
only while signed in; permitted feature actions otherwise can write real data.
Workers, publication and approval services retain their public release gates.

Migration: administration 0004, five false-default fields. Existing public
switches are preserved. Local acceptance covers independent overrides, active
superuser requirement, anonymous/member/staff blocking, immediate disable,
navigation and managed pages, and simulated Google callback access without a
token exchange. Eury's connection is not used in tests.

Deployed `e5cbb500` to OSWALD staging after verified backup
`backup-20261129T120444Z-45b13fd4`. Migration 0004 applied; all 80 isolated
tests passed on the host. Read-only admin rendering confirmed five unchecked
preview fields for an active superuser and no view/edit access for regular staff.
All existing public values were preserved, including RR2 off. One web and one
worker are ready; Eury remains connected with 20 cached videos. No real OAuth
exchange or revocation was exercised. Live and billing untouched.

## Next: verify closed-site admin access on staging (29 November 2026)

Historical plan, now implemented and covered by the isolated access tests and
staging deployment receipt above. Actual production consent recording remains
part of the separately authorized admin-first rollout.

Owner agreed to record Google's production consent/picker demonstration during
the admin-first live rollout, not in an additional demo environment. See
`DECISIONS.md` and `YOUTUBE_VERIFICATION_DEMO.md`. Live rollout remains separately
authorized; this documentation changes no provider configuration or release gate.

The immediate remaining check is whether construction mode permits the authorized
admin participant flow and Google callback while keeping public access blocked.
Also check the separate RR2 gate protecting the picker. This bypass has not yet
been verified and must not be assumed. Inspect the implementation and test admin,
ordinary-participant and anonymous behavior on staging, preserving Eury's
connection. Only then rely on that setup for production recording. Public app
description/privacy disclosures remain a separate Google publication dependency.

## Restore rehearsal and Google preparation (29 November 2026)

Fresh isolated hosted restore passed for the active application schema:
5,161 manifest entries verified, 191 integrity checks matched, and restored
YouTube credentials/cache/retry jobs reduced to zero. Synthetic submitted
references, offsets, review note and result survived. Provider calls were blocked;
the temporary database was stopped and its listener/process absence verified.
See `BACKUP_RESTORE_REHEARSAL.md` for the receipt and exact counts.

An inactive rollback schema contains one historical connection outside the
sanitizer's configured schema. Keep it offline and exclude or reconcile it before
activation. Original owners/grants were not tested. Current staging has no
pending closure/revocation jobs; Eury remains connected with 20 videos and RR2
off. Live and billing untouched.

Google production branding was inspected without changes. Homepage/privacy
links and logo remain blank; the production client has only the live callback.
`YOUTUBE_VERIFICATION_DEMO.md` contains the concrete field inventory, existing
rat asset and recording script. Remaining Google work requires public app/privacy
pages and a working production-client demo route, followed by recording and
verification submission. These were prepared, not published or submitted.

## YouTube closure and restore safeguards (29 November 2026)

Account-closure requests now immediately disconnect YouTube and queue encrypted
revocation work, even when account history needs review or is on hold. Direct
participant deletion also queues revocation without a network call inside the
delete transaction. Pending retry jobs no longer block account deletion and
survive with their participant reference cleared. Rolled-back closures do not
send revocation or leave queued jobs. Reconnect is blocked during pending closure.
Eury is not part of the tests and must remain connected on staging.
Callback processing locks the participant and checks pending closure/revocation
before exchanging an authorization code. Two regression tests cover an OAuth
flow started before closure or disconnect. Final callback/lifecycle checks:
23 tests passed locally on `061a1267`.

The new `sanitize_restored_youtube` command previews counts by default. In an
isolated restored database only, `--apply --isolated-restore` additionally
requires `YOUTUBE_RESTORE_SANITIZATION_ALLOWED=True` in restore-only settings.
It removes all restored YouTube connections/cache and obsolete retry jobs, makes
no Google requests and preserves submitted references/results. This prevents
old credentials or revocation jobs from being reactivated after recovery.
It is not an automatic reconciliation of newer deletion requests; follow the
mandatory offline recovery checklist in `BACKUP_RESTORE_REHEARSAL.md` before
reopening any restored service. Never run it on the active staging database.

Privacy notice version 2026-11-29 describes API use, read-only access, metadata
lifecycle, disconnection, closure, retry credentials, submitted references,
unlisted evidence visibility, exports and Google's privacy/revocation/terms
links. Closure confirmation explains the immediate YouTube disconnection.

Validation: 65 isolated lifecycle/storage/retention/redaction tests passed.
After adding closure POST acceptance, 23 focused lifecycle/privacy/closure tests
passed. Restore tests cover preview, refusal without restore-only configuration,
idempotent cleanup and no Google requests. No actual host restore or real
Google revocation was performed. Live and Eury remain untouched.

Staging deployment acceptance: `061a1267` deployed after verified rollback
backup `backup-20261129T091752Z-392a3c25`. All 74 isolated tests passed on
OSWALD. No migration was required. One web and one worker are ready; Eury
remains connected with 20 cached videos, no pending revocations and RR2 off.
Public privacy version 2026-11-29 and the closure warning were verified with
read-only requests. Release switches and credentials were preserved. No hosted
closure, disconnect, restore sanitizer or Google revocation was executed.
Live and billing untouched. The fresh hosted rehearsal is now recorded above;
operator reconciliation and Google production disclosures/demo remain open.



## YouTube lifecycle fixes deployed to staging (29 November 2026)

User approved simulated Google testing instead of a disposable real account.
Do not disconnect Eury. The worker now checks connected accounts daily (on its
hourly lifecycle tick), refreshing tokens and actual channel metadata separately.
At 29 days stale channel snapshots, display names/URLs and picker cache are
cleared even if Google is unavailable. Submitted IDs, timestamps, participant
notes and review/run outcomes are unchanged. Connection identifiers remain for
reconnection; they are not picker metadata.

Definitive invalid_grant removes credentials, scopes and cached metadata and
requires reconnection. Access-token HTTP 401 gets one refresh/retry; client
configuration errors, quota errors and outages do not imply revoked consent.
Disconnect removes local channel/cache data immediately. Remote failures retain
only an encrypted revocation token plus retry bookkeeping in a durable outbox.
Successful or already-invalid-token revocation deletes that record. Pending
retries block reconnect for that participant, preventing a later retry from
revoking a newly connected grant. Outbox retries run hourly, up to 50 per tick;
failures and pending counts appear in worker logs. Account deletion preserves
queued revocations through a nullable participant reference.

Migration: registry.0002_youtube_revocation_outbox. No hosted disconnect or
synthetic failure injection is needed for deployment. Simulations cover expired
consent, temporary failure, channel rename, stale inactive metadata, remote
retry, already-invalid token, reconnect blocking and access-token refresh.
Validation: 99 focused tests passed with one PostgreSQL-only skip; after adding
three further lifecycle cases, all 24 lifecycle/storage tests passed. Isolated
migration drift check reported no changes. Real Google revocation remains
untested by owner choice. Backup/export deletion policies and final public
OAuth disclosures/verification remain separate launch work.

Final release candidate `2b0827f3` passed all 28 focused tests on OSWALD.
Pre-cutover checks found one connected account, 20 cached videos and no
accounts due for maintenance. Consistent participant-before-channel locking
protects concurrent callback, disconnect and maintenance operations.
Deployed `2b0827f3` to staging with migration
`registry.0002_youtube_revocation_outbox` applied. Ready with one web and one
worker; RR2 remains off. Eury is still connected with all 20 cached videos.
The worker lifecycle tick reported no accounts due, failures, expirations or
pending revocations. All release controls and credentials were preserved.

Verified rollback package `backup-20261129T025503Z-8a4bf7ed` contained 5,161
manifest entries. The first backup attempt timed out during web shutdown;
staging recovered and the retry verified successfully before deployment.
Final cutover drained and sealed both shutdown logs. No real consent was
revoked. Live, production credentials and billing were untouched.


## YouTube picker accepted; remaining lifecycle checks (29 November 2026)

Owner tested staging as Eury with the Eurymachus YouTube channel. Refresh
returned 20 recent videos with titles, thumbnails, publication dates and
durations; selecting a video displayed its highlighted Selected state. No run
was submitted. RR2 was temporarily enabled for this test; the owner confirmed
it was switched off afterwards.

Local focused authorization, callback, disconnect and evidence/cache checks:
14 tests passed. Synthetic failure probes confirmed that OAuth `invalid_grant`
remains a generic HTTP 400, and remote revocation HTTP 503 is silently ignored.
Source inspection found no periodic consent maintenance or channel-metadata
refresh/expiry. A media refresh requests channel contentDetails only; it does
not refresh the stored title or channel snapshot. Interactive HTTP 401 marks
reconnection required but leaves credentials and cached metadata in storage.

Next: implement monitored consent/channel maintenance, definitive-revocation
cleanup and durable remote-revocation retries, with disposable-data acceptance.
Preserve submitted video IDs, timestamps, notes and run/review outcomes. These
checks do not establish complete Google production readiness. No real consent
was revoked and no live website, credential or billing changes were made.
Hosted verification confirmed staging `58e66c99`, RR2 off, one connected
YouTube account, 20 fresh cached videos and zero expired rows. All 15 isolated
staging tests passed. No hosted records or configuration were changed.
See `YOUTUBE_OAUTH_READINESS.md` for the current checklist and evidence.


## Minimal YouTube evidence deployed to staging (29 November 2026)

RR1, RR2 and revision saves now strip redundant YouTube titles/URLs and retain
video IDs and selected timestamps. Watch URLs are generated for display, review
and approval. Additional YouTube references are normalized too; participant
notes and run results are preserved. Pasted URL timestamps are retained.

Picker cache expires after 29 days, checked hourly by the existing worker and
before picker use/refresh. Successful refresh replaces the recent-video cache,
removing older/private/missing entries; temporary API failure preserves fresh
cache. Token refresh no longer pretends channel metadata was refreshed.

`normalize_youtube_evidence` previews existing submission/revision conversion;
`--apply` applies it transactionally after a staging backup. No schema migration.
OSWALD deployed `58e66c99` after verifying fresh rollback package
`backup-20261129T013659Z-3b9b5d65` (5,161 manifest entries and seven provider
secrets decryptable offline). The first backup attempt timed out during web
shutdown. The original release was recovered and the backup retry succeeded.
On staging, all three evidence tables were empty. Preview, apply and repeat
preview each returned zero for RR1, RR2 and evidence revisions.

The new release is ready with one web and one worker, both prior shutdown
logs sealed, external admin login reachable and release switches preserved.
The worker ran expiry and found zero expired rows. The deployed watch-link
and timestamped embed helpers passed with unsaved synthetic evidence. Picker
refresh and expiry were checked with isolated fixtures. At deployment, no signed-in picker
refresh was performed; owner acceptance is recorded above. Live, production credentials and billing were untouched.
Consent, revocation and channel-metadata lifecycle work remains separate.


Validation on OSWALD and in the earlier local run: 86 focused tests ran with
one PostgreSQL-only skip, including 11 new storage/cache tests. The earlier
broader registry run reported 471 tests, OK with two PostgreSQL-only
skips, using a fast test password hasher. Four exclusions were explicit:
`test_blocked_staging_delivery_is_generic_and_never_calls_provider` failed its
warning-log assertion; `test_verified_run_is_player_facing_after_sign_in` failed
its "Back to RatRacer" text assertion; both notification-stream tests were
excluded after the broad run stopped progressing around them. These checks
remain outstanding, not reported as passing. No migration changes detected
against an isolated in-memory database. The normal local database has a prior
migration-history inconsistency and was not repaired or modified for this task.

## YouTube evidence storage decision (29 November 2026)

Owner agreed to separate the temporary picker cache from submitted evidence.
Refresh/expire picker metadata; retain only video ID, selected start/end times
and participant notes in submissions and revisions. Build URLs when needed.
Do not automatically expire or revalidate submitted IDs. This supersedes the
audit's blanket treatment of those references as metadata needing cleanup.
See `DECISIONS.md` and `YOUTUBE_OAUTH_READINESS.md` for the agreed scope.
Next: implement this separation and picker lifecycle, then test on staging.
Only documentation changed; live and hosted data remain untouched.

## YouTube data lifecycle audit (29 November 2026)

Source audit found outstanding API-data retention and deletion work. Local
disconnect removes the linked account and video cache, but detached RR1/RR2
evidence and revision copies remain. No periodic consent check or complete
30-day metadata refresh/expiry mechanism was found. Existing two-year moderation
retention and reviewed account closure do not establish YouTube compliance.

`YOUTUBE_OAUTH_READINESS.md` records the source evidence and acceptance work.
The privacy draft no longer suggests ordinary evidence retention justifies
keeping API data after disconnect. Publication and Google verification remain
blocked on implementation and acceptance. Next: a focused YouTube lifecycle
change, beginning with a preview inventory and provenance of stored copies.
No hosted data deletion, deployment, credential or live website changes occurred.

## Google domain verified and public copy prepared (29 November 2026)

Owner-authorized Cloudflare root TXT addition succeeded. Google Search Console
confirmed ownership of `tgsrr.com` for the production project account. Retain
the verification record. Routing, mail, billing and website content were unchanged.
`YOUTUBE_OAUTH_READINESS.md` now contains concrete homepage and YouTube privacy
copy for review, branding values, and the outstanding policy/retention audit.
Recommended next step: approve the copy and prepare it on staging before any
separately authorized live publication. Construction and intake controls can remain
in place while informational homepage/privacy content is made public.

## Production OAuth verification gaps (29 November 2026)

Owner confirmed secure credential storage. Search Console has no properties
visible for the production project account, so domain ownership needs establishing
or an existing verified owner identifying. Branding has the correct name, contacts
and authorised domain, but no homepage/privacy links or logo. Read-only live checks
confirmed both homepage and privacy URL still show construction. The readiness
document now includes the demo sequence and the dependency on a working flow using
the production client. No DNS, billing, live website or OAuth publishing changes
were made. Next: resolve domain ownership before preparing public-page approval.

## YouTube public OAuth preparation (28 November 2026)

Inspected Google Cloud staging consent, audience and scopes. Staging remains in
Testing; its missing homepage/privacy links and developer contact typo are now
corrected and saved. The public release needs a separate production project and
sensitive-scope verification. After explicit owner authorization, created
`Rat Race Production` (`top-vial-516118-f2`) without adding billing. OAuth
onboarding is saved after owner-authorized acceptance of Google's API Services
User Data Policy. OpenID and read-only YouTube scopes are saved. The production
web client `Rat Race Production Website` is created with the production callback.
After explicit owner confirmation, accepted the separate YouTube API terms and
enabled YouTube Data API v3. Google confirmed both operations. The one-time
secret was subsequently saved securely by the owner; no secret is in the repo.
The app was not published and no credentials were installed into either website.
See [YouTube OAuth readiness](YOUTUBE_OAUTH_READINESS.md) for the proposed setup,
draft scope justification and remaining domain, public-page and demo evidence.
The live website was untouched.

## Public copy and navigation review (28 November 2026)

Staging `46a91c1` serves the completed Workshop, privacy and Development copy
corrections. Closed Workshop intake shows a clear status and public Discord
guidance. The catalogue shows only required item `3554864233` for RR2 and
preserves RR1's existing rules. The privacy page and footer modal describe
automatic avatar approval or rejection, pending human review when screening
cannot finish, and how to ask for review. The approved Development statement
is served on its direct page and in the footer modal. On 28 November 2026,
the approved statement was also published on Steam Workshop item `3554864233`.
The published description had no disclosure, so the section was appended.
The saved description exactly matched the original text plus that section;
the title and all existing description text and formatting were preserved.
Steam confirmed saving and the public item page displayed all three paragraphs.
No website deployment or release-control change was made for this follow-up.

Eight public staging destinations passed: home, Mods, both RR1 rankings,
privacy, Development, signup and login. Public navigation retained both RR1
links and hid the RR2 rules, exploits and rankings, which also rejected direct
access. Both RR1 transfer notices are visible with no update invitation.
The gallery remains unpublished. Twenty-four focused tests passed. Both
shutdown logs sealed and staging is ready with one web and one worker.
Release switches and protected configuration were preserved. Live was untouched.

## RR1 rankings before handover (28 November 2026)

Staging release `a17ec32` keeps the RR1 Leaderboard and Hall of Fame visible
and shows the approved transfer notice alongside their ranking explanations.
Public checks confirmed both navigation links, the empty-state wording,
original weighting and no update invitation with current intake off. Isolated
tests exercised both pages with intake off and on and verified the notice can
be removed independently of results. The presentation round-trip test passed.

Only the two managed ranking introductions were updated on staging. The
canonical presentation checksum is
`3d554a1c3b81a4876db009ab1a928b01ded88b5423ce8ebb63fca172dc3ac2a7`.
After reconciled handover, remove the transfer sentence from both Introduction
fields and the package, preserving the RR1 status and ranking explanations.
Recovery package `backup-20261128T162506Z-0a5e8654` reverified. Both shutdown
logs sealed, one web and one worker are ready, switches stayed as set and
live was untouched.

## Homepage introduction and RR1 pre-handover check (28 November 2026)

Staging release `5efb6cf` serves the approved introduction on the managed
homepage. The two introductory text rows were updated in place. Registration
is open, so anonymous visitors see the account invitation and existing Discord
link. Workshop intake is off, so the Workshop invitation is hidden. Three
focused tests passed, including all four switch combinations and a presentation
round trip. The canonical presentation checksum is
`5a226a47ebbc62b083df5ffc50455a228d9015c732933f588dad6543bf5d6861`.

Both staging RR1 rankings pages returned “No eligible records yet.” The fresh
application schema contains zero RR1 runs and submissions. The Leaderboard
says RR1 is still running and refers to eligible survivors in approved
updates. The Hall of Fame says RR1 is still running and that active runs
can continue submitting updates. RR1 intake is currently off. Rankings copy
and navigation are pending owner review.

The cutover reverified recovery package
`backup-20261128T162506Z-0a5e8654`, sealed both shutdown logs and reached
readiness with one web and one worker. Release switches and protected
credentials were preserved. Live was untouched.

## Workshop edition policy (28 November 2026)

Staging release `ac922948` shows the approved Rat Race 2.0-only policy
on the required-mod card and in More Info. The public Workshop page
served both approved paragraphs and item `3554864233`. Rat Race 1.0
retains its existing rules. The owner approved launching with that required
mod only, with participants submitting other mods for review once Workshop
intake opens. No initial rulings import is needed. Eurymachus will review
Workshop requests initially. Additional reviewers will sign up, then the owner
will assign their reviewer roles. Initial Workshop review coverage is settled.
Next: approve public homepage copy and navigation, including whether empty RR1
rankings should be visible before handover. No intake or role changes were made.

The first cutover timed out waiting for staging web connections to close.
The stalled web task was recovered on the prior release before retrying.
The retry reverified recovery package `backup-20261128T162506Z-0a5e8654`,
drained and sealed both shutdown logs, and reached readiness with one
web and one worker. Release switches, protected credentials and the
backup and retention-preview schedules were preserved. Live was untouched.

## Narrow account menu alignment (28 November 2026)

Staging release `08b2f8fc` centres the account links and Sign Out within
the narrow layout, with full-width targets and the active left accent.
Public staging served `site.6e5236b5ca48.css?v=20261128-account-menu` with
the expected rules. Source review confirmed the rules stay within the
existing narrow container query. The owner subsequently confirmed the mobile
menu looks good, closing the authenticated visual acceptance check.

The first backup attempt timed out while draining the staging web task.
The old release was recovered and the retry verified package
`backup-20261128T162506Z-0a5e8654` with 5,161 manifest entries and all
seven provider secrets decryptable offline. The final cutover sealed both
shutdown logs and reached readiness with one web and one worker. Staging
stayed public for testing with registration on and Workshop, RR1 and RR2
off. No account action was triggered. Live and operations tasks were unchanged.

## Verification result sign-in link (28 November 2026)

Staging release `b4c198a6` adds a sign-in prompt and button after successful
email verification. OSWALD verified the success, invalid, expired and unavailable
template states without using any verification token. Four targeted tests
passed. Staging is ready with one web and one worker, construction off and
registration on. No mail or signup was triggered. Live was untouched.

## Outlook delivery review and next acceptance checks (28 November 2026)

Microsoft Outlook sender support accepted case `01M8H67433KDT0E7DWGKYYEKH1`
under the owner-authorized Greg.Jones business account. Inbox placement remains
unresolved, pending Microsoft's investigation. The approved submission contains
the sender domain, staging URL, observed Microsoft shared outbound IP,
authentication/filtering verdicts and test timestamps, not verification tokens
or the recipient address.

The 12:54 GMT staging verification passed SPF, DKIM, DMARC and composite
authentication but received SCL 5 and Junk delivery. Outlook uses Standard
filtering and the sender domain is not blocked. Reporting that message as Not
junk, without a safe-sender override, did not resolve the next test: the fresh
13:26 GMT verification also arrived in Junk. Delivery to the mailbox is proven;
inbox placement remains unresolved. The reset journey subsequently passed,
as recorded below.
The owner confirmed successful Eury email verification in a mobile screenshot
at 14:21. Microsoft returned an automated no-IP-mitigation response at 13:46;
the owner-authorized human-review reply was sent and verified in Sent Items
at 14:18 on the same case.

The owner has now confirmed Eury sign-in, password reset and sign-in with the
new password, rejection of the used reset link after signing out, and successful
Twitch and Discord connections returning to the correct staging account.
Both connections display correctly on mobile without clipping or overlaps.
Reset mail arrived in Junk too; functional acceptance does not close inbox
placement. Evidence is owner-reported browser acceptance on rebuilt staging.

The owner completed a signed-out reset request with the real staging Turnstile
keys and reached "Check your email" without errors. Together with the rejected
invalid-response probe, this closes Turnstile staging acceptance.
OpenAI accepted a synthetic avatar with the replacement restricted key, Steam
Web API lookup and name search passed, and the owner confirmed the correct
YouTube channel in Settings. Google consent remains in testing. Final public
copy/navigation, required-mod policy and reviewer ownership remain for owner
sign-off. Next: review that content and policy with the owner, while Outlook
inbox placement and public YouTube OAuth readiness remain separate open items.
Do not repeat accepted verification/reset/Twitch/Discord or RR1 rehearsals.
See ADMIN_FIRST_ACCEPTANCE_2026-11-28.md for current remaining gates.
Staging construction is off and registration on for the authorized owner test;
preserve these controls until testing finishes. Live remains untouched.

## Signup submit guard (28 November 2026)

Staging release `596cbaec` keeps Create account disabled while fields are
invalid or checks are pending. Edits recheck after a debounce, and Enter follows
the same submit guard. OSWALD passed the Node harness and four focused Django
tests, verified the versioned script and CSS, and confirmed signup returned 200.
The existing staging switches and email policy were preserved. No signup was
submitted, no mail was sent, and live was untouched.

## Floating signup validation feedback (28 November 2026)

Staging release `179255da` renders signup validation in a small floating bubble
attached below its input. The bubble wraps at narrow widths and shares an
accessible live region for server and live validation errors. OSWALD verified
the rendered markup, served CSS, JavaScript harness and four Django tests.
Registration, staging email policy and existing signup data were preserved.
No signup was submitted, no mail was sent, and live was untouched.

## Staging nickname validation (28 November 2026)

Staging release `934d71f6` checks nickname availability 500 ms after typing
stops and checks immediately when the field loses focus. The versioned script,
Node validation harness and three focused Django tests passed on OSWALD.
Registration and unrestricted staging email remain enabled for owner testing.
The rollout did not create an account or send mail. Live was untouched.

## Staging signup email policy (28 November 2026)

Staging release `8eb1ffba` validates the recipient policy in signup, resend
and password-reset forms before delivery. The owner enabled
`STAGING_EMAIL_ALLOW_ALL=true` for staging signup testing. The two existing
allowlist entries remain available if the setting is switched back to `false`.
OSWALD verified the effective policy after a cooperative staging restart.
Construction remains off and registration remains on. The existing pending
signup was preserved, and no verification email was sent during the change.
Live was untouched.

## Mobile signup date selector (28 November 2026)

Staging release 8d9dbbde replaces the blank/overflowing native iPhone DOB input
with three accessible required selectors, initially blank. The layout uses the
existing signup container breakpoint. Four focused tests and served markup/assets
passed on OSWALD; actual iPhone visual acceptance remains with the owner.
No DOB was submitted and no account created during deployment verification.
Registration remains open for owner testing; all existing switch values and
provider credentials were preserved. Live untouched.

## Singleton Close fix deployed (28 November 2026)

Commit 4cb907de makes Close return to the admin dashboard for Release controls
and Website settings, matching Branding. Previously the list URL redirected back
to the singleton form. JavaScript syntax and four navigation cases, including
unsaved-change confirmation, passed. Cache version updated.
The owner clarified that the separate hold was accidental. Deployed staging
release 4cb907de; the form serves the updated versioned script. Staging is ready
with one web and one worker. Construction remains on and all four feature
switches remain off. Browser click verification was attempted but computer-use
access failed; served-asset checks and the navigation harness passed.
Live was unchanged. Its origin readiness endpoint returned HTTP 500 before and
after this rollout, an existing issue for separate investigation.

## Superuser release controls (28 November 2026)

Release controls now have a dedicated singleton under Admin > Website > Release
controls. Construction, registration, Workshop requests, RR1 claims/updates and
RR2 are independent database booleans. Saves take effect on subsequent checks
without a service restart, including worker checks. Admin history records edits.
Only active superusers can view or change them; add is limited to the first
record and deletion is disabled. Construction never blocks admin or health URLs.

Before the first record is saved, the existing environment values bootstrap the
controls. Once saved, the database is authoritative; changing those environment
values alone no longer changes the switches. Database read failures close public
access. Presentation imports do not include this operational record.

Deployed staging release 55bcc37c with administration migration 0003 after a
verified pre-migration backup. All 47 focused tests passed locally and on OSWALD.
The initialized record preserves construction on and all four feature switches
off. Deployed superuser access, staff denial, CSRF rejection and a rollback-only
same-state save passed. The in-app browser confirms all five checkboxes and their
preserved values. One web and matching worker are ready; seven provider records,
presentation and 5,137 catalogue images are preserved. Shutdown logs verified.
Live remains untouched.

Open `/admin/administration/releaseconfiguration/` to manage the controls.
Changes apply after Save; no service restart is required.

## Admin-first acceptance audit (28 November 2026)

Access controls, all seven offline provider checks, game preparation, matching
worker readiness, unattended backup/retention-preview checks and a fresh
coordinated backup passed on staging 14f7bb46. All 37 focused local checks passed.
Live was neither accessed nor changed.

**Presentation package installed and verified on staging.**
All 8 pages, 9 navigation entries, 4 themes and 8 managed images match the
reviewed package. RR1 pages render; RR2 remains blocked and gallery unpublished.
Public construction, credentials, existing artwork and release switches are
preserved. Five focused presentation/reviewer tests passed again.
**Verification/reset and Twitch/Discord browser acceptance now passed; see the
current remaining gates in the acceptance audit.**
Final public copy, required-mod policy and reviewer ownership still need owner
sign-off before public opening. Live provisioning and authorization remain
separate gates.
See [the audit and remaining checklist](ADMIN_FIRST_ACCEPTANCE_2026-11-28.md).
This supersedes older generic next-step and operational-gap notes below.

## Current launch checkpoint (28 November 2026)

- [x] Artwork launch check complete, explicitly accepted by the owner.
  Staging release 14f7bb46 has 4,810 verified PZWiki images, 326 exact game
  sprites and the approved Custom Occupation image. Existing artwork was
  preserved and 33 focused tests passed.
- Six object images are optional polish, not launch blockers: Hematite,
  HematiteLarge, Malachite, MalachiteLarge, Mov_WhiteHalfCounter and
  Mov_IndustrialDishwasher. Text labels are sufficient for the first release.
- Generic Base.Moveable is a template without a specific image. The 198 hidden
  character overlays do not require inventory icons. Retain accurate source
  explanations in the artwork report; completion does not mean every record
  has an image.
- Next: finish the administration-side acceptance checklist on rebuilt staging:
  verify provider configuration/setup routes, role restrictions, approved
  content/seed state, worker/release controls and a coordinated recovery backup.
  Steam installation, matching decompilation, catalogue approval and artwork
  preparation have already been exercised. Audit current evidence first and
  test only outstanding gaps.
- Public construction remains on, intake stays off, and live is untouched.
  This closes only the artwork gate, not the entire launch. Live deployment
  and public opening remain separate owner-authorized steps.

## Historical checkpoints

- Pending approval feedback and artwork console deployed to staging `208aa1ec`
  on 28 November. Operations migration 0004 applied; 27 Django and two Node
  tests passed on OSWALD. Static collection required a committed UTF-8 correction.
  Console rendering and access permissions verified. Artwork job 1 cancelled
  under explicit owner authorization after the old worker exceeded its
  cooperative-stop timeout and required bounded termination. Logger output
  was sealed and hash-verified. Catalogue review 1 remains Approved.
  Limited HTTP probes identified image-route HTTP 403 with
  `Cf-Mitigated: challenge`; ordinary wiki article returned 200. No full retry
  and no challenge bypass attempted. Artwork access remains unresolved.
  Staging ready with one web/worker; public construction and disabled intake
  preserved, admin login 200. Live remains ready on `6582cc4`, untouched.
  This supersedes the pending-deployment notes below.

- Artwork live output implemented/pushed as `a9b1c54f`, not deployed yet.
  Additive operations migration 0004 stores bounded timestamped output; worker
  streams entry counts, successes, skips and retry errors to the shared admin
  console. Permission-checked polling and terminal failure messages included.
  All 27 catalogue tests passed locally, including in-flight output persistence
  and failed-job polling. At 01:40 GMT artwork job 1 remained Running with zero
  PZWiki assets after nearly ten minutes. Earlier sample returned HTTP 403.
  This is no visible progress, not proof of a stopped worker. Existing worker
  cannot expose retrospective output; backup preflight still blocks deployment.
  Current staging and live unchanged. Approval feedback remains pending too.

- Catalogue approval feedback `c7a4011e`: native POST now displays Applying
  catalogue (or Rejecting review), disables both actions and blocks repeat
  submissions while preserving the chosen endpoint. Back navigation restores
  the controls. Two JavaScript interaction tests and all 17 catalogue review
  tests pass locally. Owner approval of review 1 was confirmed in the browser,
  attributed to Eurymachus at 01:30 on 28 November; the subsequent repeat attempt
  was correctly rejected because the review was already approved.
  Deployment pending: OSWALD passed the same 2 Node and 17 Django tests, but
  backup preflight will not pause the active artwork sync. At 01:37 GMT it had
  run seven minutes with zero PZWiki assets imported, 3,209 candidate keys, and
  a sampled image request returned HTTP 403. Sequential retries make completion
  soon unlikely. Job left running; staging remains 89068cf5, live untouched.

- Catalogue generation live progress implemented in `89068cf5`: timestamped
  category stages and record counts, comparison and terminal summary, bounded
  output, permission-checked polling, elapsed time and follow-output using the
  existing reference-job panel. Ready reviews refresh to show comparison and
  approval controls. Additive operations migration 0003 adds the output field.
  All 26 catalogue tests pass locally, covering progress persistence, failure,
  completion and endpoint access. Older reviews cannot recover prior output.
  Owner confirmed Steam authentication, installation and validated decompilation
  of build 26486631 through staging admin. Deployed to staging 89068cf5;
  26 tests passed on OSWALD, migration applied, panel rendered and endpoint
  permissions verified. Review 1 is ready: 5,342 additions, no changes or
  deactivations; it completed before logging was deployed and remains unapproved.
  Staging ready with one web/worker, construction and disabled intake retained;
  both shutdown logs sealed/hash-verified. Live 6582cc4 untouched.

- Steam Guard code submission fix `b9668a04`: the authentication wait reused
  the previous challenge prompt, immediately returning guard-required after
  sending the code and terminating SteamCMD before its response. Consume the
  old output before waiting for the new result. Regression covers delayed
  success and actual rejection; all 14 focused authentication tests pass locally.
  Deployed to staging on OSWALD; the same 14 tests passed there. Ready with
  one web/worker, public construction retained, admin login HTTP 200, intake
  disabled and both shutdown logs sealed/hash-verified. Live `6582cc4` unchanged.
  Owner must retry through the admin form to confirm real Steam authentication.
  No real Steam login was attempted by the agent and no credentials were logged.

- Public-host admin construction-mode fix deployed to staging `52d5a282`.
  Owner screenshot exposed that the earlier localhost-only acceptance missed
  public `/admin/` being blocked. Middleware now passes admin routes to normal
  Django authentication/permissions/CSRF. Seven tests passed locally and on
  OSWALD. External dev.tgsrr.com verification: `/admin/` redirects to login,
  password form and stylesheet return 200, `/` and `/account/` remain construction
  503. Ready with one web/worker; both shutdown logs sealed/hash-verified.
  Database, credentials and disabled intake flags preserved. Live `6582cc4`
  untouched. Owner can retry admin sign-in using existing credentials.

- Clean staging rebuild completed on OSWALD, 27 November, release `4378ceec`.
  Public host returns construction mode; preserved Eurymachus owner account
  passed local admin access. Registration, Workshop intake, RR1 intake, RR2
  and publishing are off. Ready with one web and one worker process tree.
  New public schema has one owner account and all seven preserved provider
  configurations; RR1/RR2 runs/submissions, RR1 claims, notifications and
  streaming connections are empty. Game reference preparation and RR1 import
  remain pending. Host credentials, keys and Steam session preserved.
  Staging login cannot CREATE DATABASE but owns database/schema: old public
  schema retained as `rr_staging_prebaseline_570ca25`, fresh public created
  within the same staging database at `127.0.0.1:5433/ratrace`. Old generated
  files and protected configuration retained for rollback. Application and
  retention previews use only new public; whole-database backups include both
  schemas. Fresh post-rebuild backup/integrity passed and all seven archived
  provider records decrypted offline. Backup/retention schedules unchanged.
  Live remains ready on `6582cc4`, untouched. Next: owner signs into staging
  admin, reviews preserved providers, then prepares Steam/game reference data.

- Fresh-install baseline implemented on 27 November under explicit owner
  approval to retire pre-launch migration history without a local/staging upgrade
  path. Replaces 174 project migrations with eight schema migrations and one
  final seed migration (226 setup records, no credentials/accounts/run data).
  SQLite fresh/repeat installation passed, all 95 tables match prior empty-install
  columns/constraints, and model drift is zero. Initial 88 regression tests and
  four new baseline tests passed. Full suite: 721 tests, 714 passed, three skipped,
  four failures reproduced with the original migration chain (see baseline doc).
  PostgreSQL 18.4 isolated cluster on OSWALD port 55441 passed fresh/repeat migrate,
  repeated role bootstrap, sequence insertion and zero model drift: 95 tables,
  27 applied migrations including nine project migrations. All 197 focused tests
  passed. Request-client smoke verified public construction HTTP 503 and synthetic
  superuser admin access. All seven archived provider records were recovered
  as ciphertext into the fresh schema and decrypted offline; probes rolled back.
  No provider calls. Isolated cluster stopped, listener and PID file absent.
  Local consistent database backup and environment byte comparison passed.
  OSWALD backup verified 9,595 entries, all seven archived provider records
  decrypt with the archived key, and Steam session copy is hash-verified.
  Candidate committed/pushed as `4378ceec`. Existing local/staging databases
  remain intact; no fresh baseline cutover yet. Live untouched. See
  MIGRATION_BASELINE.md. Next: use this verified baseline for the clean staging
  admin-first rebuild, retaining recovery material and host credentials.

- Browser RR1 acceptance completed: EuryDev claimed Eurymachus, owner approved,
  update declined with visible reason, resubmitted and approved, and public
  leaderboard displayed EuryDev/Columbus and approved stats. Claim decline was
  accepted based on automated evidence, not repeated in browser. Owner chose to
  leave the staging run Active and RR1 intake enabled for further testing;
  the earlier restoration reminder below is superseded.

- Temporary browser acceptance change, 27 November: imported Eurymachus RR1
  run `270` changed from Inactive to Active on staging at the owner's request.
  Only lifecycle changed; original state retained in a protected OSWALD receipt.
  Restore to Inactive after testing. Run is unclaimed and accessible through
  Hall of Fame; no current submission means it does not yet appear on the
  Active leaderboard. Live untouched.

- RR1 claims and update intake enabled on staging on 27 November for the
  owner's EuryDev browser acceptance using an imported active run. Protected
  configuration backed up; staging `570ca253` ready with one web/worker and
  both shutdown logs sealed/hash-verified. RR2 remains off; other flags and
  schedules unchanged. No claims/reviews/submissions made by this operation.
  Live `6582cc4` untouched. Next: user submits claim, tests decline/resubmit and
  approval, then submits an update for review.

- RR1 re-import and automated staging journey passed on OSWALD, 27 November,
  deployed release `570ca253`. Retained October CSV hashes matched; import
  audit `309eea75-fa32-4990-b611-faec1561f9f2` created 211 historical runs
  (14 active, 197 inactive) and 211 approved submissions. Results and both
  ranking orders verified; all 71 other protected tables matched pre-import
  fingerprints. Fresh backup verified all 9,595 entries.
  Synthetic deployed Django request-client checks passed for claim decline
  reason, resubmission, approval and competing-claim rejection; update ownership,
  active-run/VOD requirements, single pending update, decline preserving results,
  and death approval updating current/best results and deceased status.
  An initial fixture transaction rolled back because the harness queried
  notification `participant` instead of `recipient`; correcting the harness
  passed without re-importing or changing application code.
  Retained labelled run 425, claims 7/8 and submissions 429/430/431; final totals
  are 212 runs, 2 claims, 214 submissions. Three synthetic accounts use prefix
  `RR1Rehearsal20261127`; the reviewer was deactivated. No historical identity
  was claimed. In-memory mail and blocked outbound sockets prevented external
  delivery; intake override was test-process-only. Local focused suite passed
  27 tests; OSWALD isolated suite passed 23 tests. Staging ready with one
  web/worker; RR1 intake and RR2 remain off. Live `6582cc4` untouched.
  These are request-client checks, not browser acceptance. Next: interactive
  claim/review/update browser smoke check using the owner's chosen imported
  active run, with staging intake enabled as recorded above.

- Scoped staging RR1 reset completed on OSWALD, 27 November, at the owner's
  request for a fresh import/claim/review/update rehearsal. Deleted 211 runs,
  2 claims and 211 submissions; all three RR1 tables are empty. Deletion
  collector confirmed no cascade outside these tables. Four local reset tests
  passed. Fresh pre-reset backup verified all 9,595 manifest entries; staging
  writers paused for reset and both shutdown log segments sealed/hash-verified.
  Fingerprints matched across all 72 protected tables, including accounts,
  provider credentials, Workshop, RR2, catalogue, import audits and notifications.
  Staging ready on `570ca253` with one web/worker process tree; schedules and
  release flags preserved. RR1 intake remains off; no CSV imported yet.
  Live `6582cc4` untouched. Subsequent import and request-client acceptance are
  recorded above; reset verification alone does not validate user journeys.

- First live deployment phase agreed on 27 November: admin available to
  authorized administrators, public construction page retained, intake and
  publishing disabled. Configure live providers in admin, then connect Steam,
  prepare/decompile the game reference and import/review game data. Public
  opening is a separate step after administration-side acceptance. See
  PRODUCTION_DEPLOYMENT.md and FIRST_RELEASE_READINESS.md. Documentation only;
  no live changes authorized or performed by this update.

- Encrypted provider configuration implemented for Discord, Twitch, YouTube,
  Microsoft Graph email, Turnstile, OpenAI moderation and Steam Web API.
  Active-superuser-only admin, write-only secret replacement, field-name-only
  audit, separate host key ring, origin binding and explicit env/disabled modes.
  Key rotation/import are atomic and audited. See PROVIDER_CONFIGURATION.md.
  Across the focused suites, 98 distinct tests passed. Native admin save clears
  the submitted secret in the browser fixture. Staging deployed as `570ca253`
  on 27 November; 23 security tests passed again on OSWALD. All seven imported
  records decrypt and match prior environment credentials; seven audit entries
  recorded the import. Fresh coordinated backup and integrity check exited 0;
  all 9,595 manifest entries verified. The backed-up key decrypted all seven
  archived records offline. Deployed admin forms hide plaintext/ciphertext and
  deny non-superuser staff. Staging has one web/worker; four new log segments
  sealed and verified. Release flags, backup/retention-preview schedules and
  live `6582cc4` unchanged. Provider-side authentication was not repeated.

- Discord validation and Settings connection errors deployed to staging
  `9b32a36d` on 27 November. Invalid application IDs and unsafe or mismatched
  callbacks are blocked before redirecting; Twitch and Discord connection
  failures return to Settings with escaped, accessible, one-time alerts.
  111 tests passed before deployment; seven isolated regressions passed on
  OSWALD. Deployed Discord configuration validates successfully. EuryDev's
  Twitch and Discord connections were confirmed active before this rollout.
  Staging ready with one web/worker; previous logs sealed on cooperative stop.
  Backup and retention-preview schedules preserved; live `6582cc4` untouched.
  No provider calls or migrations during rollout. Isolated long-error Settings
  rendering passed at 320/390/430px in headless Edge on 27 November: no page
  or alert overflow, themed alert, 44px dashboard button. Real template rendered
  from a mocked Discord failure with an in-memory test database; reload removes
  the alert while notification history remains. Screenshots visually inspected.
  Actual iPhone acceptance remains. Provider-side failures cannot all be
  prevented locally.
  Encrypted superuser-managed provider configuration is the next workstream,
  recorded above.

- Mobile settings header fixed and deployed to staging `a58896da`: separate
  Account settings title and wrapping email, compact avatar/joined row, and
  full-width return button instead of the inherited two-column action grid.
  Two existing settings tests passed. Synthetic long-email Chromium checks
  stayed within bounds at 320/390/700/844/1160px; actual iPhone acceptance remains.
  Staging ready with one web/worker; backup/preview schedules and live unchanged.
  Resume provider-connection acceptance after the mobile visual check.

- Staging retention preview scheduling installed on 27 November from protected
  operations bundle `0b7f84cd`: daily 05:00 UK preview, hourly :45 health check,
  SYSTEM/StartWhenAvailable/IgnoreNew. Both Task Scheduler-triggered runs passed
  with exit 0/event 4200. PostgreSQL previews enforce read-only transactions;
  no apply path. Results: accounts/evidence/artifact candidates zero, evidence
  retained 201, expired runtime buckets 34. No deletion/restart/live changes.
  First clock-triggered execution remains to be confirmed. Monitoring is local,
  with a 30-hour freshness limit; no outbound alerts. See RETENTION.md.

- Disposable retention rehearsal passed on OSWALD, 27 November: 30 PostgreSQL
  tests and 11 artifact tests. Read-only previews, real apply and repeat apply
  verified eligible synthetic cleanup and protected-record preservation.
  Corrupt artifact blocked deletion; held/fresh/unmarked fixtures survived.
  Cluster 55440 stopped, test databases retained, staging/live unchanged.
  No hosted retention or existing-artifact deletion. Next: agree staging
  retention scheduling and failure monitoring; no automatic apply authorized.
  See RETENTION.md for detailed evidence and remaining operational acceptance.

- Isolated worker recovery passed on 27 November using `39a358b9`: readiness
  returned 503 before startup, 200 with two real matching-release heartbeats
  15 seconds apart, then 503 after cooperative stop cleared the heartbeat.
  Other readiness checks passed; four job-queue status counts unchanged.
  Publishing disabled and rehearsal network/tool guards installed. Logger
  exited 0 with hash-valid sealed streams. Cluster 55439 and rehearsal processes
  stopped; staging/live unchanged. Stale/wrong-release heartbeat cases and
  external job execution were not exercised. Next: disposable retention rehearsal.

- Isolated application-login recovery passed on 27 November with matching
  `39a358b9` code: fresh SCRAM login rejected an incorrect password and allowed
  Django access without superuser privileges. All 190 migration records were
  consistent, none pending; home, Workshop and liveness returned HTTP 200.
  Restored 9,572 media files; sequence-backed test insert rolled back and absent.
  Cluster 55438 stopped; staging/live unchanged. Worker-dependent readiness was
  not exercised. See BACKUP_RESTORE_REHEARSAL.md for the role-provisioning limit.

- Isolated staging recovery checks passed on 27 November: restored archive
  ownership/privileges matched current staging across 520 public objects and
  the public schema. Reconstructed application role had CRUD on 94 tables and
  access to 81 sequences; representative writes rolled back. All three access
  and three refresh tokens decrypted offline with the backed-up key.
  Cluster on loopback 55437 stopped; staging/live unchanged. Cluster roles,
  passwords and memberships are not in the archive; subsequent login-role
  reconstruction and application smoke verification are recorded above.

- Cooperative staging application shutdown verified on 27 November, release
  and backup-operations bundle `39a358b9`. Web and worker loggers sealed with
  valid hashes and exit-0 receipts before replacements started. Scheduled
  capture/check passed; all 9,595 backup entries matched. Historical logs
  unchanged, staging ready with one web/worker, live `6582cc4` untouched.
  No Windows shutdown or retention deletion. See HOST_MAINTENANCE.md.
  Backup-operations bundle `a1b28bc9` subsequently installed the next-slot fix:
  seven boundary cases passed, and OSWALD selected 18:15 GMT on 27 November
  without manual adjustment. On-demand integrity check exited 0 at 17:15:56.
  Daily backup remains 04:00 UK time; no application restart or capture needed.

- Staging log classification completed read-only on 27 November: 71 routine
  segments, comprising two active, 65 historical unsealed (34 web/31 worker,
  121,067 bytes) and four sealed. Active status supported by process timing and
  sharing violations; historical streams permitted exclusive reads. Four sealed
  manifests verified; zero expiry candidates or segment ACL anomalies/holds.
  Five fixed-name logs remain outside expiry. No logs changed or services
  restarted during classification; live untouched. Subsequent graceful shutdown
  verification is recorded above. Historical segments remain unchanged.

- Evidence-preview blocker fixed and deployed to staging `8a3eb705` on
  27 November. Preview avoids row locks; apply retains transaction/lock order
  and eligibility rechecks. All 10 focused tests passed on isolated PostgreSQL,
  including an enforced read-only transaction. Hosted read-only preview passed:
  retained=201; eligible/held/changed/blocked/empty=0. No retention applied.
  Staging has one web/worker tree; live `6582cc4` unchanged. Backup operations
  bundle remains `5a3b13a6`. Next: classify unsealed logs before proposing expiry
  scheduling; no automatic retention deletion is enabled.

- 27 November staging retention previews: account, backup and routine-log
  expiry returned zero eligible items; runtime preview found 34 expired buckets.
  Evidence preview failed because SELECT FOR UPDATE is forbidden by the enforced
  read-only PostgreSQL session. Next: remove locking from preview only, retain
  apply-mode locks, test and rerun the hosted read-only preview. No deletion,
  retention scheduling, restart or live change was performed.
- First unattended backup confirmed: 27 November 04:00:01 GMT trigger,
  package completed 04:01:06, staging ready 04:01:13; exit 0/event 4100.
  Six hourly checks through 09:15 passed; all 9,595 manifest entries verified.
  Package: backup-20261127T040009Z-08d0afea. Staging/live releases unchanged.

- Automatic staging backups/checks installed on OSWALD from operations bundle
  `5a3b13a6`: daily 04:00 and hourly :15 UK time, SYSTEM, no retention apply.
  Task Scheduler capture and check both passed, with event 4100 and a fresh
  package `backup-20261126T235530Z-44f4e1c4`; all 9,595 manifest entries verified.
  Capture/recovery took about 70 seconds. Earlier failed capture correctly
  produced failure status/event 4101; its cause is unverified, safe stage/line
  diagnostics now installed. Staging `80b4309` recovered with one web/worker;
  live `6582cc4` unchanged. Next: inspect the first unattended 04:00 run.
  See HOST_MAINTENANCE.md for evidence and local monitoring limitations.

- Owner accepted local-only host/storage-loss risk on 26 November. Off-host
  backups are a future improvement, not a launch blocker. Automatic local
  backups and failure/staleness checks are authorized on staging only; live
  and retention deletion remain outside scope. See DECISIONS.md.

- Authorized isolated staging restore passed on OSWALD at 23:35 GMT on
  26 November, in 71 seconds. Existing 25 November package restored into a new
  protected directory and PostgreSQL cluster on loopback 55434. All 9,595
  manifest entries, 806 archive entries, 171 migrations and audited baseline
  counts matched. Rehearsal cluster stopped; artifacts retained; staging/live
  unchanged. See BACKUP_RESTORE_REHEARSAL.md. Off-host recovery is now deferred under the owner's accepted risk.
  Credential decryption, grants, scheduling/monitoring and retention remain open.

- Read-only OSWALD backup/retention audit completed on 26 November. No verified
  recurring backup/retention task; latest complete staging package about 28 hours
  old, with no isolated restore receipt; off-host recovery unverified. Only 2/63
  staging routine-log segments sealed. See HOST_RECOVERY_AUDIT_2026-11-26.md for
  evidence and remaining gates. Next recommended action is a separately scoped
  isolated restore of the staging package. No previews, restores, deletions,
  deployments, restarts or task changes were performed in this audit.

- Owner completed reviewer acceptance on staging: changing EuryDev's Discuss
  vote to Allow replaced the vote (Allow 1, Discuss 0), retaining Pending Review.
  Removing Workshop Mod Approver and retaining Participant turned staff status
  off; refreshing the existing admin session blocked access while normal account
  access remained functional. Voting-control styling was accepted. Temporary
  reviewer access is removed. Next gate: hosted backup/recovery and retention
  scheduling evidence, starting with read-only inventory and previews.

- Owner confirmed EuryDev's reviewer vote on Better Crafting: empty Discuss
  reason rejected, reasoned vote persisted after reload as Discuss 1 attributed
  to EuryDev, and final ruling stayed Pending Review. Review controls now use
  padded theme-aware buttons, selectable radio tiles and a readable reason box.
  Next acceptance: change the existing vote without duplication, then remove
  the temporary reviewer role and verify access revocation.

- Permission-page presentation now reuses dashboard card styling, theme colours,
  spacing and typography, with a lock icon and an outlined dashboard action.
  This replaces the bare Django module/button presentation rejected by the owner.
  Both permission-page tests still pass; staging visual acceptance is pending.

- Reviewer acceptance confirmed participant administration is blocked by HTTP
  403. Denied admin pages now retain the admin shell and permitted navigation
  for active staff, with a contextual message and Return to dashboard link.
  The response remains 403 and is not cached. Nonstaff/anonymous admin login
  requirements remain unchanged. Both focused permission-page tests pass.

- Workshop dashboard Open queue now explicitly selects Pending Review and
  clears its remembered overrides, instead of saving a Pending filter onto All.
  Explicit links reveal their destination tab if previously hidden. Regression
  coverage checks queue selection, hidden-tab handling and unchanged All filters.

- Reviewer acceptance exposed chosen groups disappearing after asynchronous
  admin Save. Explicitly prepare Django's chosen-select cache before FormData,
  including filtered-out choices. This avoids depending on submit-listener
  ordering. JavaScript checks cover chosen/hidden groups, removal and empty
  selections using Django's actual SelectBox implementation. Staff access is
  already synchronized from role membership; do not manually grant superuser.

- Bulk Allow/Disallow now requires a confirmation form with a nonblank public
  reason. Changed rulings save that reason and include it in notifications;
  required mods and already-matching rulings remain unchanged. Superuser-only
  enforcement, row locks and transactional notifications are retained, with
  admin change logging added. All 20 Workshop tests pass, including both bulk
  actions, missing/whitespace reasons, saved reasons and notification contents.
  The owner identified the earlier empty rationale as a bulk-action outcome.

- Owner supplied the real EuryDev JSON download (format 2, 26 November 22:03 UTC).
  It contains the verified participant profile, acknowledgement timestamps,
  four notifications and both Workshop requests with their final rulings.
  No other participant's private data, credentials or internal reviewer notes
  were present in this sample. Empty run/provider/vote collections match this
  participant's tested scope. Better Item Info has an empty public rationale;
  check the final-ruling validation path separately, rather than treating this
  as proof that the export omitted a stored reason. Reviewer-role acceptance
  remains the next check.

- Owner accepted the catalogue layout on iPhone after the landscape thumbnail
  follow-up (3bb5f355): compact rows, square images and rotation spacing now
  look correct. Continue first-release acceptance with a real participant data
  download containing the completed Workshop submission/ruling journeys.

- Owner confirmed rotation spacing is fixed. Landscape illustrated rows still
  exposed a gap below their fixed eight-rem thumbnails when copy grew taller.
  Extend square row-height thumbnail fitting to illustrated rows at wider
  widths, preserving compact portrait styling and the outer normal-flow layout.
  Desktop compact-list sizing remains unchanged.

- Catalogue outer-layout follow-up: owner screenshots show the recommended
  section overlapping the required card after returning to portrait. Replace
  the outer grid with normal block flow and explicit one-rem sibling spacing;
  exclude dialogs so their positioning remains independent. Compact rows and
  square-thumbnail sizing are unchanged. Physical iPhone acceptance is pending.

- Owner accepted compact mobile rows but reported required-card clipping after
  iPhone rotation. Give that standalone card a content-sized flex layout instead
  of a clipped grid, and render its Workshop ID as a block contributing to height.
  Recommended/ruling rows retain their accepted square-thumbnail layout.
  Physical iPhone rotation acceptance remains required.

- Mobile row refinement: reduce copy padding and vertical gaps, and size square
  thumbnails to the measured row height after font loading and viewport changes.
  Reset measurements on resize so rows shrink again after rotation. Thumbnail
  width is bounded to half the row to preserve text space for exceptional titles.
  Local browser checks at 320px and 390px confirmed square full-height thumbnails
  for current catalogue titles, including portrait/landscape/portrait reflow.

- Mobile catalogue follow-up: place ruling badges below titles/Workshop IDs,
  allow section counts to wrap as a unit, and remove fixed card heights so text
  cannot be clipped after reflow. Scope consistent mobile text sizing to the
  catalogue for orientation changes. In-app portrait inspection reproduced
  cramped recommended titles; iPhone rotation clipping needs owner acceptance.

- Owner confirmed both Workshop decision journeys on staging: notification
  receipt, removal from awaiting review and correct catalogue ruling/reason.
  The disallowed journey generated its notification automatically.
- Password reset now handles staging allowlist rejection and transport failures
  with the generic confirmation, without exposing account existence or a debug
  reset link. Logs contain only the exception type. HTTP 429 responses show the
  later active email/IP cooldown expiry (UTC, rounded up to a minute) and include
  Retry-After seconds. Limits remain enabled; no production data is reset.

- Better Containers approval exposed a missing notification integration: both
  individual and bulk Workshop rulings saved decisions without notifying the
  submitter. These paths now create in-app submission notifications on changed
  Allowed/Disallowed rulings only, with the public reason and catalogue link.
  Long reasons are excerpted to the notification limit; full text remains in the
  catalogue. Re-saving the same ruling does not duplicate the notification.
  Owner approved restoring the missing Better Containers notification on staging.
  Exactly one unread notification was created for EuryDev using the saved public
  reason and catalogue destination. Ruling/review details and live were unchanged;
  no email was sent. Participant visual acceptance is next.

- 26 November password-reset follow-up: staging rejected a recipient outside
  its email allowlist, raising an unhandled ValueError and returning HTTP 500
  before reaching Microsoft Graph. Owner approved adding eury@machus.co.uk
  alongside dev@sentineltech.co.uk, keeping allow-all disabled. Staging restarted
  healthy on e862c7f with one web and worker tree each; owner will retry delivery.
  No email was sent during the change and live was untouched.
  The password-reset handling fix above supersedes the remaining HTTP 500 issue.

- Agreed next dashboard change (26 November): add "Your mods awaiting review"
  for the signed-in participant's pending submissions only; hide when empty and
  remove decided items. Results and public reasons belong in notifications and
  current rulings in the catalogue. The full review queue remains private.
  Implemented in the shared dashboard fragment, with responsive title/date rows.
  Regression coverage checks participant isolation, removal after either final
  ruling and hiding the empty section with RR 2 disabled. Hosted ownership checks
  passed. Styling follow-up aligns panel spacing with the Workshop action card,
  using bordered rows, stacked submission dates and awaiting-review badges.
  Visual acceptance remains pending because local browser control is blocked.

- Workshop final-ruling feedback: rename the form label to "Public reason for
  this ruling" and explain that it appears in the public catalogue, not private
  reviewer notes. Workshop admin validation now uses persistent, dismissible
  admin error toasts while retaining field highlighting, accessible error
  descriptions and save-state detection. Server validation remains authoritative.
  JavaScript syntax check and all 19 Workshop tests pass. No ruling was changed.

- 26 November hosted submission acceptance: Better Containers (3586216562)
  exists exactly once, submitted by EuryDev at 09:43:40 GMT, pending with no
  reviewer, review timestamp, votes or final ruling. The owner confirmed the
  differing reason was their own wording, not a submission defect.
  EuryDev has no Workshop admin/vote permissions. One active Workshop Mod Approver
  can view/vote; the staging superuser can finalize. Existing-item checks and the
  unique Workshop ID constraint prevent duplicates. Next: reviewer vote and final
  ruling journey. These checks were read-only; live was untouched.

- Workshop modal now intercepts empty or whitespace-only reasons before POST,
  keeps the dialog open and focuses the reason with the shared feedback toast.
  Typing a nonblank reason clears the client error. Server validation remains
  authoritative; all 19 Workshop tests pass. The mobile follow-up removes the
  forced-height grid and gives the modal body its own scroll area, bounded by
  the visual viewport so keyboard resizing cannot overlap form controls.

- Steam name search now passes on staging. The owner replaced the provisioner's
  placeholder directly in protected configuration. After the authorized staging
  web/worker restart, `world item remo` returned eight results, led by World Item
  Removal List [SP] (3764947570). Staging remains `55ec1e7`, ready with one logical
  web and worker tree each. Live remains `6582cc4` behind construction (503).
  No key was exposed or committed. Real submission/review acceptance continues.
- Owner confirmed password-reset acceptance: old password rejected, new password
  accepted and used reset link invalid. This supersedes the earlier pending note.

- Password reset rehearsal: owner received the reset message, reset in another
  browser and signed in. They reused the same password, so old-password rejection
  is not yet proven manually. Signed-in reset request/completion pages now
  redirect to the dashboard with no-store caching; token validation remains
  unchanged. Continue with a different test password and used-link rejection.

- Dashboard presentation follow-up: while RR 2 is off, show a small
  "Rat Race 2.0 Â· Finalising" notice beneath the welcome copy. When Workshop
  requests are open, make mod submission the main action, linking directly to
  the submission dialog with a secondary catalogue link. Preserve RR 1 history
  and the enabled RR 2 dashboard. No release switches or data change.

## Staging rehearsal authorized and deployed (25 November 2026)

- Staging initially ran `f88086ed`, application-identical to accepted `c9b7fead`,
  then received the modal fix through `98aa0de4`. OSWALD's dev checkout was
  fast-forwarded too. Desktop and narrow phone browser checks pass; 21 focused
  installation/Workshop tests passed for the UI and seed navigation changes.
  Protected paused-writer capture preceded migration; audited populated data
  counts were preserved. Live remains `6582cc4` behind its construction page.
- Registration and Workshop requests are on for testing. RR 1 intake, RR 2
  and leaderboard publishing are off. Staging mail is restricted to the owner's
  single approved recipient for signup/reset acceptance. Real verification mail,
  link activation and EuryDev sign-in succeeded; host status is verified/active.
  The stale pending message on `/thanks/` is fixed on staging `d01eadb2`.
  All 102 registration tests pass; host checks of both current and legacy
  signup sessions show verified status with no-store caching. Live is unchanged.
- Health, matching worker, unique process trees, static asset, retention preview
  and anonymous in-app browser checks pass. Synthetic signed-in Workshop/data
  download/permission checks and a staging web/worker restart also pass. Real
  mail delivery checks are proceeding with the owner's approved test recipient.
- [STAGING_REHEARSAL_2026-11-25.md](STAGING_REHEARSAL_2026-11-25.md) records
  the rollback package, actual evidence and remaining gates. The earlier
  no-deployment statements below describe history before this authorization.

## Operational cleanup candidate (25 November 2026)

- Candidate `c9b7fead` now passes all **442 PostgreSQL tests, zero skips**, plus
  **14 operational tests** on OSWALD. Both concurrency checks ran. A separate
  construction-site DB clone preserved 129 migration entries and the seeded mod,
  applying 61 newer migrations. Temporary cluster stopped; live/staging untouched.
  See [POSTGRES_ACCEPTANCE_2026-11-25.md](POSTGRES_ACCEPTANCE_2026-11-25.md).

- Added repeatable protected backup capture, preview-first manifest-scoped
  30-day backup/90-day closed-log expiry, and daily/size-based web/worker log
  segmentation. The maintenance runner requires capture success before apply.
  Nothing is deployed/scheduled and existing logs/artifacts are not adopted.
- [HOST_MAINTENANCE.md](HOST_MAINTENANCE.md) records usage and limitations.
  Fourteen artifact/logging tests and a real disposable Windows ACL/log check
  pass. Scoped SQLite regression: 442 tests, 440 passes and two PostgreSQL skips.
- Isolated PostgreSQL settings reject production/staging ports. Git on
  `codex/rat-race-dev` was used for candidate transfer into a separate host test
  checkout, not source payloads in chat. Unrelated `docs/IDEAS.md` edits remain
  uncommitted. Next gate is an explicitly authorized candidate staging rehearsal
  and the remaining hosted/provider/operational checks, not more schema cleanup.

## OSWALD inventory received (25 November 2026)

- Read-only host audit reports staging `f079ead` and live `6582cc4`, both healthy.
  Live remains behind its construction page. Its sole Workshop catalogue row is
  the challenge mod seeded by migration `0024`, not a participant submission.
  Live has zero accounts, Workshop submissions or votes. Staging contains
  populated account/run data.
- Independent launch switches are not in either deployed release. Database-only
  backup/restore now passes in a separate temporary cluster: 129 migration rows,
  audited counts and seeded mod fingerprint match. The cluster was stopped and
  restricted artifacts retained. Separate file recovery also passes: 43 media
  hashes, empty private/reference structures, protected configuration and ACLs
  match. No real streaming credentials exist to exercise decryption. Coordinated
  cross-store recovery and candidate upgrade preservation remain untested.
  Maintenance scheduling remains unverified; installed startup
  supervision is now inspected, but actual reboot recovery is untested.
- [HOST_INVENTORY_2026-11-25.md](HOST_INVENTORY_2026-11-25.md) records database
  identities, migration baselines, aggregate counts and evidence limits.
  [BACKUP_RESTORE_REHEARSAL.md](BACKUP_RESTORE_REHEARSAL.md) now records the
  proposed separate cluster, capture/restore sequence and acceptance criteria.
  Task visibility is now verified after the owner relaunched the actual app
  elevated with `--do-not-de-elevate`. All four tasks run as SYSTEM and target
  the observed releases, with startup and retry policies configured. Sandboxed
  commands remain restricted. Actual reboot recovery is still untested.
  Backup-root ACLs need restriction before any capture.
  Elevated inventory found no Rat Race backup/expiry job. Live tasks also repeat
  every minute with `IgnoreNew`, so future write-pause plans must account for
  automatic relaunch. Capture requires an agreed quiet window for local writes;
  worker heartbeats can continue, but file-changing jobs must remain absent.
  No wipes, deployments, migrations or existing service changes were performed.
  New isolated backup/restore artifacts are recorded in the rehearsal document.

## Data download, reviewer roles and launch checks (25 November 2026)

- Self-service download format 2 includes own Workshop requests/votes, RR 1.0
  claims, submissions and linked numeric results, even when intake is closed.
  Decline reasons are included; private staff notes, other people's evidence,
  source CSV files and credentials are excluded. Responses are not cacheable.
- Standard Run Submission Approver and Challenge Administrator roles can review
  RR 1.0 claims/updates. They cannot directly edit ownership or apply imports.
  Import confirmation now checks its own permission, not just staff membership.
- Fixed production startup's early static-manifest lookup and the managed
  `media/.../` page collision. Old sidebar/Workshop menu assertions now check
  the current UI. RR 2 public-statistics expectations remain deferred.
- Added Workshop POST limits before provider calls, safe expired-bucket pruning,
  and preview-first two-year RR 1.0/Workshop evidence expiry using the owner's
  clarified active-run rule. Scores, decisions and public policy survive.
- RR 1.0 request/review locks use account, run, then evidence order without
  nullable joined locks. A PostgreSQL-only claim concurrency test is prepared;
  PostgreSQL tools were not found on PATH, so that proof remains pending.
- Fresh disposable database tests successfully repeat the packaged presentation
  import and role bootstrap, retain empty participant/run datasets, and collect
  a new hashed static manifest. This does not approve package copy for launch.
- Added explicit managed-page release classification and gated the packaged RR 2
  rules/rankings/exploits, including direct access, staff access and homepage cards.
  Updated only release metadata/manifest in the eight-page/eight-image seed package.
  `pages.0044` classifies existing known RR 2 pages; older imports retain safe defaults.
- Staging preparation now refuses active deployment processes before migrations
  and checks the release is inside its installation root. Process-helper fixtures
  pass; no real processes were stopped and no host script was executed.
- Final reproducible scoped regression: 439 tests in 118.210 seconds, 437 passed
  and two PostgreSQL-only skips, including the final editorial release gates.
  A further 98 targeted editorial/install/migration checks pass (overlapping runs).
  [LOCAL_LAUNCH_CHECKS_2026-11-25.md](LOCAL_LAUNCH_CHECKS_2026-11-25.md) records
  the reproducible command, tested candidate scope and remaining host acceptance.
  Existing local data and protected environments remain unchanged. No wipe,
  deployment or scheduler installation has taken place.

## First-release history redaction implemented locally (25 November 2026)

- Account closure now supports reviewed RR 1.0 and Workshop history rather than
  blocking all such accounts. Admin preview shows the concrete affected records;
  confirmation requires acknowledgement and a signed, one-hour review token.
  Changed records invalidate the review. Holds and unsupported relations still block.
- RR 1.0 scores, result pointers and lifecycle survive. Names, character/evidence
  text and source-name hashes are removed. Independent random keys replace identity
  keys. `identity_removed` prevents new claims, owner reassignment, ordinary admin
  editing and replacement imports. Pending updates/competing claims are declined.
- Matching source rows are removed from every stored CSV snapshot and preview,
  including ignored provider columns. Other source rows remain. Changed snapshots
  have new checksums and an explicit redaction marker and cannot be reapplied.
- Workshop metadata, rulings and vote decisions survive with the specified personal
  text removed. Reviewer-only relationships preserve the other submitter's evidence.
  Affected admin logs retain event metadata with identifying text replaced.
- Added migration `0084_legacy_identity_removal`; only disposable databases were
  migrated. Focused tests: 37 pass. Wider run: 203/205 pass with the same two known
  managed-page/Workshop-menu failures. Offline migration metadata has no drift.
- Remaining acceptance: PostgreSQL concurrency, host scheduling/recovery, external
  source copies and retention holds. RR 2 redaction remains contract-dependent.
  Other first-release findings (data-download coverage, reviewer roles and broader
  retention) remain tracked in FIRST_RELEASE_READINESS.md. Nothing deployed or wiped.

## Account retention safeguards implemented locally (25 November 2026)

- Added preview-first `apply_account_retention`; `--apply` removes unverified
  pending/expired registrations at 30 days from registration, independently of
  verification-email resends. Verified, disabled and staff accounts are excluded.
- Closure and bulk deletion stop on retention holds or related evidence/history
  needing review. RR 1.0 ownership stays intact when blocked. This is a safeguard,
  not completed historical-data anonymisation.
- Clean closure removes provider credentials, notifications and private saved
  views. Avatar/quarantine deletion is queued transactionally and retried after
  commit; rollback preserves files. Failed jobs remain available for retry.
- Added migration `0083_account_retention`, hold control, corrected closure text
  and a Windows retention runner. No existing database was migrated, no retention
  task installed, and no host changed.
- Validation: 19 focused tests pass, including a populated migration test.
  Wider account/Workshop/release run: 171 of 173 pass; the two failures are the
  recorded managed-page and Workshop-admin heading expectations. Offline
  migration metadata has no conflicts or drift.
- The subsequent reviewed redaction path is recorded above. Scheduled retention
  and recovery acceptance still require disposable rehearsal. RR 2 restructuring
  remains deferred. See [RETENTION.md](RETENTION.md).

## Database-readiness review recorded (25 November 2026)

- Next checkpoint after release-switch work: review unused/duplicate tables and
  fields, relationships/deletion behaviour, fresh-install migrations,
  populated-upgrade preservation and retention.
- Record evidenced findings in FIRST_RELEASE_READINESS.md before proposing
  changes. Distinguish first-release blockers from optional cleanup and deferred
  RR 2 restructuring. Fewer tables is not a launch requirement; deeper RR 2
  restructuring waits for the final contract.
- Source review is complete: [findings](DATABASE_READINESS_REVIEW.md). No migration
  conflicts or model drift found. No table is classified as safe to drop.
- Launch findings cover closure/anonymisation, retention, personal-data download
  coverage, RR 1.0 reviewer permissions and ownership, and import/upgrade safety.
  Runtime acceptance and host state remain unverified.
- The owner authorized account-closure and retention follow-up, recorded above.
  Deeper RR 2 restructuring
  remains deferred. No schema/data change, reset, migration or deployment occurred.

## First-release controls implemented locally (25 November 2026)

- Added environment-owned `REGISTRATION_ENABLED`, `WORKSHOP_SUBMISSIONS_ENABLED`,
  `RR1_SUBMISSIONS_ENABLED` and `RR2_ENABLED`. All default closed; invalid values
  fail startup. No local `.env` or host configuration was changed.
- Server-side gates cover direct routes and RR 2 admin access without a staff
  bypass. Shared dashboards/profiles hide RR 2 while retaining RR 1.0; managed
  rankings/statistics, navigation and intake controls follow the same policy.
  RR 2 approval routing and leaderboard publication stop while disabled.
- Existing account access/verification/recovery and published Workshop/RR 1.0
  results remain available when their new intake closes. Effective non-secret
  feature states appear in health responses and deployment-check output.
- Fifteen boundary tests pass using disposable Django test databases. Full-feature
  regressions can use `--settings=config.settings_test`; release-boundary tests
  explicitly override switches. No existing database was reset or migrated.
- Relevant regression run: 388 of 394 passed. All six failures reproduce on
  unchanged `fe855cad` in an isolated archive. FIRST_RELEASE_READINESS.md records
  them, including the shared production-startup/static-manifest blocker. Async
  tests passed with internal loopback sockets permitted; no live server was started.
- Configuration, limits and remaining release gates are recorded in
  [FIRST_RELEASE_READINESS.md](FIRST_RELEASE_READINESS.md). This does not complete
  hosted acceptance or make the site ready for release. The database review is
  now recorded above; a separate disposable local acceptance environment and
  approved-seed installation rehearsal must be informed by its findings.

## Agreed staged rollout and first-release audit (25 November 2026)

- Ship one application with RR 2 included but disabled through server-enforced
  release controls. Open accounts and Workshop requests first; open RR 1.0
  claims/updates after its accepted rehearsal and verified spreadsheet handover.
- Repeat clean-install rehearsals on isolated hosted staging, preserving its
  infrastructure and protected configuration. Initial production starts clean;
  all real records then survive subsequent releases. Later RR 2 activation
  requires a populated-upgrade rehearsal and never replaces the live database.
- [FIRST_RELEASE_READINESS.md](FIRST_RELEASE_READINESS.md) records the agreed
  sequence, current source evidence, blockers and acceptance criteria. No wipe,
  migration, configuration change or deployment was performed or authorized.
- The earlier cleanup remains required in two stages: first-release installation,
  migration, seed/presentation and operational cleanup now; final contract,
  compatibility and RR 2 statistics/review work before RR 2 activation, once
  the contract and relevant decisions settle. Do not force unresolved RR 2
  decisions merely to open the community features.
- Original audit gaps: independent feature gates, retention deletion (expiry only
  changes status), Workshop submission POST rate limits and a scoped full-site
  staging rehearsal procedure. Enabled journeys and host recovery need fresh
  candidate-specific acceptance. Release controls are now implemented locally
  as recorded above; the other gates remain outstanding.

## Build 42.22.2 decompilation (10 November 2026)

- Local Vineflower job 17 completed for installed Steam build `26486631`.
  Output: `tgsrr_decompiled/build-26486631-job-17`; verified the build marker,
  `PerkFactory.java` and `LuaManager.java`. The reference-source record was
  refreshed by the existing decompilation workflow. Older outputs remain.
- Three method-writing warnings affect bundled Kotlin/Okio code; see
  `docs/MOD_NOW.md`. No catalogue review, promotion or deployment was performed.

## Build 42.22.1 decompilation (4 November 2026)

- Local decompile job 16 completed and validated installed pre-release build
  `26409601` using the existing Vineflower workflow. Output:
  `tgsrr_decompiled/build-26409601-job-16`.
- Verified the build marker and `PerkFactory.java`; the local reference-source
  record now identifies `26409601` as installed and decompiled. Older reference
  directories remain intact. No catalogue review or promotion was performed.

## Pre-release reference branch (27 October 2026)

- Reference update forms and the enqueue command accept `pre-release`, alongside
  `public` and `unstable`. Migration 0014 records the additional branch choice.
- Local `STEAMCMD_BRANCH` is now `pre-release`. Other deployments retain their
  configured defaults until explicitly updated and restarted.
- A successful decompile also refreshes the installed build ID, supporting
  installations updated directly through Steam desktop.
- Build detection uses the newest valid manifest when Steam desktop and SteamCMD
  have separate manifests for the same installation. Regression coverage tests
  both update directions.
- All 40 focused reference, live-job, authentication and catalogue review tests
  pass. The local migration is applied. No staging or production deployment.
- Follow [the release checklist](STEAM_REFERENCE_SOURCE.md#new-game-release-checklist)
  to generate and inspect a versioned review before approving catalogue changes.
- Local decompile job 15 validated build `26221929` in
  `build-26221929-job-15`. Catalogue review 10 for `42.22` was approved on
  27 October: 5,342 additions, zero changes and zero deactivations.
- Artwork job 8 completed: 4,810 PZwiki images imported; 532 unavailable
  (327 placeholder icons requiring world artwork, 205 without a supported icon
  key). No download failures were reported.
- Job 14 was marked failed after detecting stale-manifest provenance; its output
  is retained as `invalid-manifest-job-14`, outside selectable build directories.
  The previous valid 42.21 reference remains `build-25485521-job-13`.
- Final local health check: HTTP 200 and one logical reference-worker process tree.

## Repeatable Rat Race 1.0 staging rehearsals (18 October 2026)

- `reset_legacy_rehearsal` previews by default; `--confirm` transactionally deletes
  1.0 runs, claims and submissions. It refuses non-staging settings.
- Accounts, platform connections and credentials, primary-channel selections,
  2.0 records, import audit history and notifications remain intact.
- Re-upload both CSVs after reset to repeat the import, claim and update journey.
  Pause staging writes during reset. See [ADMINISTRATION.md](ADMINISTRATION.md#repeatable-rat-race-10-staging-rehearsals).
- Local regression tests cover preview, environment refusal, preservation,
  repeat import and rollback. Deployed and rehearsed on staging on 24 October:
  the dataset was already empty, so no reset was performed. Imported 211 real
  spreadsheet identities (14 Active, 197 Inactive). Twitch and YouTube are now
  configured; YouTube channel/media access was verified. See
  [the staging rehearsal record](STAGING_REHEARSAL_2026-10-24.md).

## Claim review workspace (24 October 2026)

- Declined claims are claimable again by the same participant (27 October).
  Resubmission reuses the existing claim, resets its decision fields and updates
  the submission timestamp. Existing ownership and other-open-claim checks still
  apply. Prior decline notifications remain; the claim holds the latest review
  state. All 23 legacy import/claim tests pass. Not deployed.

- Claim modal now has adjacent Approve and Decline buttons. Decline sends the
  existing review note as its reason, or opens a required-reason dialog when
  the note is blank. Browser checked opening, required validation, cancellation
  and focus return without deciding the local claim. 22 claim/import tests pass.

- Direct legacy list URLs now retain saved-view defaults instead of clearing
  and remembering all filters. Claim review defaults to Pending review;
  Approved and All remain available through filters. Local personal view reset
  and browser-verified on 25 October. All 29 saved-view and import/claim tests
  pass. Not deployed.

- Local modal styling follow-up (25 October): shared-style section bar and close
  icon, compact metadata, bordered result panels, scrolling evidence and separate
  action footer. All 22 legacy import/claim tests pass. Local browser check confirms the
  approved-claim layout, body scrolling, fixed header, close icon, Escape and
  focus return. Pending-action footer and mobile checks remain outstanding.
  Local website returns HTTP 200 with one logical reference-worker tree; not deployed.

- The 1.0 claims list now includes claimant/channel summaries, evidence excerpts,
  historical bests and inline approval. Full details opens a modal containing
  both historical results, channels, full evidence and decision history.
- Old individual claim URLs redirect to the list and open the requested modal,
  even outside the current filters/page. Generic claim editing is refused.
- Approval/decline still use the existing locked, permission-checked actions;
  decline requires a reason and completed reviews cannot notify twice.
- All 21 legacy import/claim tests pass, including filtered modal links,
  view-only access, escaped evidence, decline and repeated approval.
- Deployed to staging as `049f40f` on 24 October. Health, protected data and
  matching worker checks pass. Authenticated browser acceptance awaits sign-in.

## RR Admin Dashboard (24 October 2026)

- The full-width header contains navigation, breadcrumbs and account controls
  in three coloured sections. Breadcrumbs replace the separate Back bar and
  retain list filters and return-to-run destinations. Only the content inset
  reserves unused scrollbar space.
- The notification bell shows the latest ten personal notifications in admin;
  mark-all-read returns to the same admin page. Opening it does not mark read.
- Hover menus share one close timer and the active dropdown stacks above its
  neighbours, without overlapping invisible hover bridges.


- The top-right controls use View site and Notifications icons plus an approved
  avatar (or initial) and nickname. Your settings opens a dropdown containing
  identity, Automatic/Light/Dark theme choices, account settings, password change and
  CSRF-protected POST logout. The Rat app icon is non-interactive branding;
  the hamburger opens the Rat Race Admin drawer.

- VELMA-inspired Top Bar navigation now opens the existing menu in an overlay
  drawer, leaving page content full width. A persistent header hamburger is
  available at every width; above 1300px, named icon shortcuts open section
  dropdowns without opening the drawer. Dropdowns support arrow keys, Escape,
  outside-click dismissal and one open section at a time. Dashboard links directly
  to the Dashboard. Escape, the close button
  and backdrop dismiss the drawer, with keyboard focus returned to its trigger.
  Menu grouping, permissions, ordering and per-account section preferences remain.
  VELMA was read only as a reference; local changes are not yet deployed.

- Menu section expansion is remembered per account in this browser. Saved open
  and closed choices take priority over automatic current-section expansion;
  without a saved choice or available storage, the server defaults apply.

- Local navigation redesign replaces the filterable model tables with an icon
  menu: Dashboard, Rat Race 2.0, Rat Race 1.0, Community, Rules and mods, Website,
  Game catalogue and System. Links retain Django permission filtering; current
  destinations are highlighted and their section opens automatically. Native
  disclosures support keyboard use; the drawer supports Escape and unavailable
  browser storage. No filter or sidebar Add shortcuts remain.
- The project override of Django's base template replaces its filter-dependent
  sidebar script with `admin_menu.js`; compare that template when upgrading Django.
  Local browser checks cover expansion, participant navigation and returning to Dashboard.
  This menu change has not been deployed to staging.

- Dashboard review cards are grouped under Rat Race 2.0, Rat Race 1.0 and
  Accounts and operations. Sections without permitted queues are omitted;
  existing queue permissions, counts and destinations remain unchanged.

- Layout follow-up: Dashboard is the first sidebar link on every admin page. The
  Dashboard contains review queues and runtime status only; duplicate section
  navigation was removed. It extends the admin base directly, avoiding Django's
  `.dashboard #content { width: 600px; }` rule. Browser preview at 1280px confirms
  966px available content, three card columns and no duplicated navigation.
- Layout correction deployed as `38b1bc8`; public release/readiness, installer
  worker checks and protected-data comparisons pass. Three focused Dashboard
  tests pass. Visual check used an isolated rendered preview; authenticated
  staging browser acceptance still requires owner sign-in in the in-app tab.

- `/admin/` now opens a role-aware Dashboard instead of redirecting into a
  model list. Cards link to pending 2.0 submissions, 1.0 claims/updates, avatar
  reviews, closure requests, catalogue reviews and reference jobs needing attention.
- Counts use each registered admin's view permission and queryset. Existing
  administration section links remain available; branding-only staff see no
  participant queues. Reference-source staff see release and worker heartbeat.
- Five focused tests pass, covering all standard roles, restricted branding
  access, a real pending-claim count and filtered queue destinations.
- Deployed to staging as `049f40f` on 24 October. Authenticated browser
  acceptance awaits sign-in in the in-app browser.

## Version-aware authority catalogue links (17 October 2026)

- The shared resolver collapses applicable versions of the same kind/stable ID
  to the latest applicable definition. Distinct alias identities remain ambiguous.
  Approval therefore links known items instead of recording null catalogue links
  after a second catalogue version is installed.
- `reconcile_broken_weapon_catalogue` is dry-run-first; `--apply` fills only null
  broken-weapon cumulative/daily links for exact item IDs. Existing links, raw
  identifiers, quantities and submitted evidence remain unchanged.

## Shared run breakdown dialogs (16 October 2026)

- Nine breakdown types now inherit `includes/run_breakdowns/base.html`: charts,
  weapon lists, activity lists/injuries, skills, landmarks and outposts. The
  shared shell takes section, title and optional description, with blocks for
  specialized content and formatted summaries.
- Shared footers hold totals, sorting notes and coverage warnings outside the
  scrolling content. Injuries use the same footer; empty footers are omitted.
  Header descriptions explain content, while chart captions stay with graphs.
  Four template tests and two focused activity/weapon regressions pass. Browser
  checks confirmed that a long list scrolls to its end without moving the footer.
- A narrow dark section bar holds an accessible close icon above the original
  heading font and description. Lists share a 44rem width; charts use 54rem.
  Existing scrolling, chart controls and dialog dismissal hooks are retained.
- Zombie kills belongs to Challenge progress; chart captions say Kills per
  day/week/month. Activity breakdowns use the Activity section label.
- Two shared-template tests and two kill-chart tests pass. The public-run suite
  passes 20 of 21 tests; the existing Back to RatRacer navigation-label failure
  remains unrelated. Synthetic browser previews checked titles, descriptions,
  landmark rows, icon closing and Escape dismissal. Production deployment is
  outstanding.

## Catalogue artwork continuity (15 October 2026)

- The icon map includes the occupation actually linked to an approved character,
  not only the newest catalogue lookup. Upgrading the catalogue cannot strand
  historical profession links; artwork resolution never rewrites those links.
- Public run/build artwork prefers the selected catalogue entry's imported
  Wiki/manual icon. While new-version artwork is pending, use the latest older
  imported icon with exactly the same kind and stable identifier. Never borrow
  from a different identity or a newer version, or change approved run evidence.
- Regression coverage checks fallback, replacement, version/kind/identifier
  boundaries and manual-artwork priority. No migration is required.

## Interactive injury body (14 October 2026)

- Health artwork uses the original game PNGs at native size, shrinking only
  when needed to fit the viewport. SVG tracing was rejected for edge artifacts.
  Re-run the health artwork importer if an installation imported the SVG trial.

- Injury modal uses original male/female game silhouettes, outlines and red
  body-part overlays with pixel-based pointer hit testing. Hover or tap opens
  an injury popup; arrow keys explore injuries and Escape dismisses details.
  The centred body replaces the previous dropdowns and permanent details panel. Paired counts come from approved injury metrics;
  missing type detail is explicitly unclassified. Partial history remains visible.
- New exports record character sex and approval stores starting/current values.
  The injury view selects the recorded body automatically; older exports retain
  the manual selector. No identity is inferred. Casey's synthetic injury pairs now match its existing
  type and body-part totals (19 injuries). Casey's local demo character now records
  male for starting/current sex, selecting the body automatically. Injury
  overlays use a brighter health-display red (#cc2424), with muted white
  uninjured areas.
- Migration 0011 adds body-part catalogue artwork. Normal game import without
  `--no-assets` imports health art from UI2.pack; targeted command:
  `import_health_body_artwork --game-root <path> --game-version <version>`.
  No bundled body images. 38 game-derived managed assets imported locally.
- Male/female rendering, chest counts, and hand selection verified in a local
  rendered-modal preview. Missing artwork retains the existing list UI.


## Trapping species artwork (14 October 2026)

- Trapping import prefers matching adult species artwork when available, avoiding
  placeholder caught-item images such as the game's rabbit item for raccoons.
  Catalogue display prefers the current icon key; manual overrides still win.
- Demo Casey now has one raccoon caught in a cage, taking both trapping totals
  to 32. Previous demo trapping data is backed up in outputs.


## Breakdown icon audit (14 October 2026)

- Activity and weapon breakdown icons now read exclusively from catalogue assets.
  Removed the last display-specific mapping for trapped animal categories.
- Animal import and review discover registered `TrapAnimals` types and resolve
  their caught-item texture from game scripts. Existing live-animal definitions
  retain priority for shared IDs. The local import added four trapping categories,
  with all four wiki images available. 26 focused tests pass.
- Injury and body-part rows remain text-only; unknown IDs do not get substitute
  artwork. No run evidence was changed.


## Fluid catalogue artwork (14 October 2026)

- Fluid records and translated names now import from generated game scripts.
  The importer reads the shared fluid texture from the vanilla crafting UI;
  wiki reconciliation fetches it as a normal catalogue asset.
- Milk breakdowns resolve fluid entries rather than using the hardcoded
  `Base.Milk` carton. Approved fluid metrics now link to fluid catalogue entries;
  previously unlinked rows resolve at display time without rewriting evidence.
- Local migration 0010 is applied. All 61 game fluids, including cow and sheep
  milk, imported with wiki artwork. No separate image package is required.


## Animal catalogue import (14 October 2026)

- Game imports and catalogue review snapshots read raw animal IDs, breed icon
  references, sex and baby relationships from installed animal definitions.
- Wiki reconciliation includes animal entries, translating `Item_` texture
  keys to wiki filenames and using normal managed catalogue assets.
- Removed the temporary animal icon pack and its deployment command. Normal
  catalogue approval queues the existing wiki sync. Both import commands accept
  `--kind animal` for targeted refreshes. No animal images need packaging.
- Local Build 42.21 validation imported 30 animal records and all 30 wiki
  images successfully. Repeat imports leave them unchanged. 23 focused tests pass.
- Representative breed artwork is deterministic; adult carcass artwork avoids
  the calf icons the game reuses for live adult inventory pickup.

## Activity breakdown cells (14 October 2026)

- Recorded injuries, fish caught, animals trapped, animals slaughtered, animal
  births and milk collected now open breakdown modals when positive detail rows
  exist. Trapping has separate animal/trap groups; injuries have separate
  injury-type/body-part groups. These dimensions are never added together.
- Uses whole-cell links and muted chevrons. Hover and keyboard-visible focus
  share Long Road's inset amber outline and subtle background tint. Both interactive
  cells scale to 104% from their centre on hover or keyboard focus, including
  text, background and border; reduced-motion
  preferences disable the transition. Normalized approved summaries/metrics
  take precedence over legacy approved projections, including empty authority.
  Cells with totals only remain plain. Names/icons resolve through catalogues
  where available; partial coverage and fractional milk litres are retained.
- Four focused presentation regressions pass. No migration is needed.

## Outdoor temperature history (14 October 2026)

- The character toolbar now has a thermometer with approved run-wide high/low
  values and a matching history modal. Highest/Lowest checkboxes control two
  distinct lines; daily, weekly and monthly grouping uses the same range menus
  as weight. Weeks/months retain period extrema, not averages. Tooltips retain
  each extreme's date/time; unknown history stays absent and partial coverage
  is disclosed. The modal supports pointer and keyboard inspection.
- Approval stores independent exported run records in `RunTemperatureSummary`
  and daily values in nullable typed `RunDailyRecord` fields. Full timestamp
  observations are retained beside each value. Pending submissions do not
  change this authority, and no daily-sum reconstruction is used.
- Migration 0065 is applied locally. Temperature and export regression tests
  pass, as do JavaScript grouping tests. The wider public-run suite has one
  pre-existing navigation-label assertion failure, reproduced with the original
  template. Daily/weekly/monthly controls, both line toggles and timestamp
  tooltips were browser-checked using synthetic data without altering runs.
- Local website responds HTTP 200 with one logical reference-worker process
  tree. Production deployment and real in-game temperature export verification
  remain outstanding.

## Kills by weapon modal (14 October 2026)

- The favourite weapon button opens a modal matching Broken weapons, with
  catalogue icons, counts and proportional bars sorted by kills then name.
  Approved weapon authority takes precedence over legacy approved projections;
  the button and list use the same source. Partial tracking and empty records
  have explicit messages. Existing dialog dismissal and focus handling apply.
- Three focused weapon-modal and broken-weapon tests pass. No migration is
  required; public deployment remains outstanding.

## Weight history graph (14 October 2026)

- Sandy Isaacs' local 3,650-day demo history now has synthetic measured weights
  and calendar dates for all chart groupings, ending at 80 kg. Only its demo
  daily rows were updated; original submission evidence remains unchanged.
  Previous daily values are backed up in `outputs/sandy-demo-weights-before-20261014.json`.

- Replaces the initial delta plot with a Better Daily Reports-style measured
  weight graph: By Day/Week/Month, Last 7/28 days, Last 12/52 weeks, Last 12
  months or All Time. Weekly/monthly points average available daily weights.
- Compact square points, hover/touch and keyboard inspection and active-run
  In Progress markers replace the large daily table. The vertical scale spans
  the selected range's daily minimum minus 1 kg to its daily maximum plus 1 kg,
  retaining daily extremes when displaying weekly or monthly averages.
- New mod exports carry measured daily weights. Approval stores them in nullable
  `RunDailyRecord.weight_kilograms` (migration 0064). Older omissions remain
  unknown, without back-calculation or modification of immutable evidence.
- Daily gaps remain disconnected. Calendar months require recorded dates.
- Migration 0064 is applied locally. All 75 export tests, two chart-data tests,
  three JavaScript grouping tests and three focused desktop Lua checks pass.
  The controls and point tooltips were browser-checked with a synthetic fixture.
  The local site was restarted and verified with HTTP 200 and one worker tree.
  In-game export verification and public deployment remain outstanding.

## Missing catalogue artwork audit (12 October 2026)

- Item artwork now uses explicit Icon first, then the first non-empty
  IconsForTexture variant as the representative image. The catalogue importer
  and PZwiki reconciliation both support this, including existing blank-key
  records via their retained raw properties. Manual icons remain protected.
- Local missing-only reconciliation imported 469 assets across catalogue
  versions, retained 8,926 existing assets and protected 35 manual assets.
  All five demo weapons now resolve icons, including Crowbar and Hunting Knife.
- The remaining 532 distinct records were audited: 327 moveable/default-icon
  entries need world artwork rather than default.png; 198 clothing records are
  wound, bandage, makeup or stubble overlays; six are mounted animal skulls;
  one is Custom Occupation, whose public presentation already has a local icon.
  These are not missing IconsForTexture mappings. Do not substitute unrelated
  inventory images or claim complete artwork coverage.
- Placeholder default icons are explicitly reported as requiring world artwork,
  rather than repeatedly requesting default.png. The missing-only command
  retries unresolved entries without downloading existing PZwiki/manual images.
- Eight catalogue regression tests pass. Code deployment remains outstanding;
  run import_pzwiki_icons --missing-only on each deployment to reconcile assets.

## Broken weapons details (12 October 2026)

- The Broken weapons activity label opens the shared public detail modal with
  weapon counts sorted descending, then alphabetically for ties. Rows share
  trait styling and show catalogue icons and counts, with proportional fills
  representing their share of total breaks. No percentage text is shown. Approved
  normalized statistics take priority over older export projections. Partial
  tracking is labelled explicitly. Without a breakdown the label is plain text
  and no modal is rendered. Deployment pending.

## Partial outpost progress (12 October 2026)

- The public outpost bar and weighted leaderboard score now average individual
  outpost progress over the catalogue target, including partial progress. The
  completed count remains separate. Unrounded ratios are used for scoring.
- Approved authority and older projection paths both follow the agreed
  aggregate formula in MOD Decision 002. Deployment remains outstanding.

## Event evidence review (11 October 2026)

- Integrity findings linked to events and chronology review markers open an
  evidence dialog with payload fields, event time, day and raw event JSON.
- Every chronology event opens the evidence dialog, including events without
  review warnings. All 16 registered event types have readable titles. Catalogue
  names resolve skills, outposts, requirements, towns, locations, items, recipes
  and mods where available; unknown identifiers remain explicit. Kill milestones
  and outpost requirements have contextual labels. Extension fields remain visible.
- Nested payloads display as labelled facts rather than JSON excerpts. Review
  reasons use readable descriptions, clock values use hours/minutes, and elapsed
  hours use days/hours/minutes. Technical hashes remain in raw JSON.
- Grouped findings offer Previous/Next navigation through their related events.
  Covered-by-approval events remain inspectable. Opening details never records
  approval; existing submission decisions and audit workflows remain authoritative.
- Native dialog keyboard handling, explicit Close, backdrop dismissal and focus
  restoration are supported. Inline evidence disclosures remain usable without
  JavaScript. No migration is required; deployment remains outstanding.

## Challenge edition names (11 October 2026)

- Rat Race 1.0 is the original challenge and is still running. Rat Race 2.0 is
  the next edition in development; standings remain separate.
- Public profiles, dashboards, claims, update forms and moderation copy use
  numbered editions. Stored page/navigation copy receives a wording migration.
- The import cutoff is a spreadsheet handover date, not challenge closure.
  Existing approved claimants can continue submitting Active 1.0 run updates.
- Internal legacy identifiers and existing URLs remain compatible.
- Deployment remains outstanding.


## Leaderboard progress authority (5 October 2026)

- Verified-run rankings now calculate weighted completion from the same approved
  category ratios as the public run page, rather than the obsolete exported
  `challengeProgress` field. Sparse exports no longer receive a zero score.
- Preserve the 50% kills, 25% outposts, 25% skills weighting and existing
  renormalisation when a category is unavailable. Use unrounded ratios before
  rounding the final score to two decimal places. Landmarks do not affect rank.
- Eleven focused leaderboard and partial-skill checks pass. A broader run-page
  check has a pre-existing Back to / Return to wording mismatch, reproduced
  with the unchanged run presentation code. Deployment remains outstanding.

## Collapsible submission video (4 October 2026)

- Submission review embeds use a keyboard-accessible Embedded video disclosure.
  Only the player collapses; evidence status, audit window, provider, broadcast
  link, timestamps and clip links remain visible.
- Expanded is the first-visit default. Each moderator's choice is remembered
  across submissions in this browser using account-scoped local storage.
  The disclosure remains usable when storage is unavailable or JavaScript is off.
- No migration is required. Deployment remains outstanding.

## Embedded VOD referrer policy (28 September 2026)

- The submission evidence iframe explicitly uses `strict-origin-when-cross-origin`
  so YouTube receives the site origin required to avoid player Error 153.
  The site-wide `same-origin` policy remains unchanged, and cross-origin embeds
  do not receive moderation-page paths or query strings.
- Playback verification on DEV remains necessary after deployment.

## Submission validation feedback (27 September 2026)

- The submission form checks supplied VOD URL formats after a 500 ms typing
  pause, on blur and on submit. A floating dismissible amber helper beneath the
  URL field requests a valid Twitch or YouTube VOD without moving page content.
- Both the VOD helper and Submit Evidence helper use `RatRaceHint.create` in
  `anchored_hint.js`. Supply `anchor`, `element` and `placement` (`top`, `bottom`,
  `left` or `right`); the returned control exposes `show`, `hide`, `position`
  and `destroy`. Helpers follow scroll/resize, flip when the opposite side has
  more room, and clean up on page departure or modal close. Modal helpers mount
  inside the dialog so they remain in its top layer.
- Helpers support `type: "info" | "error" | "warning" | "success"` (default
  information). They use a tinted surface with consistent text weight and a
  semantic border, pointer and icon instead of the filled button appearance. Submission field errors use
  the error variant and matching error-colour field outlines.
- Invalid submissions show a toast and focus/scroll to the first invalid field,
  revealing collapsed export inputs when needed. Server-returned field errors
  receive the same feedback; active-run blocks retain their existing dialog.
- Empty evidence remains a server-side challenge-policy decision. URL format
  checks do not establish video availability or ownership.
- Other submission field errors (including required export, timestamps, extra
  broadcasts and server validation) and export-file errors use the same floating
  control. Error lists remain available as a no-JavaScript fallback.
- Submission feedback uses the dedicated top-centre `RatRaceToast.show` control
  (`message`, `type: "info" | "error"`, optional `title`, `signal`, `duration`).
  It has a severity icon/accent, dismiss action, accessible announcements and
  hover/focus timeout pausing. Live site notifications retain their separate
  bottom-right toast. Field hints remain anchored beside the relevant control.
- Floating hints hide when their anchor is inside collapsed details, and
  reposition on reopening. Toggle events explicitly refresh their visibility.
- Fifteen focused JavaScript checks, syntax validation and Django system checks
  pass. The owner accepted the local browser presentation after testing.
  Deployment remains outstanding.

## Staging navigation fallback fix (26 September 2026)

- Cloudflare injects its email decoder into HTML and removes the script node after
  execution. The fetched response still contains it, so the previous unknown-script
  guard rejected every page on staging. Local development has no Cloudflare injection.
- The guard now exempts only the same-origin, known Cloudflare decoder outside main.
  Other unknown scripts, account changes and admin/auth destinations still fall back.
  Protected email links in swapped content are decoded without executing fetched scripts.
- Fallbacks emit a console warning and `page:navigation-fallback` event containing a
  reason and pathname, without query strings, response bodies or account identifiers.
- Regression command: `node tests/javascript/page_navigation.test.cjs` (12 checks).
  Browser fixture: `python tests/javascript/navigation_fixture_server.py`, port 8766.
  Old code reproduced two GETs and a changed header token; fixed code made one GET
  per navigation and retained the header. Email text and mailto links were verified.
- DEBUG=False plus WhiteNoise CompressedManifestStaticFilesStorage collectstatic
  succeeded locally (444 assets). Django system checks pass. Standard release
  collectstatic is required; no migrations or environment changes. Not deployed here.

## Persistent participant navigation (26 September 2026)

- Participant browsing now replaces main content across home, rankings, rules,
  mods, exploits, dashboard, profiles, runs and settings. GET filters and query
  links also use this navigation; titles, focus and history follow the destination.
- Page lifecycle callbacks initialise controls on arrival and release gallery
  timers and document/window listeners on departure. Notification history shares
  the same navigation rather than maintaining a second history handler.
- Notification links follow participant redirects with smooth navigation and refresh
  the unread badge. Admin destinations continue with a full page load.
- Authentication, provider connections, downloads and POST submissions retain
  normal navigation. Changed identity, unknown scripts and failed loads fall back.
- Browser checks covered home, leaderboard build dialogs, rules tabs, mod search
  and information dialogs. JavaScript syntax and Django system checks pass.
  No deployment has been performed.


## Live reference-job progress (24 September 2026)

- The update form offers Stable / Unstable and records the chosen branch on
  each job. SteamCMD receives that saved branch explicitly. `STEAMCMD_BRANCH`
  sets the default (public unless configured; local development uses unstable).
  Migration `operations.0013` is applied locally.
- Running Steam updates also read timestamp-filtered progress lines from the
  SteamCMD console log because redirected Windows output may remain buffered
  until exit. Login/session lines are excluded. Branch and progress regression
  coverage passes (25 focused tests).

- Steam update and decompilation job pages poll permission-checked status every
  two seconds, showing elapsed time, current activity, completion details, and
  an optional auto-scrolling output tail capped at 64 KB.
- Workers capture merged tool output while processes run. SteamCMD percentages
  describe the current stage; Vineflower INFO output reports activity without
  an estimated overall percentage. Steam account names are redacted from the
  stored update output. Existing jobs have no retrospective output capture.
- Local migration `operations.0012` is applied. Focused worker, authentication,
  permission, output-capture, and timeout tests pass (22 tests).

## Optional signup country / territory (20 September 2026)

- Signup includes an optional country/territory dropdown labelled Country / territory,
  defaulting to Prefer not to say. Existing participant records remain blank.
- `django-countries==9.1.0` supplies the choices; migration `0060` adds the field.
  The country / territory is editable by participants in account settings (including clearing it) and in participant administration and included in the
  participant's own data export. Rankings display its flag after the participant name, with the country name as accessible text and a tooltip. Blank selections show no flag.
- The privacy notice records this optional information, version `2026-09-20`.

## Staging deployment decision (14 September 2026)

- Keep `G:\RatRace_Staging` as the sole staging root, with immutable releases.
- Routine deployment uses `Install-RatRaceStagingStartup.ps1` with one UAC
  confirmation. Preparation automatically runs migrations, role bootstrap and
  static collection before replacing the staging web/worker tasks.
- Retain existing release/process-tree, readiness and worker-heartbeat checks
  and production/GSA isolation. This repository change performs no host actions.

## Branch and worktree

- Canonical development branch: `codex/rat-race-dev`
- Canonical local worktree: `The Great Spiffo's Rat Race`
- Website and Project Zomboid mod contracts evolve together on the unified
  development branch.
- The canonical local development runtime now lives here too. Its ignored
  `.env`, SQLite database, and media library were migrated from the obsolete
  `The Great Spiffo's Rat Race - Website` worktree on 2026-08-15. Do not start
  or update the obsolete worktree as the local website deployment.

## Goal

Prepare the community release: verified accounts, Workshop requests, managed
rules/mod policy and RR 1.0 handover with claims, updates and rankings. Include
RR 2 in the application but keep it disabled until its separate contract and
activation acceptance. See FIRST_RELEASE_READINESS.md for the staged scope.

The Project Zomboid catalogue remains a lean lookup and resolver layer.
Kind-specific classifications and gameplay fields belong to typed detail
records, while aliases and assets remain shared catalogue relationships.

## Done When

- The production environment, database, persistent media, web process, and
  reference worker are deployed and recoverable.
- Required secrets and provider integrations pass deployment health checks.
- Registration, account, Workshop review, RR 1.0 and public information journeys
  pass representative production-shaped acceptance, with RR 2 proven disabled.
- Retention automation and the final pre-launch privacy review are complete.
- The Rat Race 1.0 handover dataset is imported only after the team selects its
  spreadsheet handover date.

## Submission review journey: implemented locally

The owner agreed the revised [submission review policy](SUBMISSION_REVIEW_POLICY.md)
on 11 September 2026. The local website now implements:

- **Challenge Runs** is the single moderation workspace. Shared starting views
  are Needs Review, No Recent Audit, Active and All. Needs Review is the first
  visit default; the last selected accessible tab and filters are remembered
  per moderator in the database.
- Moderators can save personal filter/sort views and hide, restore or reorder
  available tabs. Administrators with `manage_shared_run_views` can publish
  and edit shared views. New shared views append without resetting user order.
- Only the earliest unresolved submission can be opened for review. Later pending
  rows remain visible but locked until reassessment after the earlier decision.
  Completed submissions remain available for inspection and audits.
- Run-local Overview, Submissions and Audits tabs retain the complete ordered
  history and preserve run context when reviewing. Old list links redirect to
  the unified workspace; approval and audit decisions remain separate.
- Audit filters include unfinished audits and VOD windows closing within 48
  hours, elapsed windows and unknown broadcast dates. No Recent Audit finds
  accepted submissions without a latest passed audit, rather than inventing
  an obligation based only on elapsed time.
- Challenge Modes configure Evidence required (default on). Required modes reject
  new submissions without a supported VOD and block manual approval without evidence.
  Optional modes permit manual review and clean automatic updates without footage. Accepted records are not retroactively changed.
- Automatically approve routine updates only after validation and applicable VOD evidence
  checks pass, with no review trigger or unresolved earlier submission.
- Require human review for new mod changes, debug use, outpost completions,
  explicit time-deviation events and reconciliation/recovery events. Previously
  reviewed cumulative events do not trigger again.
- Embed VOD evidence where supported. Audit within seven days of broadcast where
  possible; later disputes require team discussion. No mass approval is planned.

Next action: a signed-in team acceptance pass covering a first submission,
clean VOD-backed update, flagged update, evidence correction and recorded audit.
Migrations are applied locally; production deployment and live provider checks
remain outstanding. Earlier manual-only descriptions below describe prior behaviour.

## Implemented

- Production-shaped direct-Uvicorn deployments serve persistent branding,
  uploaded, and generated catalogue media from the root-relative `/media/`
  route independently of `DEBUG`. The asynchronous route precedes editorial
  catch-alls, rejects path and symlink escapes, preserves content types, and
  provides browser caching without treating media as collected static assets.

- Project Zomboid reference administration accepts the Steam account identity
  and temporary authentication only. SteamCMD, installation, Java, and
  Vineflower paths resolve from protected deployment settings and appear
  read-only for diagnosis. Legacy database path values remain compatible but
  cannot override updates, decompilation, or catalogue-review snapshots.

- Production-shaped ASGI deployments require request-scoped PostgreSQL
  connections with `POSTGRES_CONN_MAX_AGE=0`; startup validation, deployment
  checks, environment examples, and Windows generators reject or avoid a
  persistent connection value.
- Windows startup-task replacement now stops the complete Rat Race process tree
  within the selected installation root, proves web and worker task startup,
  and waits for web readiness plus the matching worker heartbeat without
  affecting another Rat Race environment or unrelated processes.
- Run approval limits its PostgreSQL row lock to the submission while retaining
  the separate Challenge Run lock, including first approval with no baseline.
- The live-notification event stream supplies an explicitly asynchronous
  iterator to Django under ASGI.

- The first normalized run-authority slice now stores the approved export
  contract version, one character, selected starting traits, spawned starting
  traits, mutable current traits, and starting-location evidence on the run.
  Trait and occupation rows retain raw Project Zomboid IDs and link directly to
  catalogue entries when resolved. Starting-location rows can also link to the
  versioned geography catalogue.
- Run-submission approval now locks the submission and run, refreshes the first
  authority slice, updates the approved snapshot, and sends its notification in
  one database transaction. A forced importer failure is covered by a rollback
  test and leaves the submission received and the run pending.
- The Run data danger zone provides a staging and local-development moderation
  reset for one run or all runs. It transactionally returns submissions to the
  review queue, clears approval-derived authority and baseline links, and
  preserves uploaded exports, evidence, run identities, and participant
  notifications. The permanent data purge remains a separate operation.
- Pending run submissions now support evidence-only corrections without
  replacing their immutable tracker export. Participants can update evidence
  proactively from the dashboard or follow a moderator's direct Awaiting
  Evidence notification. Every evidence snapshot remains in an audit history,
  later submissions stay chronologically blocked, and corrected evidence is
  reassessed before review. Approval independently rejects red blocking
  findings and any change to the currently approved event prefix. New uploads
  must also be at least as current as the newest existing submission.
- The signed-in player run page presents `Spawn choice` and `Starting location`
  from run-owned authority. Starting location is an icon-only link using the
  newest active `Base.Map` catalogue artwork, with `View map` alternative text;
  coordinates remain hidden in the presentation but preserved in the canonical
  `https://map.projectzomboid.com?{x}x{y}x{z}` destination. A random choice remains
  labelled `Random Spawn, KY` without revealing its resolved region.
- Projection schema 2 outpost imports preserve sparse current-state evidence and
  validate first completions against their sole permanent ledger events. Approval
  rebuilds only observed `RunOutpost` and `RunOutpostDeliverable` records with
  bounded lifecycle summaries, raw IDs, and nullable catalogue links. Missing
  catalogue-backed records mean unexplored or incomplete. Public run cards,
  rankings, and community outpost counts now prefer run-owned authority.
- Approved sparse skill and kill evidence now rebuilds normalized `RunSkill`,
  `RunKillSummary`, and `RunWeaponKill` authority. Missing catalogue skills and
  kill-source rows resolve to zero for presentation, while partial baselines and
  raw Project Zomboid source IDs remain stored evidence.
- A persistent production-shaped staging environment is live at
  `https://dev.tgsrr.com` from the isolated `G:\RatRace_Staging` root. It uses
  its own PostgreSQL cluster, protected configuration, filesystem state, empty
  application data and repository-controlled
  presentation. `[DEV]` titles, a persistent development/test banner,
  anti-indexing headers and a full-disallow `robots.txt` distinguish it from
  production. Only the working Graph mail integration is currently shared;
  all other external providers remain deliberately unconfigured. Release
  `1676dba` is running; its web and worker scheduled-task actions still need to
  be updated from an actual elevated Windows PowerShell session before restart
  recovery can be accepted for this release.
- Permanent participant accounts using nickname, email, and password.
- Self-declared 18+ participation eligibility with versioned confirmation and no
  collection of dates of birth or identity documents.
- Email verification with pending, verified, expired, disabled, and removed states.
- Participant login and secure password recovery.
- Participant account summary, password change, staff administration link, and
  secure logout controls.
- A versioned participant privacy notice, participant JSON data download, and
  authenticated account-closure requests visible to administrators. The notice
  identifies the configured providers and purposes, international processing,
  essential storage, automated checks, retention schedule, rights and the
  `support@tgsrr.com` contact. Staging adds a test-data warning.
- Central environment-backed `SITE_*` configuration for public operator identity,
  company details, privacy contact, eventual public URL, and brand fallbacks.
- Singleton Branding backend with safe environment defaults, immediate
  public rendering, and a scoped Branding Administrator role.
- Optional backend-managed header logo, favicon, social sharing image, homepage
  feature image, and decorative background image. Each slot has an independent
  enable switch and retains its text or theme fallback when disabled.
- Reusable image library with thumbnails, friendly names, original-file metadata,
  immediate validated multi-file uploads, and image selection from Branding.
- Configurable public attribution to The Indie Stone's terms, kept separate from
  the ordinary non-affiliation disclaimer.
- Managed visual themes with three editable presets, private signup-page preview,
  duplication, restoration, activation, and validated design controls.
- A protected backend-managed Homepage assembled from ordered, reusable,
  responsive sections without administrator-authored HTML or JavaScript.
- Managed Pages include dedicated Separator sections for intentional spacing.
  Editors may choose space only, a subtle line or an accent line, with small,
  standard or large spacing and the usual managed section widths.
- Managed sections can also contain Separator blocks for the same spacing and
  rule treatments within an individual section column.
- Existing content blocks can be dragged between sections and columns. Moves,
  removals and their resulting parent changes are saved atomically with the
  page, preventing an emptied source section from cascade-deleting blocks that
  have been moved elsewhere in the editor.
- A public managed Rules page at `/rules/` provides the Stable challenge's
  concise fair-play contract, objectives, mod policy, evidence requirements,
  bug-recovery boundary, run endings and moderation expectations. Its seeded
  sections remain fully editable through the existing page builder, and a
  top-level Rules navigation item exposes it to everyone.
- Managed Pages support Tabbed Content sections containing two, three or four
  tab panels. Each panel reuses the ordinary column block editor, so blocks can
  be added, reordered and dragged between tabs without introducing a separate
  content system. Editors manage each tab's label, short description and
  default selection, plus a horizontal or vertical section orientation. Vertical
  tabs use a left-hand rail on wider layouts and the established horizontal
  scroller on narrow layouts. Public tabs use accessible keyboard controls,
  direct-link URL fragments and a reduced-motion-aware content fade. The Rules
  page presents its detailed material through Getting
  Started, Fair Play, Evidence, and Endings & Rulings tabs.
- A public managed Exploits page at `/exploits/` sits beneath Mods in the Rules
  navigation branch. Exploit rulings are server-managed catalogue records with
  a classification, concise ruling, optional guidance, publishing state, and
  display order. The public vertical tabs contain one entry per published
  exploit, including the settled Spiffo's Council rulings on zombie
  force-spawning, trapped-animal Nimble farming, and combat-built fence or
  window grids. Each ruling can include ordered example images selected from
  the managed image library, with required alternative text and optional
  captions. Accidental-discovery and evidence guidance avoids treating
  unpublished edge cases as
  approved behaviour.
- Managed Pages include dedicated Community Statistics and Card Group blocks.
  Standard and linked action cards can be mixed within one group. The homepage
  uses three destination-led linked cards and replaces
  its embedded leaderboard with an edge-to-edge alternate-surface statistics
  bar, framed by full-width top and bottom rules only, calculated exclusively
  from verified runs with approved canonical submissions. Editors choose and
  order supported metrics without controlling database queries. The initial
  metrics are Rats in the Race, Zombies Eliminated, Days Endured, Outposts
  Claimed, Fallen Survivors, Average Kills per Day and Real Hours Raced. Real
  Hours Raced sums cumulative active-gameplay milliseconds from each run's
  approved canonical projection rather than estimating from in-game time.
  Each action card is itself a keyboard-accessible link with managed alt text,
  a validated destination, an optional manually authored number or short label,
  and a restrained hover or focus lift. Cards size to their content rather than
  reserving space for a separate footer action. Every card inherits its card
  group's audience by default, or can independently target everyone, signed-out
  visitors, signed-in participants, or remain hidden. Editors add either card
  type from a split Add card control, and linked-only destination fields remain
  contextual to linked cards.
- The reusable `Ranking Table` block and editorial `/leaderboard/` Page share
  one official-run query implementation. Editors can configure additive mode,
  build, lifecycle, and participant filters; result selection; ordering; row
  limits; visible columns; and supporting presentation without controlling
  eligibility or canonical values. Public rendering preserves signed-in detail
  gates and uses a horizontally scrollable compact table on narrow screens.
- Flat backend-managed public pages at protected `/pages/<slug>/` addresses,
  with page-owned navigation labels, visibility, and ordering.
- An immutable Code-managed Pages registry in Website Content administration.
  Version-controlled definitions install stable keys, display identities,
  descriptions, fixed audiences, availability and route metadata. Navigation
  Items may target available fixed application routes alongside editorial
  Pages, while planned and address-driven routes remain non-selectable. The
  editorial Homepage remains solely in Pages and is not duplicated in the
  Code-managed Pages catalogue. Run Django migrations after changing the
  version-controlled registry definitions so the deployment reconciles their
  availability and route metadata into the database.
- A public Mods catalogue at `/mods/` with search, Allowed and Disallowed ruling
  filters, illustrated and compact list views, a pinned Required TGSRR Workshop
  entry, a curated Recommended section for selected Allowed mods, and responsive
  rules and submission modals. Recommended is a separate feature flag rather
  than a ruling, and recommended entries are not duplicated in ordinary
  results. The page states that only
  mods explicitly listed as Allowed or Required may be used; Disallowed and
  unlisted mods cannot be used. Its More Info modal explains the cosmetic and
  vanilla-information rules with generalised examples. Signed-in participants
  can find a mod by Workshop name, numeric ID or full Steam URL and provide a
  required reason. Name search uses Steam's supported `QueryFiles` API with a
  protected `STEAM_WEB_API_KEY`. Exact ID and URL resolution remain available
  without that key. The website does not parse Steam's rendered Workshop pages
  as an integration fallback. Steam confirms that the item exists for Project Zomboid, duplicates
  report their existing Required, Allowed, Disallowed or Pending review state,
  and valid new items enter Pending review without becoming public rulings.
  The Discord mod-policy record supplied on 1 August 2026 has been normalised
  into 59 unique historical entries and resolved against Steam: 54 retain a
  Previous Unstable ruling of Allowed and 5 retain Disallowed. All 59 current
  rulings remain Pending review until the permanent Stable voting workflow
  produces an authorised final decision.
- The permanent mod-approval journey is implemented in administration. Its
  Mod approval queue sorts Pending review records first, exposes a dedicated
  Pending shortcut and opens a focused review page containing the participant
  reason, Steam destination, previous Unstable provenance and editable final
  decision fields. Eligible Workshop Mod Approvers, Challenge Administrators and super
  administrators cast one attributable `Allow`, `Disallow` or `Discuss` vote
  per Pending mod and may revise it while voting remains open. Disallow and
  Discuss require a reason. Vote totals produce an advisory recommendation or
  discussion-needed state but never publish a ruling automatically. Moving a
  Pending record to Allowed or Disallowed requires a public rationale and
  records the authorised reviewer and timestamp. The final reviewer can insert
  a consistent Allowed or Disallowed rationale template, then edit and confirm
  the public wording before publication. Workshop Mod Approvers may
  vote in the queue; Challenge Administrators may edit final decisions. Run
  Submission Approvers are separately scoped to run reviews. Participant decision
  notifications remain the next slice.
- The current Workshop Mod records are development fixtures and imported
  preparation data. The project owner intends to wipe this table before the
  completed approval journey is tested from a clean state.
- Consistent primary navigation, authenticated-route redirects, accessible form
  metadata, keyboard focus treatment, and responsive local journey checks.
- Signup validates nickname and email availability, password policy and password
  confirmation when each control loses focus. Availability checks remain
  age-gated and rate-limited, while ordinary server-side validation remains the
  final authority on submission.
- Administration editing forms use one **Save** action that saves in place and
  continues editing. It activates only when the form has unsaved changes;
  workflow actions such as submission review remain separate.
- Registry-backed administration is presented by concern without moving its
  database models: Participant administration, Challenge configuration, Run
  moderation, and Platform integrations.
- A superuser-only System Operations danger zone previews and atomically purges
  every challenge run, run submission, and submission notification after exact
  typed confirmation. Participant accounts, platform integrations, challenge
  modes, catalogue data, managed content, and site configuration are preserved.
- Privileged, confirmation-protected closure processing with non-personal
  closure receipts and a documented nullable owner for future independent runs.
- Cloudflare Turnstile integration using official test credentials locally.
- Cache-backed request limits for signup, resend, and password recovery.
- Administrator roles, participant promotion, status management, and CSV export.
- Local development documentation and automated test coverage.
- Mod-export ingestion into immutable, individually reviewed submissions, with
  integrity verification and explicit administrator approval or reasoned
  decline. The first approved submission officiates its run; each later approval
  alone advances the run's canonical snapshot. A later generated snapshot may
  advance with an unchanged verified ledger so current-state changes are not
  discarded merely because no new semantic event occurred.
- Format-4 event blocks are retained as content-addressed verified records.
  Matching checksum, sequence range, starting hash and terminal hash allow later
  submissions and review pages to reuse decoded events while every manifest and
  complete ledger chain is still verified. Approval detects an exact approved
  event prefix, retains sealed daily authority, processes only appended events,
  and replaces the current active-day record. Any discontinuity uses the full
  rebuild path inside the same atomic approval transaction.
- The participant submission form accepts the tracker-generated `.txt` file by
  file picker or drag and drop, with direct export-text paste retained as a
  secondary fallback. All three paths use the same authoritative validation and
  immutable submission workflow. Pasting a Windows `.txt` path is detected and
  presents a focused file-chooser action with instructions to paste that path
  into the operating system's File name field.
- The canonical local background launcher performs a controlled restart on
  every invocation. It records both the Windows virtual-environment wrapper PID
  and the actual Python socket-owner PID, stops both, and discovers listeners
  with `netstat` because CIM process and TCP queries may be unavailable. It
  refuses unrelated port owners, then requires exactly one listener before
  reporting success. Route-specific changes must also be verified through the
  running HTTP server, using an authenticated request when the route is gated.
  In-process Django rendering is not proof of what port 8001 is serving.
- Current format-3 mod-export ingestion, including the signed ledger and complete
  character/trait projection, preserved on both the run and immutable submission.
  Current event-schema 2 ledgers are accepted; legacy and unknown event schemas
  are rejected. The run-snapshot projection remains schema 1. Decoder parity
  covers the mod's canonical number, map, event-metadata, framing, integrity and
  size rules, with a real current-contract mod export retained as a golden test.
- Optional raw `challenge.id` and `challenge.gameMode` evidence within the
  schema-1 projection. Exact IDs map to managed Challenge Modes; unknown IDs are
  accepted as unmapped, empty IDs may map by the exact game-mode name, and legacy
  exports remain unspecified. Starting evidence and the current approved
  snapshot are preserved separately.
- Independent run lifecycle tracking for active, deceased, abandoned, completed,
  and invalidated runs, presented as Active Runs and Past Runs on the participant
  dashboard. A validated, hash-chained `run.ended` event and matching projection
  evidence now mark an approved death export as Deceased automatically. Other
  lifecycle decisions remain moderator-managed. Each Challenge Mode also has a
  configurable per-participant active-run limit, defaulting to one. Updates to
  an existing active run do not consume another slot. Participants can
  irreversibly deactivate their own active run without review; this marks it
  Abandoned, declines its pending submissions, prevents future updates to the
  same run ID, and immediately releases the mode slot.
- Active-slot admission uses the latest integrity-validated reported lifecycle
  without treating it as approved authority. Pending deceased runs release their
  active slot and are unlimited by default; Challenge Modes and expiring,
  reasoned participant overrides can bound active or pending-deceased runs.
  Approval still owns official lifecycle and prevents a newer active run from
  being approved before earlier terminal evidence is resolved.
- Challenge Run administration presents lifecycle as a dedicated `Set status`
  moderation action rather than an ordinary editable field. The moderator must
  choose a status and provide a reason; the previous status, new status, acting
  moderator, timestamp, and reason are retained in the run's administration
  history.
- The protected two-file Rat Race 1.0 Leaderboard and Rat Race 1.0 Hall of Fame importer,
  merged Unstable run records, public legacy ranking sources and participant
  claim journey are implemented. Signed-in participants can claim one legacy
  run for team review. A focused approval screen records the reviewer and
  decision, links approved historical identity to the participant and sends an
  account notification. The participant dashboard shows pending and declined
  claim states or, after approval, a dedicated Rat Race 1.0 panel containing
  one imported historical result. Active legacy runs use their current
  Leaderboard result; Inactive and Deceased runs use their Hall of Fame best.
  A separate edition divider and lifecycle tag keep legacy results explicitly
  separate from verified Rat Race 2.0 runs.
- Approved claimants with an Active legacy run can submit participant-authored
  updates containing character name, kills, Time Survived, Level 10 skill count,
  completed outposts, Alive or Dead state and Twitch or YouTube VOD evidence.
  Time Survived accepts `YY:MM:DD:HH` or plain words and is normalized into the
  full display plus decimal days without moderator arithmetic. The website
  calculates weighted progress from the established one-million-kill, 13-outpost
  and 35-skill targets. Only one update may await review per legacy run. A
  focused moderation screen approves or declines the immutable submission with
  a retained reason
  and notifies the participant. Approval advances the current result,
  advances the historical best only when stronger, and marks the run Deceased
  when the submission reports death. Pending and declined submissions never
  affect public rankings.
- Signed-in Rat Racers can open another participant's profile from their linked
  name in Stable or claimed Legacy ranking tables. The profile presents only
  approved participant-facing records: Personal Best, Active Runs, Past Runs
  and the claimed Rat Race 1.0 result when available. It does not expose
  submission history, pending or declined submissions, or moderation details.
- Signed-in verified-run page presentation at UUID-based addresses. Challenge
  progress is the first section and uses four short, responsive cards for
  kills, skills, outposts and landmarks. The Outposts card opens a dialog with
  all 13 catalogue-backed outposts, expanding the sparse authoritative run data
  for presentation only. Missing run records appear as collapsed Undiscovered
  entries without invented deliverable evidence. Discovered entries provide
  compact deliverable status details. Public rows
  mirror the mod's requirement, current-value and Passed/Pending columns and
  omit backend lifecycle counts. Each outpost is a bordered disclosure card
  with visible hover and focus feedback linking its rows to their owning outpost.
  The former summary grid and standalone World Progress section are removed.
  The character header has a compact build control that opens the starting
  occupation, selected starting traits and currently effective traits. The run
  page and leaderboard use one shared build-dialog template; the run page adds
  accessible Starting Traits and Current Traits tabs when both sets exist.
  Starting traits are ordered by catalogue point cost, zero-cost traits are
  presented as Passive, and the occupation shows its catalogue point value.
  When Project Zomboid omits a trait description, the tooltip derives a factual
  fallback from the trait's structured starting skill boosts.
  Current traits omit build costs and distinguish gained traits from traits that
  are no longer effective. A small
  state row exposes current weight and the favourite weapon from approved
  cumulative weapon-kill evidence through accessible hover text; their future
  history graphs remain pending authoritative history tables. Spawn choice and
  map-linked starting coordinates remain concise evidence in the header. Broken
  Weapons remains in Recorded Totals and can become interactive when its
  authoritative breakdown exists. Current skills follow in a grouped
  Project Zomboid-style panel using the complete version-controlled 35-icon
  in-game artwork pack from `deployment/assets/skill-icons`, installed into the
  catalogue as the preferred manual presentation with PZwiki artwork retained
  as a fallback. The Skills progress card opens that panel in a dedicated
  details dialog, matching the Outposts interaction and keeping the main run
  page concise. Town visits expand the sparse export against the 12 canonical
  town definitions, presenting omitted towns as unvisited. Activity totals and
  clearly distinguished in-game
  export and website receipt timestamps without exposing raw run IDs, checksums
  or ledger hashes. Charts remain a later signed-in presentation layer.
- Participant notifications for submission receipt and moderation decisions,
  with ASGI/SSE live invalidation, immediate bell/dropdown refresh, unobtrusive
  title toasts, a visible-tab polling fallback, and in-place refresh of
  participant dashboard run and moderation panels.
- A dedicated Project Zomboid Catalogue administration section with stable IDs,
  display metadata, version ranges, aliases, a reusable resolver, and a scoped
  Zomboid Integration staff role.
- Super-admin Project Zomboid reference operations with short-lived Steam
  authentication, a separately supervised queue worker, installed-build checks,
  and website-triggered Vineflower decompilation. Decompiled output is generated
  into immutable build/job directories, validated before activation, and tracked
  against the installed Steam build so stale Java reference data is visible.
- Catalogue imports use a two-stage super-admin workflow. A background review
  stores the exact interpreted snapshot and clearly separates additions,
  changes, and deactivations without mutating live catalogue data. Explicit
  approval applies only that reviewed snapshot; changed build IDs or source
  paths make the review stale and require a new comparison.
- Automated Catalogue v2 ingestion from an installed Project Zomboid build for
  traits, occupations, skills and items. Generated game definitions and English
  translations populate typed detail records (costs, descriptions, XP boosts,
  exclusions, granted traits and recipes) without manual transcription.
  Items retain their exact full type (for example `Base.BoneClub`), raw item
  definition, tags, weight and texture key. Exact display-category identifiers
  and translated names live in a dedicated table, and deterministically
  resolved weapon skills reference the existing Skill Details records rather
  than duplicating strings. A deterministic
  analysis layer records overlapping capabilities rather than forcing items
  into one category: the same item may be a weapon and a tool, while literature
  may additionally be a book or magazine. Weapon categories resolve to their
  governing skill where Project Zomboid exposes enough evidence.
  Deterministic texture relationships are retained for every available icon,
  including shared item texture keys used by weapons, tools, books and magazines.
  Approval queues a background PZWiki reconciliation which uses those keys to
  import matching catalogue PNGs into managed media. PZWiki is the presentation
  authority for supported catalogue artwork; installed Project Zomboid files
  remain authoritative evidence for identity, details, texture availability and
  checksums but do not replace a served PZWiki image. Manual overrides remain
  protected. A super administrator can also queue the same reconciliation from
  the Project Zomboid reference source page. Catalogue approval and PZWiki
  reconciliation are separate operational concerns: every reconciliation has
  its own job record, trigger, lifecycle timestamps, status and final summary.
  Completed jobs also retain a structured unavailable-artwork report, grouped
  by catalogue kind and failure reason in administration, so unsupported icon
  keys and expected PZWiki files that do not exist remain directly inspectable.
  The approved catalogue review remains immutable and records only the reviewed
  game-data decision. Shared filenames are fetched once per job and reruns do
  not duplicate unchanged assets. Missing Wiki artwork is reported rather than
  guessed. Transient PZWiki download failures are retried per asset and, if still
  unavailable, are recorded in the structured report without aborting the
  catalogue-wide job. The latest reconciliation completed successfully on
  31 July 2026: 16 images were imported, 4,483 were unchanged, 748 unavailable
  results were recorded for review, and no manual assets were overwritten.
  Local and production deployments must run `run_reference_update_worker` as a
  separately supervised process alongside the web server. The web server does
  not consume queued reference or artwork jobs by itself. Avoid concurrent
  database polling during long write-heavy jobs when developing with SQLite;
  production uses PostgreSQL and must supervise and restart the worker.
- Website-owned animal taxonomy maps known raw Project Zomboid animal
  identifiers to display names, species and life stages while preserving unknown
  or modded identifiers as unclassified evidence.
- A host-managed full Project Zomboid reference source records installed Steam
  build state and auditable update jobs. Admin and scheduler requests enqueue
  work without blocking HTTP; a separately supervised worker runs the fixed
  SteamCMD update using the host's protected cached login. Jobs record their
  trigger, requester, queue/start/finish times and result, suppress duplicate
  active work, and notify super-admins when a build changes, an update fails, or
  authentication must be renewed. Catalogue diff, review and promotion
  automation remains next.
- A provider-neutral connected streaming-account foundation for Twitch and
  YouTube, including immutable provider/channel identities, connection state,
  audit timestamps, administration and participant-facing account status.
- Production-shaped Twitch linking with encrypted rotating credentials,
  ownership proof, hourly-on-use validation, reactive refresh, explicitly
  cached recent broadcasts and clips, and immutable run-evidence snapshots for
  moderation.
- Real Twitch OAuth, channel linking, VOD/clip refresh, evidence selection,
  submission review and moderator approval verified end to end against a live
  Twitch channel on 24 July 2026.
- Twitch-side credential revocation is detected on the next validation or media
  refresh and changes the website account to Reconnect required.
- Official Twitch and YouTube brand marks shared across connected-channel rows
  and the run-submission journey.
- Optional Discord identity linking using the minimal `identify` permission,
  with encrypted credentials and participant-controlled disconnect.
- Google-authorised YouTube channel linking using the read-only YouTube scope,
  stable Google and channel identities, encrypted credentials, ownership
  collision protection, reconnection and participant-controlled disconnect.
- Provider-selectable run evidence using connected Twitch or YouTube channels.
  Switching providers and refreshing recent media updates only the evidence
  controls, preserving the pasted run export and the rest of the submission
  form. Twitch supplies broadcasts and clips; YouTube supplies recent public or
  unlisted uploads and archived livestreams through the official Data API.
- A participant may explicitly select one owned, connected Twitch or YouTube
  account as their primary streaming channel. That provider-neutral selection
  supplies the linked provider icon in live ranking tables. Clearing,
  disconnecting or invalidating the selected account safely removes the icon.

Uploaded brand images live in deployment media storage rather than Git. A live
deployment must persist and back up that media directory alongside the database.

Approval now rebuilds sealed and active daily authority into run-owned
`RunDailyRecord` rows. Fixed scalar deltas live on the daily record, while
non-zero keyed deltas use sparse `RunDailyMetric` rows. Missing deltas are
interpreted as zero, and active-day partial provenance is retained.

Current cumulative observed statistics are normalized independently into one
typed `RunStatisticSummary` row per metric family and sparse
`RunStatisticMetric` dimension rows. This supports indexed filtering and graph
queries without reading projection JSON. Headline cumulative values come from
these current-state rows or an existing dedicated authority table. Daily charts
come from `RunDailyRecord` and `RunDailyMetric`; cumulative totals are never
reconstructed by summing daily deltas.

## Not Now

- Expanded analytical charts and detailed statistics beyond the launch views
- Full mod integration
- Participant notifications when an authorised reviewer records the final mod
  ruling. The submission, team voting and final-ruling administration journey
  is implemented.
- Expanded public weapon-kill, literature, and collectible presentation using
  the item catalogue. The implemented run export already supplies the underlying
  `weaponKills` and `literature` evidence; this is parked while launch-critical
  public pages are completed.

## Confirmed domain infrastructure

- The project owns `tgsrr.com`, purchased through Spaceship.com on 1 August
  2026. The Spaceship website is the current control surface for the domain's
  DNS records and related registrar settings.

## Hierarchical managed navigation

Pages now own canonical root or nested public addresses such as `/gallery/` and
`/media/gallery/`. Navigation placement is managed separately through ordered
Navigation Item records. An item may link to a Page or act as a non-clickable
heading, and may be nested to three visible levels. Each item has an enforced
audience of Everyone, Signed-out visitors, Signed-in participants or Staff.
Hiding a menu group by audience hides its nested branch, while code-managed
destinations retain their own stricter audience checks. Editorial managed Pages
use the same audience choices, enforced for both direct addresses and navigation
visibility. The public navigation bar
sits at the top of the page before the branded masthead. Desktop renders
dropdowns in a navigation bar that remains visible at the top while scrolling.
Mobile renders expandable submenus in a compact control bar that hides while
scrolling down and returns when scrolling up. Open navigation,
account, and notification panels keep the mobile bar visible. Guest Sign In
and Sign Up actions remain directly available beside the hamburger instead of
being hidden inside the expandable navigation. Code-controlled
routes remain reserved, and provisional `/pages/<slug>/` addresses permanently
redirect to a Page's canonical address. The admin tree uses visual drag-and-drop
insertion between items: vertical movement selects the position, while moving
right nests under the nearest preceding item and moving left moves the item
outward.

## Recommended next action

Complete and record the database-readiness review specified in
[FIRST_RELEASE_READINESS.md](FIRST_RELEASE_READINESS.md) before proposing changes.
Then use the findings to inform the separate disposable local acceptance
environment and approved-seed installation rehearsal, preserving current
development data. The RR 2 submission review/audit journey remains a
separate activation gate under [SUBMISSION_REVIEW_POLICY.md](SUBMISSION_REVIEW_POLICY.md).

Production deployment acceptance remains required, including persistent database
and media storage, independent web and worker supervision, secret validation,
health checks, backup, restore, restart, and rollback procedures.

The customized public presentation now has a checksum-validated, transactional,
idempotent export and import path through `deployment/site-presentation`. Use it
to transfer approved local editing work without moving users, participants,
runs, submissions, credentials, notifications, or operational state.

## Remaining work

### Before first community release

- Complete the database-readiness review after release controls; record findings
  before proposals and resolve evidenced launch blockers. Do not restructure
  unsettled RR 2 data or target a lower table count as a release condition.
- Verify the locally implemented server-side release gates on the accepted
  hosted candidate. Keep RR 2 off in production while the contract/statistics evolve.
- Complete installation/migration and approved seed-content cleanup. Rehearse
  clean staging installation; do not clone local or staging records into live.
- Close the source-audited blockers and acceptance gaps in FIRST_RELEASE_READINESS.md.
- Complete retention automation and the final privacy review.
- Run a production-shaped acceptance test across registration, account,
  Workshop requests/review, RR 1.0, Rules, Mods, and Exploits, plus restore/rollback.
- Test the full legacy import, claim, and participant-update journey with a
  representative export outside production. At initial deployment, both RR 1.0
  and RR 2 challenge-run datasets must be empty. Import real RR 1.0 results only
  after deployment/readiness checks and the agreed spreadsheet handover date.
- Replace any remaining development-only navigation or gallery records before
  launch.

### Before RR 2 activation

- Once the owner confirms the final mod/export contract, re-audit and complete
  the coordinated cleanup in PRODUCTION_DEPLOYMENT.md. Consolidate one supported
  contract and remove obsolete development compatibility without weakening
  integrity or approved tracked-checkpoint rollback protections. No mid-save bootstrap.
- Resolve the relevant RR 2 statistics/page decisions and complete submission
  review/audit acceptance, including automatic-approval safeguards.
- Scope any development-data reset separately. Rehearse a populated upgrade on
  hosted staging and preserve live accounts, Workshop requests, RR 1.0 records,
  credentials and pending reviews. Never replace the live database at activation.

### Approved later work

- Notify participants when an authorised reviewer publishes a final mod ruling.
- Add separately cached provider online status to the leaderboard.
- Add signed-in participant search.
- Build the planned Top Ten summary and signed-in Run History pages when their
  product requirements are agreed.

## Launch-critical operational safeguards

Local development uses the canonical environment-aware
`scripts/start_website_dev.ps1` launcher. It loads the repository's uncommitted
`.env`, starts and verifies the web server and independently running reference
worker, avoids duplicate processes, and reports the local and LAN addresses.
The Django management entry point rejects a bare `manage.py runserver` so local
startup cannot silently omit the environment or reference worker.
Production must receive secrets from its deployment environment, never from the
repository, and supervise its web and worker processes independently.

Startup validation must fail before accepting traffic when a configured Twitch
or Discord integration has a missing or malformed Fernet encryption key. The
deployment health check must also identify the running build and verify that
required integration configuration is present without revealing secret values.
Restart procedures must stop the complete previous process tree and confirm that
only one listener owns the intended port before announcing the site as ready.

Do not rotate `STREAMING_TOKEN_ENCRYPTION_KEY` without an explicit credential
migration. Existing encrypted provider tokens must remain decryptable across
deployments, restarts and rollbacks. A pre-deployment check should verify this
against stored credentials without printing decrypted tokens.

The repository now includes a strict `config.settings_production` boundary and
the non-secret environment contract in `.env.example`. Production startup
requires PostgreSQL, configured runtime state, Graph email, live Turnstile, avatar moderation, all
supported connected providers, and the complete Steam reference and
decompilation toolchain. The Windows profile uses database runtime state;
Redis is required only for the cache-backed production profile.
`/health/live/` identifies the running release, while
`/health/ready/` verifies the database, configured runtime state, persistent storage, and a
recent reference-worker heartbeat from that same release. The full audited
contract and remaining host-specific work live in
`docs/PRODUCTION_DEPLOYMENT.md`.

## Admin consistency, first step (13 September 2026)

- Rollback checkpoint: `c33e873` contains the shared list filters, Participant
  saved views and UI audit before the record-header work.
- Shared admin change-form header now leads with the record name and groups
  History/View on site alongside it. Run and submission banners use the same
  action sizing while retaining their metadata, statuses and local navigation.
- Record headers now use the unboxed list-title layout, with 28px pill actions
  on the right and metadata/statuses underneath. Footer actions remain 36px.
- Search toolbars share 46px height, 284px by 30px search fields and consistent
  positioning, including lists without filters.
- Checked all 41 registered admin list entries locally (34 expose toolbars),
  plus Participant, Page, Run and Submission detail headers. Browser screenshots
  confirmed the run and participant layouts; 48 regression tests passed.
- Workshop Mods now has shared/personal saved views, seeded by migration 0059.
  All three tabbed lists persist selection, filters and live drag ordering.
- Tab actions use an arrow menu and per-tab context menu; save dialogs have
  title/footer bars, separate Update/Save New actions and backdrop dismissal.
- Run metadata uses a toolbar-height strip with permission-aware participant
  links that preserve the originating run for Back navigation.
- Pre-commit verification: 51 relevant tests pass, migration drift and whitespace
  checks pass. Browser checks covered layout and menu/dialog actions; animated
  drag cursor behaviour still needs broader manual verification.

## Unified Rat Race 1.0 workspace (24 October 2026)

- Runs and reviews is the single 1.0 menu destination. Built-in saved tabs cover
  runs, active runs, update review, claim review and data imports; each retains
  the appropriate table and existing review actions.
- Personal and shared saved views support filters, search, sorting, per-user
  last-tab memory, drag reordering, hide/restore and reset. Shared edits require
  `registry.manage_shared_legacy_views`; imports remain superuser-only.
- Migration 0067 creates the view and preference tables and seeds shared tabs.
  Migration 0068 prioritises Claim review, then Update review, for default tab
  orders while retaining customised orders. First visits open Claim review.
  Apply migrations before deploying the workspace. Existing direct list and
  claim-review links remain supported.
- Content width and centring now compensate for both visible and absent
  scrollbars. Header backgrounds remain full width.
- System diagnostics use cards for release, worker, installed game build and
  catalogue counts/imports. Rat Race 2.0 includes pending mod reviews.
- Invalid stored approved exports show a warning on run pages instead of
  crashing; approval comparison is unavailable and stored records stay intact.


### PZWiki original-image route (2026-11-28)

- OSWALD verified ordinary File pages and their advertised original PNGs for all
  six supported artwork kinds: HTTP 200, image/png and PNG signature validated.
  The Special:Redirect shortcut was challenged.
- The importer now resolves div.fullImageLink#file links on normal File pages,
  accepting only HTTPS pzwiki.net /w/images/ originals. It retains filename
  caching, checksums, manual protection and PNG validation.
- Confirmed Cloudflare challenges stop reconciliation immediately without
  retrying every entry. No challenge cookies or browser impersonation are used.
- Deployed staging release 750b6b27. All 29 focused tests passed locally and
  on OSWALD. Artwork job 2 completed at 02:21 GMT on 2026-11-28.
- Imported 4,810 of 5,342 supported entries (90.0%); all 4,810 stored PNGs
  matched recorded hashes. No Cloudflare challenge occurred.
- Coverage remains unfinished for 532 entries: 327 placeholder keys requiring
  world artwork and 205 without supported icon keys, covering 531 items and
  one occupation. None has an exact preserved-artwork match. Retrying the
  same mapping cannot resolve these; next work is evidence-based artwork
  mapping for these entries, without guessing or replacing manual artwork.
- Approved catalogue review and preserved prebaseline artwork remain intact.
  Staging construction mode stays on and intake stays off. Live remains
  untouched on 6582cc4.


### Missing icon-key audit (2026-11-28)

- The 205 missing-key entries were traced against installed build 26486631.
  198 are hidden character clothing overlays: 74 zombie damage, 60 wounds,
  34 worn bandages, 27 makeup and 3 stubble entries. Their clothing/material
  textures are not inventory icons. Keep their catalogue identities and
  report this source distinction explicitly; do not invent inventory images.
- The remaining occupation is base:unemployed (displayed as Custom Occupation).
  Its game definition has no IconPathName, but the existing website-owned
  Profession_custom.png provides its approved artwork. The earlier report
  incorrectly treated the missing game key as missing website artwork.
- Six jawless wall skulls have exact WorldObjectSprite references:
  Bull, Sheep and Pig use constructedobjects_signs_01_48; Cow uses _56;
  DeerStag uses _64; DeerDoe uses _72. Shared sprites reflect the game source.
  Their PZWiki articles did not establish the same wall artwork.
- Artwork reconciliation now accepts the reviewed install root and extracts
  these missing-key moveable sprites from Tiles2x.pack, preserving original
  crop offsets and recording game provenance, sprite key and SHA-256.
  Wiki/manual presentation stays protected. The 327 default-icon entries
  remain outside this change.
- 32 focused tests pass, including a synthetic PZPK extraction, repeated-run
  idempotence, missing-file repair, manual/wiki protection and classification.
- Deployed immutable staging release 8a152979 after all 32 tests also passed
  on OSWALD. New artwork job 3 used missing-only reconciliation and made zero
  network requests. It recovered six exact wall-skull icons; all six files
  match extracted sprite hashes. All 4,810 existing PZWiki images are unchanged.
- All 205 missing-key cases are accounted for: six recovered images, 198 hidden
  overlays without inventory icons, and one iconless occupation. The report
  retains those 199 explicit explanations; it does not claim they gained icons.
  The separate 327 placeholder entries still need world-artwork work.
- Job 2 remains preserved. Staging construction mode and disabled intake remain
  in place, admin login returns HTTP 200, and live remains on 6582cc4.


### Existing custom icon and placeholder objects (2026-11-28)

- Corrected the missing occupation artwork claim: Profession_custom.png is the
  existing approved briefcase/prohibition image, already used by public runs.
  Reconciliation installs this exact file as a protected manual catalogue
  asset and excludes the occupation from unavailable artwork.
- The 327 default-icon entries are all moveables: 310 Furniture, 11 Gardening,
  four Material, one Tool and one Camping. They include chairs, paintings,
  ore chunks, workstations and a hide tent. 326 specify WorldObjectSprite;
  Base.Moveable is the generic template with no specific object sprite.
- Extended exact sprite extraction to default-icon moveables, with
  Tiles2x.floor.pack as an additional source. Do not infer names or replace
  approved wiki/manual artwork. Local source audit resolves 320 of 327.
- Six explicit references were absent from every installed texture pack:
  Hematite, HematiteLarge, Malachite, MalachiteLarge, Mov_WhiteHalfCounter and
  Mov_IndustrialDishwasher. These and generic Base.Moveable remain unresolved.
  Staging verification completed on release 14f7bb46: 320 placeholder images
  recovered, approved Custom Occupation icon installed, all 4,810 wiki images
  and six skull images unchanged. Both recovery jobs made zero network requests.
- The first run recovered 319 sprites. A regression fix permits the hyphen in
  signs_one-off_07_85 (Out of Gas sign), recovering the remaining exact sprite.
  All 33 focused tests passed on OSWALD. Prior job records remain intact.
- Current report has 205 explained entries: 198 character overlays and seven
  unresolved objects (six absent sprite references and the generic template).
  This supersedes the earlier report of missing Custom Occupation artwork.
  Staging construction stays on, intake stays off, and live remains untouched
  on 6582cc4. Both staging shutdown logs were sealed and hash-verified.

## Local ranking navigation retirement (10 December 2026)

- Legacy leaderboard and Hall of Fame URLs permanently redirect to their edition's mode rankings and appropriate tab. The standalone managed pages are unpublished locally and in the deployment presentation package; their ranking blocks remain as configuration for the combined boards.
- Deployment presentation links and manifest checksums updated. No hosted deployment performed.
- Breadcrumbs now include Home, edition, mode, participant and survivor as applicable. Validated board context travels through profile/run links; direct visits default to a valid board, with run mode inferred when available.
- All 14 ranking tests passed, including unpublished configuration and redirect coverage. Browser verified RR1 parent, old leaderboard redirect, and RR2 board/profile/run hierarchy. Public-run suite retains an unrelated outdated 'No longer effective' expectation.

## Local browse return actions (11 December 2026)

- Profile return actions follow the originating board or dashboard. Run return actions distinguish direct board links from profile links; dashboard origin survives a profile/run round trip. Destinations are constructed from validated board keys and fixed routes.
- Shared return action uses an SVG chevron, consistent gap and left-aligned content. Character-sheet breadcrumb matches the profile content inset.
- All 15 ranking tests pass; browser verified board/profile/run destinations. Local only, no staging or live deployment.

## Local board state and action edges (11 December 2026)

- Ranking boards remember selected tab, sort column/direction, page size and each tab's page in session storage, scoped by board URL. Explicit tab hashes take precedence. Pagination clamps to the available pages if results change; unavailable storage leaves controls usable.
- Profile and run header action borders align with the cards below (1rem outer inset), preserving the overview text inset. Browser measured matching button/card right edges and verified Hall of Fame, Kills descending and 50 entries after a profile round trip. Current real board has one row, so multi-page return was not exercised in-browser. JavaScript syntax checks passed. Local only.

## Local optional exploration presentation (11 December 2026)

- Run sheet now groups Towns and Landmarks under Exploration / Optional Exploration, with visited counts, instant accessible tabs and remembered selection. Existing landmark map links and visit data retained.
- Dashboard/profile and run progress replace optional Landmarks with an Expeditions placeholder labelled Not yet available. No invented completion values, scoring or gameplay changes. Outposts and Expeditions remain adjacent.
- Recorded totals header now rounds only its top corners. Browser verified 6/12 towns, all 21 landmark rows, tab switching and reload persistence, placeholder and square lower header corners. Local only.

## Consolidated local acceptance (11 December 2026)

- 38 focused ranking, public-run and presentation-package tests pass. Updated obsolete Back labels, town-count copy and removed-trait heading expectations; lost-trait state remains asserted.
- Existing fictional ranking preview now also supports DEBUG local development, restricted to active superusers. Regression coverage confirms it remains unavailable to ordinary users and production configurations. No database sample rows were inserted.
- Browser verified Hall of Fame, Kills ascending, 10 entries and page 3 (21-27 of 27) survive leaving and reopening the sample board. Previous/next boundaries correct. Returning to actual one-row data clamps the page to 1.
- Actual board -> profile -> run -> profile -> board navigation passed, preserving the selected board tab. Profile/run expedition placeholders render without invented progress.
- Responsive checks at normal desktop and viewport overrides 700, 600 and 390 pixels: no document overflow; narrow board table remains scrollable; exploration resolves to three, two and one columns. Final odd landmark spans both columns in the two-column layout. Viewport override reset.
- Sample rows have no real profile links, so multi-page persistence was checked via navigation away and reopening the sample URL; the actual linked round trip was checked separately with the real run.
- Live and staging unchanged. No commit or deployment performed.

- 11 December follow-up: restored the profile/run Back action to the standard header inset, matching other site buttons inside their containers. This supersedes the card-edge alignment above. Compact Back copy and caret sizing/optical alignment are retained. Local only.

## Website staging checkpoint (11 December 2026)

- User approved committing the local website refinements and deploying to OSWALD staging only. Live must remain unchanged.
- Includes browse-aware Back actions, board state retention, retired ranking redirects, exploration tabs/map cells, expedition placeholders, review SVGs and self-review protections.
- Challenge dropdown groups RR2 Rules/Exploits and RR1 Discord. Account follows desktop hover behaviour with touch and keyboard toggles retained. Submit and Settings use shared Back controls.
- 88 focused ranking, public-run, submission-policy and presentation-package tests pass. Mod work and its version-specific event-evidence test adjustment are excluded from this checkpoint.

## Health artwork sync repair (11 December 2026)

- Normal artwork worker now imports health-body textures from the approved catalogue review game installation before wiki/world artwork reconciliation, including missing-only runs.
- Health import verifies all 38 assets exist in storage; missing source packs or incomplete textures fail the job visibly. Existing valid files and manual artwork remain protected.
- 26 focused injury-body and catalogue-review tests pass, including repeat import, missing-file repair and worker failure reporting. User authorized staging rollout and sync; live remains unchanged.

## Combined community statistics (local, 11 December 2026)

- Banner aggregates enabled editions independently: RR2 official approved runs and RR1 approved current results, falling back to approved personal best only when no current result exists. Unclaimed RR1 records count too; submissions and best/current snapshots are never summed twice.
- RR1 contributes kills, survival days, outposts and known lifecycle counts. RR1 represents imported/current records, not a complete historical survivor ledger. Real play hours remain RR2-only, labelled when combined and hidden for RR1-only display.
- 19 community-statistics and release-control tests pass. Local only, not committed or deployed.

## RR2 progress weights (local, 11 December 2026)

- Approved RR2 weights: kills 40%, skills 25%, outposts 20%, expeditions 15%. Ranking calculation and explanations updated; RR1 calculation and tooltip unchanged.
- Missing categories do not redistribute their weight. Expedition contribution is reserved at zero until authoritative expedition progress is implemented in the public-run context; the scoring function accepts its ratio. Expedition gameplay/data integration remains unfinished.
- 16 ranking tests pass, including expedition-only 15%, all categories 100%, and three complete categories without expeditions 85%. Local only.

## RR1 local visibility import (11 December 2026)

- Current Google workbook has one tab, Rat Race S1; historical gid 1891335124 exports successfully, while the former Active Runs Only gid 1499062142 fails.
- User requested both Leaderboard and Hall of Fame. Used the current sheet for both inputs via the existing import command: 222 source rows each, 217 merged racers, five repeated-name rows reduced to the strongest result. All 217 are active under these input semantics; the sheet itself does not distinguish current lifecycle.
- Local SQLite backup retained under outputs/rr1-local-import-20261211/before-import.sqlite3. Every approved current/best result verified against the preview; local rankings returned HTTP 200 and rendered ShivasBR. No staging or live changes.

## Corrected RR1 local reimport (11 December 2026)

- Supersedes the single-tab import above. User restored Active Runs Only and Historical Leaderboard, then requested a local RR1 wipe and reimport.
- Downloaded both restored tabs and XLSX into outputs/rr1-local-reimport-20261211. Active rows 1-21 include all 17 runs; excluded blank row 22 and farewell footer rows 23-24. Historical CSV has 217 source records; five duplicate-name rows collapse under the established importer.
- Backed up local SQLite before clearing one local RR1 claim and replacing imported records transactionally. Result: 214 merged racers, 17 active, 197 inactive. Hall of Fame includes best results from either source, as designed.
- Verified every current/best value against the preview and confirmed RR2 records unchanged. Local rankings HTTP 200; Rats in the Race is now 18 (17 RR1 plus one RR2). Staging and live unchanged.

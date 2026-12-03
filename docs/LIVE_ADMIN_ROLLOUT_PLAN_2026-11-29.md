# Admin-first live preflight and rollout plan

## Staging Mods search focus and cutover monitoring, 3 December 2026

Staging `884b5b8` handles Search and Enter through the results-only update.
The input, caret, Search button and other filter controls retain focus.
Chrome verified repeated Enter, Search, filters and history at desktop,
390 and 320 px. All 31 focused tests and the JS syntax check passed.
Checkpoint `backup-20261203T112304Z-c37d3382` verified. The cutover stopped
only scoped staging processes after a cooperative timeout. No migrations
applied. Live and all release controls were preserved.

The public staging probe recorded 54 consecutive 502 samples on each of
four paths during the current cutover, with the first healthy sample on
the new build at 11:23:41 GMT. See the production deployment contract
for the proposed staging-only proxy handoff and acceptance checks.

## Staging Mods search icon, 3 December 2026

Staging `8a6f1a6` replaces the visible search label with an inset
magnifying glass. The accessible name remains Search mods. Chrome checked
icon centring, keyboard focus and toolbar fit at 2300, 390 and 320 px.
Both focused tests passed. Checkpoint `backup-20261203T111748Z-c2bb2c8c`
verified. No migrations applied, release controls matched baseline and
live remained on `14442b3`.

## Staging integrated Mod rulings toolbar, 3 December 2026

Staging `8cae98d` puts the search and filters directly below the Mod rulings
header and its divider. Immediate requests update the count, view links and
results while keeping the toolbar and focus in place. Chrome verified the
deployed layout and tested keyboard filtering, the dropdown, and Back/Forward
with server-rendered fixtures at desktop and mobile widths down to 320 px.
All 31 tests passed. Checkpoint `backup-20261203T111408Z-f94d9538` verified.
No migrations applied. Staging was ready with one web and worker. Gates and
previews were preserved, and live remained on `14442b3`.

## Staging Mods outer panel, 3 December 2026

Staging `da7cd1f` uses the dashboard's bordered outer panel and 16 px
body inset. Header padding and actions remain in place. More Info stays
with eligibility guidance. Chrome compared both staged views to the
dashboard at 2300, 390 and 320 px, including dropdown and popover fit.
All 31 tests passed. Checkpoint `backup-20261203T105008Z-26f29f7c`
verified. Only scoped staging processes were stopped after a cooperative
timeout. No migrations applied. Gates and previews were preserved, and
live stayed healthy on `14442b3`.

## Staging immediate Mods filters, 3 December 2026

Staging `8000105` applies ruling, category and Clear categories changes
using the existing server filters. The form stays in place and keeps
focus and the open dropdown. The URL retains search, filters and view.
Chrome checks with server-rendered fixtures at 1440, 390 and 320 px
covered rapid multi-selection, empty results, clearing, keyboard Space,
updated popovers and Back/Forward navigation. All 31 tests passed.
Checkpoint `backup-20261203T104318Z-eee6c646` passed verification.
Only scoped staging processes were stopped after a cooperative timeout.
No migrations applied. Both environments stayed healthy and gates
matched baseline. Live remained on `14442b3`.

## Staging compact mobile catalogue, 3 December 2026

Staging `95fab02` uses compact rows in Required, Recommended and Mod
rulings at 680 px and below. The view switch is hidden on mobile. Items
retain the 32 px preview, title, Mod IDs, anchored info and centred status.
Chrome checked populated rows at 320 and 390 px and both sides of the
breakpoint. The selected desktop view returned on resizing back to 1440 px.
All 11 checks passed. Backup `backup-20261203T103733Z-096fae01` verified.
Staging returned readiness 200 with one web and worker. Gates and previews
matched baseline. Live remained on `14442b3`.

## Staging catalogue visibility and consistent mod rows, 3 December 2026

Staging `757f72c` includes public visibility fix `6ac2322` and picker
fix `2ce651e`. Only decided exact-pair rulings enter public groups, search
results, or category facets. Undecided variants remain unapproved for RR2.
Better Containers' existing Allowed `EURY_CONTAINERS` record was preserved.
Both page modes show that ID. Steam lookup confirmed `REORDER_CONTAINERS`
is the sole eligible ID, and the picker shows it selected with the Allowed
sibling disabled. Missing declarations and fully reviewed items explain
why Submit is disabled. The exact cause of the earlier ID-less browser
display was unverified.

Ordinary Illustrated rulings now use the same preview, title, Mod ID,
category and metrics layout as Required. Rationale is in the themed
anchored popover. Compact List retains its small preview and status with
rationale in the same popover. The actual staging catalogue and a
populated Recommended fixture were verified in Chrome to 320 px, including
the opened popover. The picker was checked at 1440, 390 and 320 px with
single, multiple, blocked and missing-declaration cases. No new review was
submitted. All 31 focused tests and the JavaScript syntax check passed.

Final rollback checkpoint `backup-20261203T025632Z-889b386c` verified.
No migrations applied. Staging readiness returned 200 with one web and
worker. Public gates and all previews matched baseline. Live remained
on `14442b3` with unchanged processes and settings.

## Staging Mod ID picker styling, 3 December 2026

Staging `bd1bb10` groups Mod IDs in a themed, labelled panel with full-row
checkbox targets and a compact Select all / Clear selection action. One
available declared ID still auto-selects when it is the only declaration.
Selections survive ordinary form errors while still eligible against Steam.

All 30 focused tests and the JavaScript syntax check passed. Chrome checked
the deployed modal using the staging lookup response at 1440, 390 and 320 px,
including long IDs, selection and clearing, single-ID behavior and error
recovery. No review was submitted. Checkpoint
`backup-20261203T024728Z-c71d12fb` verified. The cutover stopped only scoped
staging processes after a cooperative timeout. No migrations applied.
Staging had one ready web and worker, public gates and previews matched
baseline, and live remained on `14442b3`.

## Staging Mods layout repair and Better Containers reset, 3 December 2026

Staging runs `d0c55c5`. The global full-width button set the old info
control's width and squeezed the linked title. The shared standard info icon
now has a compact hit area, and its themed popover opens next to the icon
and stays inside the viewport. Mod IDs have approximately 7 px of space
before the category tags. Categories has a styled trigger and dropdown,
keyboard focus, and a Clear categories control. Steam description cleanup
applies to previously cached text as well as new metadata.

Removed the explicitly authorized Better Containers staging item
(`3586216562`). The exact deletion was one WorkshopMod row and zero votes.
Other Workshop rows were unchanged. Preview lookup found
`REORDER_CONTAINERS` and `EURY_CONTAINERS` with no existing review,
confirming availability for a fresh request without making one. The
pre-removal checkpoint `backup-20261203T023354Z-7546ddd2` verified.

All 11 focused tests and the JavaScript syntax check passed. The full
authenticated Illustrated and List pages and a nonempty Recommended
and List fixture were checked at 2300, 390 and 320 px. Screenshots and
browser checks verified normal title wrapping, spacing, themed popovers,
Close, Escape, outside dismissal, and category selection by mouse and
keyboard. Final checkpoint `backup-20261203T024315Z-5d2fbe09` verified.
No migrations applied. Readiness returned 200 with one web and one worker.
Release controls and previews were preserved, and live stayed on `14442b3`.

## Staging per-Mod-ID reviews and RR2 export checks, 3 December 2026

Staging runs `fb3cf1d960d131dc1d32702b3edfd03d9a8c27f5` with
`registry.0004_workshop_mod_variants`. It preserves old ruling records and
maps only the known official pair `3554864233` / `TGSRR`. The original
Better Containers decision and rationale were preserved. Its separate
variants still need review. Steam returned both declared example IDs,
`REORDER_CONTAINERS` and `EURY_CONTAINERS`, through the deployed parser.

New requests use a fresh Steam declaration and explicit per-ID selection
where needed. The catalogue groups IDs by Workshop item and verdict. List,
Required and Recommended use right-aligned status and click-to-open ruling
information. Browser fixtures at 1440, 390 and 320 px verified mixed
verdict rows, pinned badge alignment, sizing, Select all, and Escape
dismissal. Staging Mods and the admin record rendered in superuser preview.
No real submissions were created.

RR2 routing checks current exact rulings and the required pair against
approved-flow exports. Mod findings can stop automatic approval and remain
reviewable by a moderator under existing restrictions. There is no RR1
requirement. Steam subscriber and participant usage totals describe the
Workshop item and may appear on more than one of its verdict rows.

All 163 focused tests and JavaScript syntax passed. Readiness returned 200
with one web and one worker. The cooperative shutdown timed out and only
verified staging processes were stopped. Rollback checkpoint
`backup-20261203T022821Z-c1d0a39e` passed verification. Anonymous Mods,
Workshop lookup and run submission were behind construction. Anonymous
Workshop POST returned 503. All release controls and previews matched
baseline, and live remained healthy on `14442b3` with unchanged processes
and configuration.

## Staging compact Mods preview icons, 3 December 2026

Staging `b16c92d` adds a 32 px square contained preview to List rows
alongside the linked title and ruling. Three focused tests passed. Chrome
verified icon and badge centring at 1440, 390 and 320 px. Staging readiness
returned 200 with one web and one worker. Checkpoint
`backup-20261203T021153Z-05004bf0` verified. Only scoped staging processes
were stopped after a cooperative shutdown timeout. No migrations applied.
Release controls and previews were preserved. Live remained on `14442b3`.

## Staging text-only Mods List view, 3 December 2026

Staging build `0654e4e` renders List results with a linked title and centred
right-aligned ruling. Illustrated and the pinned sections retain their
details. Steam Workshop details have no structured internal Project
Zomboid mod ID, so List omits that field. The numeric Workshop ID remains
available for search. The view toggle is visible on narrow screens and
keeps filters. Three focused checks passed. Chrome verified long-title
wrapping, badge alignment and keyboard focus at 1440, 390 and 320 px.

Readiness returned 200 with one web and one worker. No migrations applied.
Checkpoint `backup-20261203T020716Z-04167835` passed verification. Release
controls and previews were preserved. Live remained on `14442b3`.

## Staging Mods ruling badge alignment, 3 December 2026

Staging build `7d8195d` places Allowed and Disallowed badges in a third
column, right-aligned and vertically centred. Required retains its label
with the title. Three focused checks and Chrome geometry checks at 1440 px
and 390 px passed. Readiness returned 200 with one web and one worker.
Checkpoint `backup-20261203T011943Z-a3f394b5` verified. The cutover stopped
only scoped staging processes after a cooperative shutdown timeout. Release
controls and previews were preserved. Live remained on `14442b3`.

## Staging Mods thumbnail refinement, 3 December 2026

Staging runs `fbae49f8c791c8a3f2797ddc59ed12b62288ebed`. Chrome checks of
staging-rendered HTML measured a centred 96 px square with 16 px inset at
1440 px, a 68 px square with 12 px inset at 390 px, and centred compact
thumbnails of about 58 px. Images retained contain fitting. All three
focused checks passed. Metadata and category selection remained available.

The first staging cutover returned to the previous build when a process
exited during shutdown. The retry completed with verified checkpoint
`backup-20261203T005900Z-a7e20a81`, no migrations, and readiness 200 with one
web and one worker. Existing switches and previews were preserved. Live
remained ready on `14442b3` with unchanged process IDs and settings.

## Staging Steam-backed Mods catalogue, 3 December 2026

Staging runs `baa68a19da879106e32e1fc784f8ac2eab58aa1d` with
`registry.0003_workshop_catalogue_cache`, retaining the signup recovery fix.
Required and optional Recommended mods stay above search. Categories use
OR matching and combine with search and ruling. Illustrated and List keep
the active filters. Workshop links and ID searches still resolve.

The staging worker checks hourly, requests up to 50 due items at a time
from Steam GetPublishedFileDetails and limits each item's attempts to once
per 24 hours. It keeps the last good data on failures and distinguishes
missing subscriber counts from zero. The official mod cached Hardmode
and 3,270 subscribers at 00:40:15 GMT. Build 42 was excluded from categories.
Usage reads verified participants' latest approved snapshots on active
official runs and deduplicates across their runs. Staging lacked reliable
usage evidence, so usage remains unavailable. The bounded scan also leaves
usage unavailable if it finds incomplete snapshots or exceeds 500 eligible
runs. Periodic refresh is staging-only in this build.

All 24 focused tests and the JavaScript syntax check passed. An additional
worker shutdown test also failed on the preceding staging build because its
test case disallows database access. Staging preview returned 200 for Mods
and anonymous access returned construction 503. Chrome checks of the staging
render at 1440 px and 390 px verified square, contained previews and category
selection without overflow. Staging readiness returned 200 with one web and
worker. Checkpoint `backup-20261203T003929Z-a56ca693` passed verification.
Release controls and previews matched baseline. Live stayed healthy on
`14442b3` with its previous process IDs and configuration.

## Staging signup verification recovery, 3 December 2026

Staging runs `d7fa987b1b48ca3c81fe4ae5e57084bde4a7439a`. Expected
verification-mail failures leave signup pending and inactive, with a clear
message and a resend link. Resend stays rate limited, uses generic copy
for known and unknown addresses and logs mail errors without delivery details.
All 15 isolated checks passed, including normal signup, failed delivery,
successful recovery and a failed resend without account disclosure. The
previously reproduced staging reset allowlist assertion is tracked in the
audit below. No external mail was sent and no real accounts were created.

Staging readiness returned 200 with one web and worker. No migrations applied.
Checkpoint `backup-20261203T002527Z-fe25a9e5` passed verification. The
cooperative shutdown timed out and only verified staging processes were
stopped. Construction and all settings and previews were preserved. Anonymous
signup GET and POST returned 503 on both hosts. Live remained healthy on
`14442b3` with its original process IDs and provider configuration.

## Registration readiness audit, 2 December 2026

Live `14442b3` reported ready, with construction on and public registration,
Workshop intake, RR1 intake, Rules, RR2 and YouTube connect off. Anonymous
signup GET and POST returned 503, as did signup validation, sign-in, resend,
verification and password-reset GET. Live Construction and Registration admin
previews were already enabled. The audit changed no settings, users or data.
Registration is independent of intake, RR2 and YouTube. Anonymous onboarding
on the current public host also requires the construction gate to be lifted
under separate authorization. The owner deferred the RR1 handover until
people register.

The isolated suite passed 74 of 75 targeted checks, including signup, age
eligibility, verification expiry and invalid links, active-account sign-in,
resend, one-use password reset, throttling, the gates and the mocked Graph
adapter. The staging-only reset allowlist test expected a delivery warning,
but the form blocks the address before delivery. It failed on the prior
build too. The broader 143-test run had three additional failures. The
operator identity and YouTube picker assertions also failed on the prior
build. The admin dashboard assertion still expects the old flat menu context.
Two additional isolated checks passed. An expired reset token returned 400
without changing the password. Simulated verification delivery failure returned
500 after saving an inactive pending account, and resend recovered it. Make the
verification delivery failure path recoverable before opening.

Effective encrypted Graph and Turnstile records passed offline inspection.
Production runs the Graph backend with the expected sender and reply-to.
Verification links expire after 24 hours and reset links after one hour.
Earlier live evidence confirms Turnstile Siteverify and two Graph test messages.
One arrived in the inbox and Hotmail placed the other in Junk before manual
safe-listing. Case `01M8H67433KDT0E7DWGKYYEKH1` remains the recorded inbox
placement follow-up. Current inbox placement, a current production account
mail round trip and edge sign-in throttling were not verified. The audit
sent no mail and made no provider requests.

## Live admin navigation and group headings, 2 December 2026

OSWALD promoted staging-reviewed `14442b3910de3dd8b8bb216c9724468c6630a802`
from live `24dfd19`. The canonical branch matched staging receipt
`7036c3d`. All 16 focused tests and the JavaScript syntax check passed.
No migrations were pending. Coordinated rollback checkpoint
`backup-20261202T224722Z-d1d9f2b0` passed all 5,160 manifest checks.

Live returned readiness 200 with one web and one worker. The authenticated
admin rendered the revised section order, group headings and active links in
both menus. The versioned stylesheet returned 200. Permission-filtered
groups were covered by the focused tests. Anonymous Mods still returned
construction 503. Live flags, previews, provider and connection records,
owner and Workshop records matched baseline. Staging stayed healthy on
`14442b3` with its original process IDs.

## Staging admin menu group headings, 2 December 2026

Staging runs `14442b3910de3dd8b8bb216c9724468c6630a802`. Game data's
group headings use the admin theme accent, muted background and a divider
in the drawer and compact dropdown. Chrome checks of the staging render
at 1440 px and 390 px confirmed distinct 24 px headings, consistent order,
active sections and drawer fit. The versioned admin stylesheet returned 200.

Nine focused tests and the JavaScript syntax check passed. The deployment
drained staging cleanly and verified checkpoint
`backup-20261202T161309Z-d2466147`. No migrations applied. Staging readiness
returned 200 with one web and one worker. Flags, previews, providers and
connections matched baseline. Live remained on `24dfd19` with the same
process IDs, settings, providers and connections.

## Staging admin navigation regrouping, 2 December 2026

Staging runs `fa4404c788202cdcbff2ab10379bd6da9706c53e`. The drawer and
compact icon bar share the revised section order, links and active section.
Game data shows three subgroups and omits headings when the account has no
accessible links in that group. Existing admin routes and permissions apply.

All 16 focused tests and the JavaScript syntax check passed. The staging
admin and its versioned stylesheet returned 200. Chrome fixtures rendered
from staging verified matching order and active section, desktop dropdown
placement at 1440 px, and the working drawer at 390 px after the existing
small-screen prompt. No migrations applied. Readiness returned 200 with
one web and worker. Checkpoint `backup-20261202T153203Z-4506bc22` passed
verification. The cooperative shutdown timed out and only verified
staging processes were stopped. Gates, previews and provider and connection
records matched baseline. Live `24dfd19` and its process IDs stayed unchanged.

## Live stock headers and Rules release control, 2 December 2026

OSWALD promoted reviewed staging application
`24dfd19dba45b6d778d4d291f42bea8859c4e5f4` (staging receipt `311a3ed`)
from live `1528835`. All 141 focused regression tests passed. Only
`administration.0006_releaseconfiguration_rules` and
`pages.0002_rules_release` applied. The coordinated live checkpoint
`backup-20261202T143619Z-f43d6efa` passed verification of 5,160 entries.

Live HTTP readiness returned 200 with one web and one worker. The release
admin rendered Rules immediately after Workshop submissions. Both new Rules
switches are off. Existing controls, previews, provider and connection
records, superusers and Workshop records matched the baseline. Construction
returned 200 at the anonymous homepage and 503 on all nine sampled gated
routes. The existing construction preview verified 404 and closed 403
headers, dashboard, profile, settings, Mods and both Rat Race 1.0 ranking
headers. Closed Rules, Exploits and Rat Race 2.0 content was covered by
staging and regression tests. The live stylesheet returned 200. Staging
kept its build and process IDs.

The initial cutover attempt returned to the previous build before backup
or migration after shutdown encountered an unrelated Windows process.
The retry restricted termination to verified Rat Race processes and
completed successfully.

## Staging error page headers, 2 December 2026

Staging runs `24dfd19dba45b6d778d4d291f42bea8859c4e5f4`. The missing
page and closed feature responses share the stock header and Return to home
action. Authenticated staging renders returned 404 for `/blah/` and 403 for
`/rules/`, with the current Rules release message. Anonymous requests to
both returned construction 503. The versioned stylesheet returned 200.
Chrome fixtures from the staging renders matched dashboard gutters, placed
the action top right at 1440 px and stacked it without overflow at 390 px.

All 14 focused tests passed. No migrations applied. Staging readiness returned
200 with one web and one worker after verified residual staging processes were
stopped following a cooperative shutdown timeout. Checkpoint
`backup-20261202T142442Z-369dcda6` passed the staging verifier. Construction
stayed on and Rules public and preview stayed off through the cutover. Other
release switches, previews and provider and connection records were preserved.
Live remained ready on `1528835` with the same process IDs and configuration.

## Staging Rules release control, 2 December 2026

Staging runs `013f8d26d0857ed77ed7bf8c85541d41489b76ee` with
`administration.0006_releaseconfiguration_rules` and `pages.0002_rules_release`.
Rules appears immediately after Workshop submissions and governs `/rules/`,
`/exploits/` and their navigation. Both new switches default off. An audited
staging-only change enabled Rules admin preview for review. Public Rules and
RR2 remain off, construction remains on, and existing switches were preserved.

Both routes returned 503 anonymously and 200 with staging superuser preview.
The preview showed both navigation links and the release admin rendered the
new row in the expected order. The focused suite passed 37 tests, including
Rules enabled independently of RR2. The staging web and worker were ready,
and the verifier accepted checkpoint `backup-20261202T141630Z-06a237cf`.
Live stayed on `1528835` and remained ready.

## Staging Rules and Exploits layout, 2 December 2026

OSWALD deployed `c6b17aabe59258c91a65a4953dcfa4f51c4a204f` to staging.
Both pages use the stock header and full-width tab panel. The managed Rules
intro retains its stored text. The Exploits route continues to use published
rulings. Four focused tests passed, and Chrome fixtures at 1440 px and 390 px
confirmed matching gutters, no overflow and functioning tab switching.
Authenticated staging renders and the stylesheet returned HTTP 200.

Both managed records are published and have visible navigation entries in
live and staging. Rules uses its managed page's RR2 requirement. Exploits uses
the RR2 route gate. Neither has a dedicated release switch. Anonymous requests
returned construction HTTP 503 on both environments. The live superuser with
Construction preview received Rules 404 and Exploits 403 because RR2 preview
was off. Staging's existing RR2 preview returned 200 for both. No gate changed.

Staging readiness passed with one web and one worker. No migrations applied.
After a cooperative shutdown timeout, only verified residual staging processes
were stopped. Backup `backup-20261202T140624Z-f0b67a1a` passed 5,161 checks.
Live build, processes and settings were unchanged.

## Staging Mods actions and required artwork, 2 December 2026

OSWALD deployed `546471905ec714deda29e76cc3d741efb95d43e7` to staging. Submit
for review, More Info and Search use the dashboard action style with their
existing button types and handlers. At 1440 px and 390 px, Chrome fixtures
measured 44 px height, matching padding, font and radius. Header alignment
and mobile containment passed. Authenticated renders confirmed the deployed
markup and the versioned stylesheet returned HTTP 200.

The existing required Workshop record `3554864233` had a blank preview.
OSWALD saved only Steam's preview URL. It returned HTTP 200 as a valid 256 ×
256 PNG, and the authenticated pinned card rendered the expected image.
Staging readiness passed with one web and one worker. No migrations applied.
The cooperative drain timed out, and only the verified residual staging tree
was stopped. Checkpoint `backup-20261202T135735Z-e4b71324` passed 5,161 checks.
Release controls and previews were preserved. Live remained unchanged.

## Staging Mods page width, 2 December 2026

OSWALD deployed `a39da348d0b968d840e6d1a525ed0a6bf16d31d7` to staging.
The Mods content now uses the same parent width and responsive gutters as the
other stock pages. At 1440 px and 390 px, Chrome fixtures measured the same
outer edges as Dashboard for the Mods header, guidance, search, required card
and rulings. Actions retained their desktop top-right alignment and stacked
without overflow on mobile. The deployed stylesheet returned HTTP 200.

Staging returned readiness HTTP 200 with one web and one worker. No migrations
applied. Only the verified residual staging tree was stopped after the
cooperative drain timed out. Checkpoint `backup-20261202T135013Z-8ed2b671`
passed all 5,161 checks. Staging controls, previews and connections matched the
baseline. Live build, process IDs and settings were unchanged.

## Staging header corrections and ranking pages, 2 December 2026

OSWALD deployed `4306b5e512244b659633bd41ce069315307e1735` to staging. Chrome
fixtures confirmed that dashboard, profile, settings and Mods actions align to
the top-right content edge at 1440 px and stack without overflow at 390 px.
Read-only authenticated staging requests returned HTTP 200 for both editions'
Leaderboards and Halls of Fame. Each rendered the shared breadcrumb, configured
title and description, and the weighting row where configured. The existing
RR2 admin preview provided access while public RR2 remained off.

The versioned stylesheet and readiness returned HTTP 200. No migrations
applied. The cooperative stop timed out, and only the verified residual staging
tree was stopped before capturing `backup-20261202T134528Z-c9262899`, which
passed all 5,161 checks. Existing staging and live previews, provider records
and connections matched their respective baselines. Live build and process IDs
were unchanged. Owner visual review remains pending.

## Staging stock-page headers, 2 December 2026

OSWALD deployed `7ec3ca4f04e3eafaa0f8958ae45188a76c142339` to staging.
Authenticated renders of Dashboard, participant profile, Account settings,
Mods and the Rat Race 1.0 Leaderboard each returned HTTP 200 with the shared
header and breadcrumbs. The versioned stylesheet returned HTTP 200. Chrome
fixtures at 1440 px and 390 px verified matching heading typography, header
containment and stacked mobile actions. These browser checks used synthetic
data. Owner visual review of the deployed pages is pending.

All 36 targeted tests passed. The broader release-control run exposed an
outdated health expectation for the YouTube flag, reproduced on the previous
build. No migrations applied. Staging readiness returned HTTP 200 with one
web and one worker. Existing settings, providers and connections matched the
baseline. Live build, process IDs and settings were unchanged. Checkpoint
`backup-20261202T133751Z-8f19fbe9` passed all 5,161 manifest checks.

## Live Steam branch discovery, 1 December 2026

After owner review, OSWALD promoted `1528835c817931f1def8fbfdc11b6f661b58136d`
from `668389ec` and applied only `operations.0005`. Readiness returned HTTP
200 with one web and one worker. The authenticated admin branch form rendered
the separate refresh and install actions. The source and reference job records,
owner, provider records, connections and release settings matched the baseline.
No live metadata refresh, Steam authentication or game update was requested.
Construction remains on, and public intake, RR2 and YouTube connect returned
HTTP 503. Publishing and both YouTube switches remain off. Staging build and
process IDs matched the baseline.

Rollback checkpoint `backup-20261201T013018Z-dfe74ab2` passed all 15 manifest
checks. Its protected parent `G:\RatRace\backups\steam-branches-20261201T013014`
contains the original task definitions and capture receipt. The first attempt
restored the old build after a verification check ran before the migration.
The corrected sequence applied the migration before rendering and passed.

## Staging Steam branch discovery, 1 December 2026

OSWALD deployed `69a92746` to staging and applied `operations.0005`. The
final staging candidate `1528835c817931f1def8fbfdc11b6f661b58136d` adds the
matching Django admin submit control. Staging reported HTTP 200 readiness
with one web and one worker. Release switches, previews, providers and
connections matched the baseline. Live remained on `668389ec` with the same
process IDs and settings.

The owner-attributed metadata-only action queued staging job 3. The worker
reported five selectable Steam branches: public (26486631), 42.19 (24929653),
42.21 (25485521), legacy41 (24928713) and pre-release (27032869). This response
contained no protected branches. Staging's installed branch remained public
at build 26486631. The game manifest fingerprints, installed and decompiled
build IDs, and count of other reference jobs matched before and after. The
final authenticated admin render showed the cached build choices and the
installed branch. Failure retention and protected-branch handling passed in
isolated tests.

All 30 focused tests passed on the final candidate. Two run-registry layout
failures reproduced on both the preceding application `668389ec` and the
initial branch-discovery build. The first cooperative stop timed out and only
the verified remaining staging process tree was stopped. Both staging
checkpoints, `backup-20261201T001532Z-eedc75ed` and
`backup-20261201T001825Z-0b7ed878`, passed all 5,161 manifest checks.

## Live clarified YouTube evidence policy, 30 November 2026

After owner approval, OSWALD promoted
`668389ece31f55676db68ab338de94e31514614b` from live `57a8fd74`. Rollback
checkpoint `backup-20261130T195733Z-cbc3e1ea` passed all 15 manifest checks.
The protected parent `G:\RatRace\backups\youtube-evidence-20261130T195730`
contains the original web and worker task definitions and capture receipt.

Readiness returned HTTP 200 with one live web and one worker. No migrations
applied. Existing switches, previews, owner, provider records and connections
matched the baseline. Staging remained on `668389ec` with identical process IDs.
Construction remained on, and anonymous intake, RR2 and YouTube Connect and
Callback returned HTTP 503. Publishing and both YouTube switches remained off.

The live privacy notice returned HTTP 200 and described the public-only picker
and deliberately pasted unlisted links. Picker discovery can receive upload
metadata before filtering, and only public items are offered or cached. Google
configuration and verification submission were outside this deployment.

## Live construction homepage HTTP success, 30 November 2026

After owner approval, OSWALD promoted
`57a8fd74e54d887b29dc49cb88d600573a70ec06` from live `3621cd32`. The cooperative
drain timed out, so the remaining verified live task tree was stopped before
capture. Rollback checkpoint `backup-20261130T183412Z-3d9eaa52` passed all 15
manifest checks. The protected parent directory
`G:\RatRace\backups\homepage-status-20261130T183402` contains the original
task definitions and capture receipt.

Anonymous HTTPS homepage GET and HEAD returned HTTP 200 without Retry-After,
with and without a query. Construction content and About and Privacy links
remained visible. Homepage POST and closed intake, RR2 and YouTube connect
and callback returned HTTP 503 with Retry-After. About and Privacy returned
HTTP 200. Readiness returned HTTP 200 with one live web and one worker.

No migrations applied. Existing switches, previews, owner, provider records
and connections matched the baseline. Construction remains on. Public intake,
RR2, publishing and both YouTube switches remain off. Staging stayed on
`57a8fd74` with the same process IDs. No Google verification was attempted.

## Staging construction homepage HTTP success, 30 November 2026

OSWALD deployed `57a8fd74e54d887b29dc49cb88d600573a70ec06` to staging after
verifying all 5,161 entries in checkpoint `backup-20261130T183017Z-bf041b44`.
All ten focused maintenance tests passed on OSWALD. Readiness returned HTTP
200 with one web and one worker. No migrations applied.

Anonymous HTTPS homepage GET and HEAD returned HTTP 200 without Retry-After,
with and without a query string. Construction content and the About and Privacy
links remained present. Homepage POST and closed public intake, RR2 and
YouTube connect and callback returned HTTP 503 with Retry-After. About and
Privacy returned HTTP 200. Existing staging switches, previews, providers and
connections matched the baseline, including both YouTube switches off. Live
stayed on `3621cd32` with identical process IDs and settings. No Google
verification was attempted.

## Live About dialog and construction font loading, 30 November 2026

OSWALD promoted the owner-approved staging build
`3621cd32c26516f3e8812e019d6423198aabc95c` from live `365d35a5`. Readiness
returned HTTP 200 with one web and one worker. No migrations were pending or
applied. The owner, six provider records, streaming connections, switches and
previews matched their baseline. Construction remained on, including its
existing admin preview. Public intake, RR2, publishing and both YouTube switches
remained off. Staging build and process IDs matched the baseline. Google
configuration was untouched.

Anonymous About and Privacy both returned HTTP 200 for GET and HEAD over
construction. About included its heading, Community challenge kicker, full
description, privacy link and one header Close control. Home and the public
intake, RR2 and YouTube connect routes still returned HTTP 503. Dialog assets
returned HTTP 200. The two crossorigin font preloads matched their font-face
URLs, both declarations used font-display block, and the HTTP 200 font bytes
matched the source hashes. Both fonts retained the generic octet-stream type.
The visual flash was not re-tested in a browser on live.

Rollback checkpoint `backup-20261130T142637Z-68bf3097` passed all 15 manifest
checks. Its protected parent `G:\RatRace\backups\about-font-20261130T142633`
contains the original task definitions and capture receipt. The first render
preflight ran before static collection and stopped before task changes.
Collecting the isolated candidate static files first resolved it.

## Staging construction font loading, 30 November 2026

OSWALD deployed `3621cd32c26516f3e8812e019d6423198aabc95c` to staging after
verifying all 5,161 entries in `backup-20261130T130839Z-aad303d7`. Nine
focused tests passed. No migrations applied. Staging readiness returned HTTP
200 with one web and one worker, and the pre-existing settings, provider
records and connections matched the baseline. Live remained on `365d35a5`
with identical process IDs and settings. Google configuration was untouched.

Anonymous staging home remained HTTP 503 and rendered two crossorigin font
preloads with matching font-face URLs and font-display block. Both URLs
returned HTTP 200 and bytes matching the checked-in assets. Both responses
were application/octet-stream. Derelict Rough has a TrueType signature in
the source and served bytes despite its .otf filename. Browser visual review
is pending.

## Staging About styling review, 30 November 2026

OSWALD deployed `a53055889ae46f3ff80b9196c3c946122d9e8ce2` to staging after
verifying all 5,161 entries in checkpoint `backup-20261130T094655Z-bc465bef`.
The About dialog rendered its heading, Community challenge kicker and single
Close control. The versioned CSS and script returned HTTP 200. The Privacy
dialog still rendered with its own markup and without the About styling class.
Updated browser visual review is pending.

Nine focused tests and JavaScript syntax passed. Readiness returned HTTP 200
with one web and one worker. No migrations applied. Staging flags, previews,
providers and connections matched the baseline, including both YouTube switches
off. Live remained on `365d35a5` with identical process IDs and settings. Google
configuration was untouched.

## Staging About close-button correction, 30 November 2026

After browser review of the earlier About build, OSWALD deployed
`2866919a38293446e18d78604d3588217fe80a6a` to staging. Anonymous About returned
HTTP 200 with exactly one Close control in the header and no dialog footer.
The shared CSS and About script returned HTTP 200. Nine focused tests and
JavaScript syntax passed. Readiness returned HTTP 200 with one web and one
worker, and no migrations applied. Existing switches, previews, provider
records and connections matched the baseline. Both YouTube switches stayed off.

Rollback checkpoint `backup-20261130T091701Z-541afa74` passed all 5,161
manifest checks. Live remained on `365d35a5` with the same process IDs and
settings. Google configuration was untouched.

## Staging About modal review, 30 November 2026

OSWALD deployed `9d78939951d186771ba8e10b27daf7bde9ff9a23` to staging after
the cooperative drain and verification of all 5,161 manifest entries in
`backup-20261130T091308Z-9378cf95`. Readiness returned HTTP 200 with one web and
one worker. No migrations applied. Existing staging flags, previews, provider
records and connections matched the baseline. Both YouTube switches stayed off.

Anonymous About GET and HEAD returned HTTP 200. The construction homepage
linked to About, and the open dialog included the full description and privacy
link without primary navigation. The About script and shared stylesheet
returned HTTP 200. Home, signup, Workshop, RR1, RR2, and YouTube connect
remained behind construction. The nine focused tests passed on OSWALD,
including normal-homepage rendering without changing real flags. JavaScript
syntax also passed. Live remained on `365d35a5` with identical process IDs,
switches, provider records and connections. Browser review is pending.

## Live YouTube connection gate, 30 November 2026

OSWALD promoted staging-accepted `365d35a58d3050a466cfa70269a0be69d339b709`
and applied only `administration.0005`. Both YouTube switches are off. The
existing release controls, admin previews, owner account, six provider records
and streaming connections matched the baseline. Staging build and process IDs
matched the baseline.

Live readiness and assets returned HTTP 200 with one web and one worker. The
authenticated release table rendered both new switches. In read-only request
fixtures, the regular-user connect and callback returned HTTP 503 on the public
host and HTTP 403 when the construction layer was isolated. The superuser with
Construction preview also received HTTP 403 with YouTube preview off. An
unlinked settings fixture showed Currently Unavailable. The real connected
owner row still rendered its Disconnect control. No OAuth, revocation or
email calls were made.

The pre-migration checkpoint `backup-20261130T081107Z-bad9d0ba` and the
pre-promotion checkpoint `backup-20261130T081243Z-ed649813` each passed all
15 manifest checks. The initial candidate started with the old release ID.
Readiness verification restored the previous app with the additive migration
in place. The corrected candidate used its own release ID and static directory
and passed the final cutover.

## Staging YouTube connection gate review, 30 November 2026

OSWALD deployed `365d35a58d3050a466cfa70269a0be69d339b709` to staging after
coordinated backup `backup-20261130T080535Z-4d3ab3f3` passed all 5,161 manifest
checks. The first cooperative stop timed out. Recovery stopped only the
verified residual staging task tree before taking that backup. Migration
`administration.0005` applied, and both new YouTube switches are off. Existing
flags, previews, provider records and streaming connections matched the
baseline. Readiness and assets returned HTTP 200 with one web and one worker.

On the deployed build, the superuser rendered both YouTube controls. The
regular-user settings page displayed Currently Unavailable. Connect and callback
returned construction HTTP 503 on the public host and release-gate HTTP 403
through the loopback test. The existing YouTube link remained present. Fifteen
focused tests passed on OSWALD. No OAuth, revocation or email request ran.
Live stayed on `07f8d4de` with identical process IDs, flags, provider records and
streaming connections. Owner review is pending before live deployment.

## Live privacy modal and notification update, 30 November 2026

After owner review of staging, OSWALD promoted
`07f8d4de29bd1d181d2b9399a5b6f26e16bd942e` from live `4114051`. Readiness
returned HTTP 200 with one live web tree and one worker tree. No migrations
were pending or applied. Before and after checks matched the existing owner,
six provider records, streaming connections and release switches. Construction
and its existing admin preview stayed on, as did the existing RR2 admin
preview. Public registration, Workshop intake, RR1 intake, RR2 and publishing
stayed off. Staging build and process IDs matched the pre-cutover baseline.

Anonymous live privacy GET and HEAD returned HTTP 200. The response showed the
complete open privacy dialog over the construction shell without a primary
menu. Home retained HTTP 503 and the privacy link. Signup, Workshop, RR1 and RR2
entry routes returned HTTP 503. The modal CSS and JavaScript, shared site CSS,
menu script and action toast script all returned HTTP 200. The authenticated
notification interactions were exercised on the staging-approved build.

Rollback checkpoint:
`G:\RatRace\backups\privacy-modal-20261130T022323\backup-20261130T022328Z-f6244ebf`.
All 15 manifest entries verified. The protected parent contains the capture
receipt and both original live task definitions. Earlier attempts recovered
the original build after a stalled drain, a process-exit race and an incorrect
admin-render assertion. The final attempt completed with the corrected check.

## Staging privacy modal review, 30 November 2026

OSWALD deployed `07f8d4de29bd1d181d2b9399a5b6f26e16bd942e` to staging after a
successful backup integrity check. Readiness returned HTTP 200 with one web
and one worker. No migrations applied. Staging switches matched the baseline,
including the existing Construction admin preview.

Anonymous privacy GET and HEAD returned HTTP 200. The response contained the
construction shell and an open dialog with the complete policy, without the
primary menu. Both versioned modal assets returned HTTP 200. The construction
homepage still linked to privacy, and home, signup, Workshop, RR1 and RR2 entry
routes returned HTTP 503. Live stayed on `4114051` with identical process IDs
and release switches, and its privacy URL continued to return HTTP 503. Owner
review is pending before live deployment.

## Staging privacy and notification review, 30 November 2026

OSWALD deployed `85441b567621beb7261f0365a872e7225d0f5e01` to staging using the
isolated installer after a successful backup integrity check. Staging readiness
returned HTTP 200 with one web tree and one worker tree. No migrations applied.
Staging release and preview switches matched their pre-deployment values.
Live remained on `4114051` with identical process IDs and switch values,
including its existing Construction and RR2 admin previews.

Anonymous staging home returned HTTP 503 and linked to the existing privacy
notice. Privacy GET and HEAD returned HTTP 200. Signup, Workshop, RR1 and RR2
entry routes returned HTTP 503. The versioned site CSS, menu and toast scripts
returned HTTP 200. The configured header logo and favicon both returned
HTTP 200 with `image/png`. Owner review is pending before any live deployment.

## Live Discord acceptance and YouTube configuration, 30 November 2026

The owner confirmed that live Account Settings showed Discord Eurymachus
connected and Twitch eurymachus marked Primary. A read-only live check confirmed
both links. The replacement staging Discord record passed offline decryption
and structural validation. A fresh staging browser OAuth flow remains pending.

The owner saved live YouTube encrypted provider record 6. Offline validation
confirmed decryption, the prepared production client ID and the exact canonical
callback. Google Audience remained in Testing with the owner as the sole test
user, confirmed after console reload. Production consent and the picker checks
in the [Google demo plan](YOUTUBE_VERIFICATION_DEMO.md) remain pending.
Construction remained on.
All public intake, RR2 and publishing remained off. The owner's Construction
admin preview remained on.

## Live Twitch browser acceptance, 30 November 2026

The owner confirmed that Account Settings on `https://tgsrr.com` displayed
the connected Twitch channel `eurymachus` after fresh consent. A read-only
database check corroborated the active superuser's Twitch link. Construction is
on and its admin preview remains enabled as configured by the owner. Public
intake, RR2, publishing and all other previews remained off.

Discord has no encrypted live record yet. The environment callback matches
`https://tgsrr.com/account/connections/discord/callback/`, but its configured
client ID fails local validation. The deployed OAuth flow requests `identify`.

## Live canonical hostname, 30 November 2026

The owner approved `https://tgsrr.com` as the canonical production origin.
Cloudflare rule `925c9d1a72d44192996b93f7cdf63423` matches only
`www.tgsrr.com` and sends a permanent redirect to the HTTPS apex, preserving
the path and query. Independent HTTP and HTTPS tests of the www host returned
301 to the expected apex privacy URL with a harmless query intact. The apex
returned construction HTTP 503 directly. Live and staging readiness returned
HTTP 200, and live registration, Workshop intake, RR1 intake and RR2 reported
off. Verification changed no release or preview controls and replayed no OAuth
request.

## Live release controls layout, 30 November 2026

After owner review of staging, OSWALD deployed the exact reviewed build
`4114051cb10456fa5a169123279b2f051cbef44b` from live `33cc694f`. No schema
changes were needed. One live web tree and one worker tree reported ready.
An authenticated server-side admin render included the release controls table,
all ten form inputs, and the stylesheet. The collected stylesheet and admin
login returned HTTP 200. Signed-out home and resend returned construction HTTP
503. The live owner and the Graph, Turnstile, OpenAI and Twitch records were
present on the same database. Construction remained on. Public intake, RR2,
publishing and all previews remained off.

The coordinated rollback checkpoint is
`G:\RatRace\backups\release-controls-20261130T001455\backup-20261130T001500Z-724cdbe8`.
All 15 manifest entries verified. The parent directory contains the capture
receipt and the two original live task definitions. The previous release,
protected environment and static assets remain available for rollback.

The first task retarget stopped after backup verification. The live tasks
were still pointed at the original release and disabled. The resumed cutover
retargeted and started only the two live tasks and passed verification. Staging
remained ready on `4114051` and no staging task or setting was changed by the
cutover. The first staging process comparison differed, so continuous staging
process identity across the cutover was not verified.

## Live Twitch application authentication, 29 November 2026

The owner saved encrypted Twitch provider record 4. Offline validation passed
and confirmed the intended non-staging client and exact callback
`https://tgsrr.com/account/streaming/twitch/callback/`. Twitch issued an app
token (HTTP 200), and its validation endpoint returned HTTP 200 with the expected
client ID. Browser consent, callback and account linking remain pending. With
separate approval, temporarily enable Construction admin preview and use
Connect for Twitch in the signed-in live superuser's Account Settings. The
callback saves an account link, so use an approved test identity. Restore the
preview afterward. Construction stayed on. Public intake, RR2, publishing and
all previews stayed off. Staging was untouched.

## Live OpenAI moderation adapter accepted, 29 November 2026

The owner saved encrypted OpenAI moderation record 3 in live admin and reported
that the key has only Moderations Request permission in the OpenAI Default
project. OSWALD passed offline validation. The deployed adapter sent a synthetic
WebP to the official `omni-moderation-latest` endpoint, received HTTP 200 and
classified the image as approved. The test covered the adapter and did not
exercise the upload UI or change any account or avatar. Permission scope is
owner-reported. Readiness returned HTTP 200. Construction remained on, with
public intake, RR2, publishing and all admin previews off. Staging was untouched.

## Live OpenAI moderation preflight, 29 November 2026

The live task environment is still the effective source for OpenAI. Its
configured value failed a private credential plausibility check. No request to
OpenAI ran, no encrypted record was imported, and no account or avatar changed.
Provider authentication and project permissions remain unverified. Enter a valid
live key authorized for moderation in Provider configurations, then test the
deployed adapter with a synthetic image. Construction remained on, with public
intake, RR2, publishing and all admin previews off.

## Live Turnstile configuration, 29 November 2026

The live environment site key exactly matched the Rat Race Production widget
verified in the Cloudflare dashboard from NORMAN. The widget authorizes
`tgsrr.com` and `www.tgsrr.com`, uses Managed mode and has pre-clearance off.
OSWALD imported only Turnstile into encrypted storage under the existing live
superuser and passed offline validation. The protected environment values remain
available for rollback.

Browser and server acceptance passed. With just the Construction admin preview
temporarily enabled, the signed-in superuser submitted `/resend/` once from
NORMAN and saw “Check your email.” The existing live web log corroborated
`POST /resend/` HTTP 200. The deployed handler renders that confirmation only
after Siteverify returns success. No interactive prompt appeared and no token
was recorded. The reserved test address had zero matching participants before
and after, so the handler did not send mail.

Construction admin preview was restored to its original off value and audited
under the live superuser. All previews, public intake, RR2 and publishing were
verified off. Construction remained on. Signed-out `/resend/` returned HTTP 503
and readiness returned HTTP 200.

After import, live release `33cc694f` returned readiness HTTP 200, admin login
HTTP 200 and construction HTTP 503 for home and privacy. Registration, Workshop
intake, RR1 intake and RR2 reported off. Staging was untouched.

## Live Graph delivery test, 29 November 2026

On OSWALD, release `33cc694f` imported the existing live Microsoft Graph
credentials into one encrypted provider record. Offline validation passed and
Microsoft issued a token with the `Mail.Send` role. The protected environment
credentials remain available for rollback.

At 21:51:33 UTC, Microsoft Graph returned HTTP 202 for two separate owner-requested
test messages, one to each designated mailbox. Request IDs were
`0382683a-fc3c-427e-8bb8-fbd03528fb6c` and
`ab571749-0632-47e8-ac3a-6c6b55b6d40e`, respectively. The owner confirmed both
messages arrived. The Hotmail copy went to Junk and the owner manually added
the sender to Safe Senders. The other copy arrived in the Inbox. General Outlook
inbox placement remains unresolved under case `01M8H67433KDT0E7DWGKYYEKH1`.
Release controls and staging were untouched.

## Executed application cutover, 29 November 2026

Owner confirmed directly in OSWALD, superseding the earlier approval block below.
Initial cutover ran `cc16cf5fb4cb72dfeb6c876a41a3d74c581bc9df` with one ready web
and worker tree, 32 applied migrations and none pending. Construction is on;
registration, Workshop intake, RR1 intake, RR2, publishing and all five admin
previews are off. Anonymous public routes return503; admin login is reachable.
Staging was unchanged. This is application deployment, not completed admin-first
acceptance or public opening.

Verified coordinated backup:
`G:\RatRace\backups\adminfirst-cutover-20261129195940\backup-20261129T195947Z-90ec68b2`.
Previous schema: `rr_live_prebaseline_20261129195940`.
Cutover log: `G:\RatRace\backups\adminfirst-cutover-20261129195940\cutover.log`.
Candidate Python: `G:\RatRace\adminfirst-cc16cf5\venv\Scripts\python.exe`.
Candidate environment: `G:\RatRace\config\adminfirst-cc16cf5\candidate.env`.

Initial attempts recovered the original live release after residual child
processes, a missing django-countries dependency, and presentation validation.
Final cutover uses a separate Python environment. Eight pages and eight images
were imported. A derived presentation omitted only one invalid hidden empty
homepage text block; visible approved copy was preserved. Imported checksum:
`ca19231d1db29cc74f9666f35b6fee5ef188140b89e3e9df05b4546bd04d53b0`.
Original package remains retained as historical evidence.

Owner has now created the superuser and confirmed successful live admin login.
Admin logo repair `33cc694f` passed four focused tests locally and on OSWALD.
Direct owner authorization in OSWALD unblocked deployment; live now runs that
build with web and worker ready. Staff-session verification returned the correct
PNG with private/no-store caching; anonymous requests redirect to admin sign-in.
The owner's live browser screenshot confirms the rendered logo and release.
Construction remains on and registration, Workshop intake, RR1 intake and RR2
remain off. No schema changes; staging untouched. Verified rollback backup:
`backup-20261129T205214Z-41b0d8d9`.
Next: configure/accept live providers, complete Steam Guard/game
catalogue setup and establish recurring live backup/maintenance checks. Keep
construction and public gates closed. Do not mark these remaining tasks complete
from health readiness alone.


Read-only inspection: 29 November 2026, OSWALD. No deployment, migration,
backup capture, service restart, provider call or live configuration change was
performed. Subsequently on 29 November, the owner explicitly approved execution of this
admin-first rollout, including fresh database setup and brief interruption.
Construction must remain on and all public intake/RR2 off. Passwords, provider
keys and Steam Guard require owner participation when needed. Execution was attempted through the existing OSWALD task, but automatic approval
review rejected the cutover command because it did not accept relayed owner
approval as direct production authorization. The command never ran. Live remains
ready on6582cc4 behind construction, staging ready oncc16cf5. No backup, schema,
configuration or service change was made. Owner must approve directly in the
OSWALD chat before that task can execute the cutover. No secrets belong in chat.

## Owner decision

The existing live database does not need to be kept. No old application data
migration or long-term retention is required. The subsequent rollout approval authorizes the fresh setup described below. A temporary coordinated checkpoint is recommended solely for cutover
rollback, and can be retired after acceptance under a separate cleanup action.
Do not confuse disposable pre-launch data with future production data.

## Observed live state

| Item | Evidence |
| --- | --- |
| Release | `6582cc4d1e95e240a27fa7e1ca9e01ceefda9902` |
| Release path | `G:\RatRace\releases\6582cc4` |
| Services | One matching web and worker; PostgreSQL and Cloudflared running |
| HTTP | Home, admin and privacy return construction 503; readiness 200 |
| Database | PostgreSQL 18.4, `127.0.0.1:5432/ratrace` |
| Schema | 129 legacy migration records, 53 public tables |
| User data | Zero participants, connections, RR1/RR2 runs, claims, submissions and Workshop votes |
| Seed/content | Required Workshop item 3554864233; 8 pages, 9 navigation entries, 68 catalogue entries, 43 media files |
| Supervision | RatRaceWeb and RatRaceWorker, SYSTEM, boot and additional dated triggers, one-minute retries |
| Database privileges | Application login owns database/public tables and can create schemas, but lacks CREATEDB |
| Connections | 67 idle application connections observed; verify drained at cutover |
| Scheduled maintenance | No recurring live backup, integrity-check or retention task found |

The new baseline refuses legacy migration history. Do not run candidate migrations
against the existing public schema, fake migrations or erase migration records.

## Candidate and prerequisites

Use application `cc16cf5fb4cb72dfeb6c876a41a3d74c581bc9df` and the approved
presentation export recorded in [staging handover](RELEASE_HANDOVER_2026-11-29.md).
This candidate includes the process-isolation correction verified on staging.
The earlier application824fe626 is superseded by this tested build.

1. Process isolation is resolved in `cc16cf5f`. Launcher matches require a path
   token and directory boundary; Python executable matching requires a complete
   token. Windows PowerShell tests cover both directions, Web/Worker/Any,
   descendants, orphan runtimes, prefix siblings, casing and trailing separators.
   On OSWALD, read-only matching found one web and one worker per environment
   with zero tree overlap. Staging deployed cleanly; all 12 live process IDs and
   live task definitions stayed unchanged. Use this pinned helper, not old scripts.
2. Prepare a separate protected candidate environment. Set
   `POSTGRES_CONN_MAX_AGE=0` (live currently has 60). Candidate validation passed
   with that change in memory. Generate the missing provider-encryption key ring
   during authorized provisioning, without copying staging secrets.
3. Correct provider configuration during the admin-first phase. Existing live
   environment entries include a nonnumeric Discord ID and malformed Steam key.
   OAuth callback strings target tgsrr.com, but provider-side registration and
   credential validity were not verified. Never expose values in logs/docs.
4. Prepare live-scoped backup, integrity-check and retention-preview scheduling.
   Do not copy staging task names, paths or settings. Automatic deletion is not
   part of this rollout. Verify a real unattended check after installation.
5. Resolve the initial-superuser bootstrap and admin route acceptance before
   switching to the candidate. Current live has no accounts and its admin URL
   is behind construction. Candidate admin preview must not require public opening.

## Approved execution order

1. Recheck target identities and candidate/content checksums. Export the exact
   live task definitions and preserve old environment, Python environment and
   storage-path mappings in protected rollback evidence. Record current tunnel
   routing without changing DNS or Cloudflared.
2. Disable only RatRaceWeb and RatRaceWorker triggers/retries for the cutover,
   drain/stop their exact process trees using the tested isolation procedure,
   verify no live application writers or idle sessions remain. Leave staging,
   PostgreSQL and Cloudflared running. Do not force broad path-prefix kills.
3. Take and verify a coordinated rollback checkpoint with writers stopped:
   database, protected configuration/keys and mutable storage together. The old
   separate rehearsal archives below are not a substitute for this checkpoint.
4. Recommended fresh-baseline method under existing privileges: retain old public
   temporarily under a unique rollback schema, create a fresh public owned by the
   application login, and ensure the candidate search path excludes the old schema.
   This is a rollback mechanism, not a requirement to retain old data. Do not drop
   the old schema during this step. An entirely new database would instead require
   PostgreSQL administrator provisioning not currently available to the app login.
5. Prepare the pinned release with isolated candidate storage/static paths and
   the protected candidate environment. The reviewed command entry point is:

   `Prepare-RatRaceRelease.ps1 -ReleaseRoot <pinned-live-release> -EnvironmentFile <candidate-env> -PythonExecutable <candidate-python>`

   It runs migrate, bootstrap_roles and collectstatic, in that order. It does not
   stop writers. Resolve all placeholders and assert the fresh schema before use.
6. Import only the checksum-verified presentation package using the existing
   presentation importer; retain required seed mod 3554864233. Create the owner
   superuser through the established secure bootstrap. Never import staging
   accounts, connections, runs or credentials.
7. Persist construction on; registration, Workshop intake, RR1 intake, RR2 and
   automated publishing off. Admin preview defaults stay off until deliberately
   enabled for an active superuser's setup/demo. Registration preview must not
   create a new account while the admin is signed in.
8. Validate configuration with `Test-RatRaceProduction.ps1` using the same three
   explicit path parameters. Missing provider setup is an outstanding acceptance
   item, not permission to weaken checks. Configure the seven live integrations
   through the superuser-only admin and perform authorized acceptance there.
9. Retarget only the two named live tasks to the same candidate environment and
   release using the corrected/tested installer. Start web and worker. Require
   matching release health, one web/worker tree, public construction503 and admin
   login/access. Recheck direct public GET/POST gates and superuser-only previews.
10. Prepare Steam/game reference, matching decompile and reviewed catalogue through
    the admin flow. Record any owner Steam Guard/key-entry steps. Enable reviewed
    live maintenance schedules and verify recovery pairing and unattended checks.
11. Record admin-first acceptance. Public opening is a later authorization; Google
    verification, Outlook disposition, RR1 handover and RR2 activation keep their
    separate boundaries. Preserve any new live admin/provider setup thereafter.

An unavailable upstream during the brief service cutover may produce an outage
response. Do not promise continuous construction-page availability unless a
separately tested proxy maintenance response has been prepared.

## Rollback

Triggers: failed migration/preparation, unexpected target or data, failed health,
wrong process count/release, broken admin access, public gate leakage or unreadable
protected configuration. Stop progression and keep public intake closed.

With candidate writers and relevant schedules stopped, restore the old task
configuration, release `6582cc4`, environment, Python/storage paths and original
schema as a matched set. If using the retained schema, move failed candidate
public aside and restore the old schema name with both applications stopped;
otherwise restore the verified coordinated checkpoint. Never run old code on the
new schema. Re-enable only original live tasks and verify old matching health and
construction responses, leaving PostgreSQL, Cloudflared and staging unaffected.

Do not restore an old database blindly after new admin/provider data has been
written. Preserve and reconcile that new state in protected evidence first; prefer
fix-forward once live setup is accepted. No provider credentials enter Git.

## Existing recovery evidence and limits

- Database dump: `G:\RatRace\backups\db-rehearsal-20261125-185122\database.dump`.
- Restore receipt: `G:\RatRace_Restore_Rehearsal_20261125-185423\receipt.txt`.
- Files manifest: `G:\RatRace\backups\files-rehearsal-20261125-190240\file-manifest.txt`.
- Files restore receipt: `G:\RatRace_File_Restore_20261125-190240\receipt.txt`.

These separate isolated rehearsals do not prove a coordinated current cutover
backup or complete production recovery. No fresh live backup or restore was run
in this read-only preflight.

## Recommended next action

Process-matcher verification is complete. The owner authorized the rollout in the coordinating chat, but automatic approval
review requires direct confirmation in the OSWALD execution chat. After that,
resume the approved checkpoint and cutover sequence. No live changes were made.

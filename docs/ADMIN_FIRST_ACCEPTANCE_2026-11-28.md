# Admin-first staging acceptance, 28 November 2026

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


## Email acceptance follow-up

Microsoft sender-support case: `01M8H67433KDT0E7DWGKYYEKH1`, submitted and
confirmed on 28 November with explicit owner approval using Greg.Jones.
The 12:54 GMT verification passed SPF/DKIM/DMARC/compauth, but Outlook assigned
SCL 5 and Junk delivery. Standard filtering and no sender-domain block confirmed.
After reporting Not junk without adding a safe-sender override, the fresh
13:26 GMT verification still arrived in Junk. Microsoft sent an automated
no-IP-mitigation response at 13:46 GMT. The owner-authorized request for human
review was sent at 14:18 GMT on the same case. Inbox placement remains unresolved.
No production configuration or DNS changes were made.

The owner confirmed successful Eury verification in a mobile screenshot at
14:21 GMT. Staging release `b4c198a6` adds a sign-in prompt and button to the
successful verification result. OSWALD verified their presence only on success,
passed four targeted tests, and confirmed one healthy web and worker tree.

## Owner browser acceptance completed (28 November 2026)

Evidence below is the owner's explicit report from rebuilt staging, not a new
agent-run test or inferred success from configuration:

- Eury verified the email address and signed in successfully.
- Password-reset email arrived in Junk; the owner changed the password and
  signed back in as Eury. After signing out, reopening the used reset link
  returned invalid, confirming that it could not be reused.
- Twitch connected and returned to staging as Eury with the correct Twitch
  account displayed.
- Discord connected and returned to staging as Eury with the correct Discord
  account displayed.
- Both connected accounts look correct on mobile, without clipping or overlaps.
- YouTube connected successfully and Settings shows the correct channel.
- On release `08b2f8fc`, the owner confirmed the centred mobile account menu
  looks good, then signed out and submitted a password-reset request using the
  real staging Turnstile widget. It reached "Check your email" without errors.
  The deployed reset handler only reaches that state after successful server-side
  Turnstile validation. This closes positive browser validation and mobile menu
  acceptance, not inbox placement or another password-change test.

Do not repeat these successful journeys merely because the original audit lists
integration acceptance as outstanding. Successful reset delivery is distinct
from inbox placement, which remains open with Microsoft.

## Integration probes on rebuilt staging

Read-only application probes used deployed release `b4c198a6` and the
staging database on port 5433. The existing Twitch and Discord connections
were still connected.

- **Steam Web API passed.** Public Workshop item `3554864233` passed direct
  lookup. Authenticated Project Zomboid Workshop name search for
  `world item remo` returned five results, including `3764947570`.
- **Turnstile passed with real staging keys.** The earlier
  signup used the always-pass pair. After the owner saved the Managed widget
  keys for `dev.tgsrr.com`, both effective keys were confirmed non-test.
  Siteverify returned HTTP 200 with `invalid-input-response` for a synthetic
  invalid response, and the application rejected it. The owner subsequently
  completed the signed-out reset request without errors and reached the
  confirmation page, providing positive browser acceptance as recorded above.
- **YouTube public metadata passed.** A public YouTube oEmbed request
  returned HTTP 200 and a video result. The staged OAuth callback matches
  the configured origin and route. At the probe there were no connected
  YouTube accounts. At 15:34 GMT the owner reached Google's testing and
  unverified-app consent screen and subsequently confirmed that Settings
  showed the correct connected channel. Public OAuth readiness remains open.
- **OpenAI avatar moderation passed.** The initial synthetic WebP got
  HTTP 401 `invalid_api_key` and was left pending for manual review.
  After the owner saved the restricted key with Moderations Request
  permission, the deployed avatar preparation and moderation helpers
  accepted a synthetic solid-colour image. OpenAI returned HTTP 200 and the
  helper returned approved. No avatar was stored or changed.

## Current remaining gates

1. Resolve or explicitly disposition Outlook inbox placement before public
   opening; Microsoft case remains open. Reset mail also arrived in Junk.
2. Resolve public YouTube OAuth readiness if YouTube is included at launch.
   See [YouTube OAuth readiness](YOUTUBE_OAUTH_READINESS.md): staging branding
   links/contact corrected; separate production setup and verification pending.
   Google consent showed testing/unverified-app status. Staging YouTube linking,
   real Turnstile validation, OpenAI moderation and Steam Web API lookup and
   search have passed; do not repeat these as outstanding integration tests.
3. The owner approved Workshop item `3554864233` as mandatory for Rat Race
   2.0 only. Rat Race 1.0 retains its current rules. The initial catalogue
   will contain only that required mod; participants submit other mods for
   review when intake opens. No starting rulings import is needed. The public
   website copy and navigation review is complete on staging `46a91c1`.
   The matching Development statement was published and verified on Steam
   Workshop item `3554864233` on 28 November 2026, preserving existing copy.
   Eurymachus will handle
   Workshop reviews initially; additional reviewers sign up before the owner
   assigns their reviewer roles. This closes initial Workshop review ownership,
   not role provisioning or ownership of other moderation queues.
   Technical presentation-package parity is complete.
   The owner approved keeping both RR1 rankings pages in navigation before
   handover with the managed transfer notice. Staging verifies both notices
   and hides the update invitation while RR1 intake is off. Final source
   reconciliation and removal of the notice remain handover tasks.
4. Select the immutable release/content package and restore the intended
   admin-first staging controls when the public-flow rehearsal ends. No switch
   changes are authorized by this documentation update.
5. Live admin-first provisioning requires separate owner authorization and
   environment-specific credentials/setup/health/recovery checks. Public
   opening is a later independent authorization. RR1 final source handover
   and totals remain separate from the already accepted claim/update rehearsal;
   RR2 remains disabled pending its own contract and acceptance gates.

Previously accepted installation/migration consolidation, admin authorization,
backup/restore evidence, artwork, presentation installation and RR1 journeys
are not reopened by this review. Six optional artwork improvements and off-host
backup remain deferred as previously agreed. Older audit rows describe their
recorded point in time, not the present account or release-switch counts.

Inbox placement remains an open acceptance item even if account verification
succeeds from Junk. Earlier admin-first switch observations below are historical:
construction is now off and registration on for owner-authorized signup tests.
RR2 activation and live deployment remain separately gated.

## Scope and outcome

Audited rebuilt OSWALD staging release 14f7bb46 against the first live phase in
PRODUCTION_DEPLOYMENT.md. Access/security, game preparation, worker readiness,
scheduled operations and coordinated backup checks passed. Presentation/content
installation is now complete as recorded in the follow-up below. Final public
copy/policy acceptance remains open. This is not approval to deploy or open live.

Live was neither accessed nor changed during this audit. Construction mode and
all intake/publishing switches remain unchanged. The initial audit made no external authentication, email, retention, content
import or permanent synthetic account changes. The subsequently authorized
presentation import is recorded below.

## Evidence checked or refreshed

| Check | Result and limits |
| --- | --- |
| Public construction gate | Ten direct GETs and four POSTs returned construction HTTP 503. Admin redirects to login; password form returns 200. |
| Release switches | Registration, Workshop intake, RR1 intake, RR2 and automated publishing are all off. |
| Admin authorization | Anonymous/regular users redirected; non-superuser staff with provider model permissions receive 403. Superuser access and CSRF protection verified through deployed request-client probes. Synthetic changes rolled back. |
| Roles | All seven groups match current role definitions. |
| Provider configuration | All seven pass offline decryption/origin/structure checks. Forms/history disclose neither plaintext nor ciphertext. This does not prove external provider acceptance. |
| Steam/game preparation | Steam manifest and completed decompile marker match build 26486631. Previously exercised owner Steam Guard, install, decompile and catalogue approval retained as evidence. |
| Catalogue/artwork | Approved catalogue has 5,342 entries and 5,137 images. Artwork launch gate already accepted, including six optional-polish omissions. |
| Runtime | One web and one matching-release worker ready; no active jobs. |
| Clean staging state | One owner, one seeded required Workshop mod, two game-setup notices; no runs, claims, submissions, votes or streaming connections. |
| Scheduled operations | 04:00 backup, 05:00 retention preview and hourly checks recorded success. Timing corroborated by Application events and receipts; Task Scheduler Operational log is disabled. No retention deletion performed. |
| Coordinated backup | 10:37 GMT database/configuration/media backup passed all 5,151 manifest checks; archived keys recover all seven provider records offline. Backup contains both staging schemas. Full restore of this exact new snapshot was not performed. Earlier isolated database/app/worker restore evidence remains separately documented. |
| Repository package | All nine presentation manifest file hashes match. No package import performed. |
| Focused isolated tests | 37 distinct local tests passed: baseline/provider/construction-admin suites (32), presentation round-trip and first-release reviewer restrictions (5). No existing local DB migrated. |

Provider permission probes used Django's request client on staging with CSRF
enforcement and rollback-only synthetic users. GETs covered list/add/change/history
for four roles. Valid-CSRF change POSTs redirected anonymous/regular users and
denied non-superuser staff; missing-CSRF superuser POST was denied. A synthetic
Discord secret replacement succeeded inside the rolled-back transaction.
These are deployed application probes, not a new interactive browser sign-in.

## Original presentation gap, resolved by follow-up installation

The rebuilt environment contains baseline setup defaults, not the full checked-in
presentation package. Counts alone are not editorial approval.

| Content | Staging | Package |
| --- | ---: | ---: |
| Pages | 5 | 8 |
| Navigation entries | 3 | 9 |
| Themes | 3 | 4 |
| Managed images | 0 | 8 |

Missing page slugs are gallery, hall-of-fame and legacy-leaderboard. Gallery is
unpublished in the package; hall-of-fame is RR2-gated. Their absence is a package
parity finding, not a claim that those two pages must open at community launch.
Branding and challenge-mode fields also differ. The package's rules, exploits,
current leaderboard and hall of fame carry explicit RR2 release requirements.

**Original recommendation, now completed for package installation:** review the checked-in presentation package and
required-mod policy for the first community release, then install the accepted
package on staging behind construction mode. Verify assets, navigation, intended
RR1 destinations and RR2 isolation, and capture the accepted package checksum.
Do not automatically replace content merely to equalize row counts.

## What remains before each boundary

### Admin-first live deployment

- Presentation/package technical installation checks passed on staging.
  Confirm required-mod policy and final owner editorial acceptance separately.
- Select the accepted immutable application and content package.
- Owner separately authorizes the live admin-first installation. Provision live
  host keys and provider records for the live origin, never copy staging keys
  or database records. Public construction remains in place.
- Repeat environment-specific admin, provider configuration, game setup and
  coordinated recovery checks on that installation before calling live admin-ready.

### Public opening

- Verification/reset and Twitch/Discord now have owner-confirmed acceptance
  on rebuilt staging. Remaining inbox-placement and other integration evidence
  checks are listed in Current remaining gates above.
- Approve public copy/navigation and required-mod policy; confirm reviewer
  responsibility and repeat any outstanding normal-user/browser checks.
- Public opening remains a separate owner-authorized switch change.
- RR1 import/claim/update acceptance already has prior browser and automated
  evidence. The final spreadsheet handover, current source snapshots and live
  totals are separate; do not repeat destructive rehearsals or import test runs.
- RR2 remains disabled pending its own contract/activation gates.

Off-host backup remains a future improvement with owner-accepted host-loss risk.
The six optional object images and hidden overlays do not reopen artwork gating.

## Presentation package review follow-up (28 November 2026)

The owner authorized installation on staging behind the construction page.
Local review verified all nine manifest hashes and decoded and visually inspected
all eight managed images: the rat logo, outpost map, Project Zomboid banner,
rules poster and four fence examples. Five isolated presentation round-trip and
first-release reviewer tests passed again.

Reviewed package checksum:
`1cf40ba67459f4c537154cbce493c00da5b74f0ac13179bf5df9a0fd029029bf`.
RR1 leaderboard and hall-of-fame copy correctly describes the original challenge
as still running. RR2 rules, exploits, leaderboard and hall of fame remain gated;
gallery remains unpublished. Homepage cards use the release-aware destination
filter, including registration and RR2 links. The package importer transaction
replaces editorial pages, navigation, themes and exploit rulings, and updates
branding and challenge modes. It does not import provider credentials or the
required Workshop mod policy.

The authenticated staging admin and public construction page were observed in
the in-app browser during review. This is not a browser layout check of the
underlying public pages while construction is enabled.

### Staging installation result

Installed on 28 November 2026 after a verified protected pre-import backup.
All nine hashes passed on OSWALD. The declared content fields and navigation
structure match the package: 8 pages, 9 navigation entries, 4 themes and 8 images.

Deployed application request-client checks used a maintenance override confined
to that test process. Both RR1 rankings and the Mods catalogue rendered, RR2
routes remained blocked, and gallery remained unpublished. The anonymous home
page had no broken internal links and exposed neither Rules nor the RR2
Leaderboard card. All eight managed image URLs served the expected bytes.
These checks do not claim desktop/mobile screenshot acceptance of public pages.

All 81 non-editorial tables, the 5,137 existing media files and protected
environment were unchanged. External public requests still receive construction;
admin login returns HTTP 200. Staging remains on release 14f7bb46 with one web
and one worker ready. Live was not accessed or changed.

Import validation initially attempted to create a default Website Settings row.
That attempt was rolled back; the successful import used the same default image
limit within the process without persisting the additional settings row. Future
fresh-install automation should account for this validation side effect.

Next is controlled real email verification/reset and intended provider acceptance.
Final copy, required-mod policy, reviewer ownership and public opening authorization
remain separate from this technical package installation. No RR1 data import or
RR2 activation was performed.

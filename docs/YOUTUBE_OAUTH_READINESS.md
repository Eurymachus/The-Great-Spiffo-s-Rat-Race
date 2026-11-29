# YouTube public OAuth readiness

## Production branding and demo preparation (29 November 2026)

Read-only Google console inspection confirms Testing status, the correct app
name and authorized domain, but blank homepage/privacy/terms links and logo.
The production web client has only the live callback. No settings were changed.
See [the prepared branding inventory and recording script](YOUTUBE_VERIFICATION_DEMO.md).
This supersedes earlier suggestions that a staging picker recording alone could
complete production consent evidence. A working production-client demo route,
public app description/privacy notice, recording and verification submission
remain outstanding. Live website and billing remain untouched.

## Domain verification complete (29 November 2026)

Added Google's verification TXT record at the `tgsrr.com` root in Cloudflare,
DNS only, TTL Auto, after explicit owner approval. Search Console confirmed
"Ownership verified" using Domain name provider for the production project
account. Keep the TXT record to retain verification. Existing routing and mail
records, billing and live website content were unchanged. This supersedes the
earlier account inventory below.

## Prepared public copy, not published

Recommended minimum production change for review: retain the construction
announcement, add the app description below to the homepage, and make the
privacy notice reachable at `/privacy/` with a homepage link. This requires
separate live deployment approval. It does not require opening registrations,
submissions or RR2. Google makes the final verification decision.

### Homepage description

The Great Spiffo's Rat Race is an unofficial Project Zomboid community challenge
operated by Sentinel Tech Ltd. The website supports participant accounts,
challenge results and review of supporting evidence.

Participants can optionally connect their YouTube channel to their Rat Race
account. This lets them choose public or unlisted videos from their channel as
challenge evidence. The connection uses read-only access and cannot upload,
edit or delete YouTube videos. YouTube connection is optional and is separate
from signing in to your Rat Race account.

The website is being prepared for launch. Read our [privacy notice](/privacy/)
for information about connected accounts and how we use participant data.

### Proposed addition to the existing privacy notice

#### Connecting YouTube

If you choose Connect YouTube, we use Google to identify your connected account
and YouTube channel. We request OpenID identity and read-only YouTube access to
retrieve channel information and recent video metadata, so you can choose
public or unlisted videos as challenge evidence. We store channel identifiers,
video identifiers and links, titles, thumbnail links, publication times,
durations and related metadata. Access and refresh credentials are encrypted
in storage. We do not request permission to upload, edit or delete your videos.

You can disconnect YouTube from your account settings or remove the app's access
through [Google Account permissions](https://security.google.com/settings/security/permissions).
This website uses YouTube API Services. See the
[Google Privacy Policy](https://policies.google.com/privacy) and
[YouTube Terms of Service](https://www.youtube.com/t/terms).

Historical publication blocker (superseded by the staging implementation at the end of this document): the retention and deletion paragraph must be completed after
the implementation work below. Do not claim that disconnect deletes every copy,
or apply the ordinary moderation-evidence retention period to API data. The
current implementation does neither a complete API-data purge nor periodic
refresh of every stored copy. This note is for reviewers, not public copy.

Use this alongside the existing controller/contact, hosting/sharing, security,
retention and rights sections, not as a replacement for the full notice. Before
publishing, audit YouTube-specific retention, refresh, revocation and deletion
requirements against the implementation. Do not attest to policy compliance
solely because this wording has been prepared. Review unlisted evidence visibility
so the notice accurately explains when selected links become visible to others.

### Branding values ready for application

- App name: `The Great Spiffo's Rat Race`.
- Homepage: `https://tgsrr.com/`, after the description above is publicly served.
- Privacy: `https://tgsrr.com/privacy/`, after the full notice is publicly served.
- Authorised domain: `tgsrr.com`, now verified in Search Console.
- Support and developer contacts: retain the configured addresses.
- Logo: use the existing approved rat artwork, without redesigning it.
- Keep Testing until the verification submission is ready. No branding publication,
  credential installation or live deployment is included in this draft.

## Readiness check on 29 November 2026

- Owner confirmed the production credentials are securely saved. Do not replace
  staging credentials or install production credentials during this preparation.
- Search Console, signed in as the production project account, showed the welcome
  screen and "No matching property" in its property selector. Ownership is not
  established in this account; this does not rule out verification by another account.
  Next: establish the `tgsrr.com` domain property using DNS verification, or identify
  an existing verified owner who is also a project Owner or Editor. No property,
  DNS, permission or live website change was made during this check.
- Production branding contains the correct app name, support email, developer
  contact and authorised domain `tgsrr.com`. Homepage, privacy, terms and logo
  are blank. The app remains Testing; no review was submitted.
- Read-only checks of `https://tgsrr.com/` and `https://tgsrr.com/privacy/` both
  returned construction content. Public app information and an actual privacy
  page are therefore outstanding. Publishing them needs separate live approval.
- Planned branding links are the two URLs above once their content is ready.
  Terms are optional in Google's cited homepage requirements. Use the existing
  approved rat logo; Google's upload control recommends a square 120px image,
  under 1 MB, in PNG, JPG or BMP format. No upload was performed.

### Demo recording plan

Record an English walkthrough with a dedicated test participant and channel:

1. Show the site's identity and explain the optional Connect YouTube feature.
2. Start Connect YouTube and show Google's consent, app name and the submitted
   production client's ID in the address bar. Do not show passwords or secrets.
3. Return to the site and show the correct connected channel.
4. Show retrieved uploads and selection of a public or unlisted video as evidence,
   explaining why read-only channel and video access is necessary.
5. Include disconnect controls if available, then upload the recording as an
   unlisted YouTube video for the verification submission.

The existing staging acceptance proves the staging connection, not a recording
of the new production client. That client has only a live callback and is not
installed on live. A working demonstration environment for this exact client
remains a dependency; do not silently switch staging credentials or open live.
Complete brand verification and publish branding before the sensitive-scope
review, following Google's current verification workflow. The privacy review
must cover Google data access, use, storage and sharing.

## Verified on 28 November 2026

- Google Cloud project `rat-race-staging-512614`, Rat Race Staging, is External
  with publishing status Testing. Verification centre says verification is not
  required for Testing. This is not production verification approval.
- Declared scopes match `registry/youtube_integration.py`: `openid` and
  `https://www.googleapis.com/auth/youtube.readonly`. Google classifies the
  latter as sensitive; no restricted scopes are configured.
- One test user is configured. Existing owner acceptance of the correct channel
  connection remains valid; public availability is a separate gate.
- Saved staging branding corrections: homepage `https://dev.tgsrr.com/`,
  privacy `https://dev.tgsrr.com/privacy/`, developer contact corrected from
  `deve@sentineltech.co.uk` to the owner-provided `dev@sentineltech.co.uk`.
  Google confirmed "Branding changes saved." Support email, authorised domain,
  scopes, credentials and Testing status were not changed.
- No project named Rat Race Production appeared in the accessible All-projects
  list. Two generically named projects and an unrelated project were not repurposed.
- Initial project creation was blocked by automatic approval review. The owner
  subsequently explicitly authorized creation without billing or live changes.
- Created `Rat Race Production`, project ID `top-vial-516118-f2`, under
  No organisation. Google showed the completed creation task and selected project.
  No billing was added or users invited.
- Completed OAuth onboarding with app name `The Great Spiffo's Rat Race`, External
  audience, the available account support email `eurymachus1984@gmail.com`, and
  developer contact `dev@sentineltech.co.uk`. With explicit owner confirmation,
  accepted the Google API Services User Data Policy. Google confirmed
  "OAuth configuration created."
- Saved production scopes `openid` and
  `https://www.googleapis.com/auth/youtube.readonly`. Google confirmed
  "Data access changes saved"; no restricted scopes were configured.
- Created Web application client `Rat Race Production Website` after explicit
  owner confirmation on 28 November 2026 at 21:37 GMT,
  with redirect URI `https://tgsrr.com/account/streaming/youtube/callback/`
  and no JavaScript origins. Google confirmed "OAuth client created" and Enabled.
  Access remains restricted to test users. The one-time secret dialog was left
  open for the owner to store securely; no secret was written to repository files.
- Accepted the separately approved YouTube API terms by enabling YouTube Data
  API v3. Its service details show Status Enabled.
- No live website changes, deployment or credential installation occurred.

## Proposed production setup

Use the separate project `top-vial-516118-f2`, named `Rat Race Production`.
Keep staging separate, without adding billing, inviting users or deploying anything.
OAuth onboarding and policy acceptance are complete. The app name is
`The Great Spiffo's Rat Race`, audience External, with only the scopes above.

Production homepage and privacy links must describe the actual application and
be publicly accessible. The live construction page is not evidence that these
requirements are met. Verify domain ownership in Search Console with an Owner
or Editor of the production Cloud project. Domain ownership is now verified as above.
The configured production callback uses `https://tgsrr.com` and the current
application route `/account/streaming/youtube/callback/`.

## Draft scope justification

The optional Connect YouTube feature associates the participant with their
Google subject and YouTube channel. Read-only YouTube access retrieves the
authenticated channel and its uploads so participants can select public or
unlisted videos as challenge evidence. The application filters out private
videos from stored selectable media. It does not upload, edit or delete videos.
Basic OpenID identity alone cannot retrieve the authenticated channel's uploads;
write permissions are not needed. Review this draft against the final public
feature and privacy text before submission.

## Remaining verification evidence

1. Credential storage is confirmed complete. Credential installation remains
   separate from this configuration work.
2. Domain ownership is verified. Prepare publicly accessible production app and
   privacy pages, with any website changes separately authorized.
3. Complete production branding, keeping credentials out of documentation and
   not installing them into live during this work. API and client creation are done.
4. Record an English demonstration of Connect YouTube, Google consent with app
   name and client ID visible, the connected channel and evidence selection.
   Use an unlisted demonstration video and omit secrets and unrelated data.
5. Review the privacy disclosure, scope justification and Google's submission
   declarations, then submit the production brand and sensitive-scope review.
   No verification submission has been made. The onboarding User Data Policy
   acceptance is complete; verification declarations remain outstanding.

The overview also displayed a generic incremental-authorisation advisory.
Current code sends `include_granted_scopes=true`; the advisory alone does not
establish an implementation fault. Recheck it against the final production client.

## Official references

- [Production OAuth policy compliance](https://developers.google.com/identity/protocols/oauth2/production-readiness/policy-compliance)
- [Sensitive scope verification and demonstration requirements](https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification)
- [YouTube API Services developer policies](https://developers.google.com/youtube/terms/developer-policies)

## Retention and deletion implementation audit (29 November 2026)

Source review only. No hosted records were deleted, no credentials changed and
no staging or live deployment occurred. Public OAuth readiness remains blocked
on the lifecycle work below; successful channel connection is not sufficient.

Google's developer policies require applicable stored API data to be refreshed
or deleted within 30 days. They also require consent checks, deletion after
revocation, and deletion following a user's request within seven days. Consult
the linked policy for the precise categories and deadlines. Ordinary account
or moderation retention is not evidence of meeting those API requirements.

### Historical findings before the minimal-evidence release

The table below records the initial audit. The implementation and current
acceptance sections below supersede its resolved cache/evidence findings.

Owner decision following this audit: picker metadata is temporary; submitted
evidence keeps video ID, selected timestamps and participant notes only. Build
URLs when needed. Do not add automatic expiry or periodic revalidation of
submitted IDs. This is the agreed design, not a statement of Google approval.
The audit did not establish an ID-specific revalidation requirement.

| Area | Implementation evidence | Remaining gap |
| --- | --- | --- |
| Local disconnect | `registry/views.py:disconnect_youtube` deletes the linked account; `StreamingMedia` cascades with it. | Detached evidence copies are not covered. Remote revoke errors are swallowed in `youtube_integration.py:revoke_youtube_account`, without durable retry. |
| Token validity | `youtube_integration.py:get_valid_youtube_token` and token refresh run during interactive use. | No periodic consent check found. Token refresh also advances account `refreshed_at`, despite not refreshing channel metadata. |
| Video cache | `youtube_integration.py:refresh_youtube_media` refreshes up to 20 recent uploads on request. | No expiry job, complete cache refresh or removal of old/private/deleted cached videos found. An empty upload result leaves existing cache intact. |
| Evidence copies | `registry/views.py` copies selected metadata into `LegacyRunSubmission` and `RunSubmission`; `submission_evidence.py` snapshots RR2 revisions. | Remove unnecessary copied titles and other picker metadata from submissions/revisions. Keep video ID, selected timestamps and participant notes; derive URLs. No automatic expiry or revalidation of submitted IDs. |
| Existing retention | `evidence_retention.py` uses a two-year moderation window with holds. `retention.py` closes accounts through reviewed redaction. | These mechanisms do not enforce the API deadlines. Holds and pending account review must not silently postpone API-data cleanup. |
| Public disclosure | `templates/registry/_privacy_content.html` describes provider data and general retention. | Add explicit API use, Google privacy/revocation links, YouTube terms and accurate deletion behaviour after implementation. Check selected unlisted-video visibility. |

Paths in this table are relative to `apps/website/` unless a filename is shown
alone, in which case it is under `apps/website/registry/`. This audit traced
source behaviour, not a fresh runtime acceptance or a complete inventory of
hosted data, backups and exports.

### Required implementation and acceptance

1. Track actual metadata freshness separately from token validity. Cover all
   retained channel/video metadata, not just the latest uploads. Expire stale
   data when refresh cannot succeed; do not serve stale cached selections.
2. Separate minimal submitted evidence references from the picker cache,
   including revision JSON. Remove unnecessary copied picker metadata. Provide
   provider-specific cleanup for cached metadata and credentials on disconnect,
   revoked access and applicable deletion requests. Do not automatically expire
   or revalidate submitted video IDs or delete run results with the picker cache.
3. Run monitored maintenance and durable revocation retries. Preserve deletion
   decisions through backup restores and document backup/export handling. The
   existing preview-only retention schedule does not implement this requirement.
4. Test expiry boundaries, inactive users, permanent revocation versus temporary
   network failure, removed/private videos, evidence revisions, repeat cleanup,
   and retention holds. Prove cleanup in disposable data before hosted application.
5. Update the actual privacy/terms pages and the draft above to match verified
   behaviour, then perform staging acceptance before Google's declarations/demo.

Recommended next action: implement this YouTube data lifecycle as one focused
change, starting with a preview inventory and provenance of stored copies.
No automatic deletion of existing hosted data is authorized by this audit.


## Minimal evidence implementation prepared (29 November 2026)

Implemented the owner-approved separation locally. Model saves normalize RR1,
RR2 and evidence revisions; display, embed and review readers generate URLs.
Existing submissions can be converted with `normalize_youtube_evidence`
(preview) and `normalize_youtube_evidence --apply` after backup. The conversion
preserves IDs, times, notes, results and review outcomes. It does not expire IDs.

Picker expiry runs at 29 days before use and hourly in the existing worker.
Successful refresh replaces its recent-upload cache, including an empty result;
private/missing entries are omitted. Fresh cache survives temporary failure.
This does not complete separate account-consent, remote-revocation retry,
channel-metadata, backup or public-disclosure acceptance work above.

OSWALD deployed `58e66c99` to staging on 29 November. Verified rollback package
`backup-20261129T013659Z-3b9b5d65` before applying the normalizer. Staging had
zero RR1 submissions, RR2 submissions and evidence revisions. Preview, apply
and repeat preview each reported zero across all three tables. The matching
worker ran picker expiry and expired zero rows. An unsaved synthetic reference
passed watch-link and timestamped embed generation with the deployed code.
Isolated tests covered refresh replacement, expired selections and API failure.
No signed-in picker refresh or provider connection change was performed.
Staging controls and credentials were preserved. Live was untouched.

Validation: 86 focused tests passed (one PostgreSQL-only skip), including 11 new
storage/cache tests. Broader registry run: 471 tests, OK with two PostgreSQL-only
skips, using a fast test password hasher. Four exclusions were explicit:
`test_blocked_staging_delivery_is_generic_and_never_calls_provider` failed its
warning-log assertion; `test_verified_run_is_player_facing_after_sign_in` failed
its "Back to RatRacer" text assertion; both notification-stream tests were
excluded after the broad run stopped progressing around them. These checks
remain outstanding, not reported as passing. No migration changes detected
against an isolated in-memory database. The normal local database has a prior
migration-history inconsistency and was not repaired or modified for this task.


## Picker acceptance and remaining lifecycle checks (29 November 2026)

### Accepted on staging by the owner

- Signed in as Eury, correct YouTube channel Eurymachus.
- Refresh displayed 20 recent videos, with titles, thumbnails, dates and durations.
- Selecting a video produced the highlighted Selected state.
- No run submitted. Owner confirmed RR2 off again after temporarily enabling it.
- These observations establish picker UI acceptance, not production OAuth approval.

### Current consent/revocation/channel findings

| Check | Evidence and result | Remaining work |
| --- | --- | --- |
| Authorization and callback | Existing isolated tests pass for state-protected authorization, read-only scope, correct channel association and encrypted tokens. Earlier owner acceptance established the correct real channel. | Record the production consent demonstration separately. |
| Local disconnect | Existing test passes for remote revoke invocation and primary-channel clearing. Storage tests preserve minimal evidence after cache/account deletion. | A synthetic HTTP 503 probe confirms remote revoke errors are swallowed; add durable retry and visible operational failure tracking. |
| Revoked grant | Synthetic token-endpoint `invalid_grant` HTTP 400 becomes generic HTTP 400 with unknown reason. | Recognize definitive revoked/expired grants separately from temporary/provider-configuration errors; clean credentials and cached API metadata appropriately. |
| Interactive 401 | Source marks the connection reconnect-required and clears primary selection. It does not clear credentials/cache. | Test and implement provider-specific cleanup without deleting submitted references or run outcomes. |
| Inactive account consent | Tokens checked/refreshed during interactive use only. Hourly maintenance expires video cache only. | Add monitored periodic consent maintenance and failure handling. |
| Channel metadata | Stored at connection in display_name, channel_url and provider_metadata. Media refresh requests contentDetails only; token refresh correctly no longer advances metadata freshness. | Refresh actual channel data and expire stale metadata when refresh cannot succeed, including inactive accounts. |
| Submitted references | Minimal video IDs/timestamps/notes retained; URLs derived. Cache expiry and disconnect preservation tests pass. | No automatic submitted-ID expiry or revalidation, per owner decision. |

Local validation: 14 focused tests passed using config.settings_test and an
isolated test database (three existing authorization/callback/disconnect tests
plus 11 evidence/cache tests). Two additional mocked failure probes reproduced
the invalid_grant classification and swallowed revoke failure. These probes
made no Google requests and touched no hosted records. Source inspection is
not a successful real revocation or renamed-channel acceptance test.

Recommended next implementation: consent/channel maintenance and durable
revocation handling, then exercise revoked consent, temporary outage, changed
channel metadata and stale inactive-account data using a disposable connection.
Do not revoke the owner's accepted connection to manufacture audit evidence.
Backup/export deletion handling and accurate public disclosures remain open.
Live website, production credentials and billing remain untouched.

Hosted read-only verification on OSWALD: staging ready on `58e66c99`, RR2
confirmed off, one connected YouTube account and 20 cached videos refreshed
at 01:53 GMT on 29 November. All have titles, thumbnails, publication dates and
durations; zero were past the 29-day cutoff. All 15 isolated staging tests
passed, covering authorization, callback, disconnect, picker refresh and evidence
storage. Real Google consent revocation remains unverified. No hosted records,
release controls or credentials were changed by these checks.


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

Implementation reference: [Google OAuth token revocation](https://developers.google.com/identity/protocols/oauth2/web-server#tokenrevoke).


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
Live and billing untouched. A new hosted restore rehearsal is still outstanding;
operator reconciliation and Google production disclosures/demo remain open.

# YouTube public OAuth readiness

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
or Editor of the production Cloud project. The account check above found no property.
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
2. Verify domain ownership and prepare publicly accessible production app and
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


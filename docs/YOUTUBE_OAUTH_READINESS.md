# YouTube public OAuth readiness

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
- No new project was created. Automatic approval review rejected project creation
  as an external resource/quota change requiring explicit owner authorization.
- No live website changes, deployment or credential installation occurred.

## Proposed production setup

Create a separate Google Cloud project named `Rat Race Production`, under the
current account's No organisation parent, without adding billing, inviting users,
or deploying anything. Keep staging separate. Confirm the intended production
project before creating OAuth credentials. The public app name should be
`The Great Spiffo's Rat Race`, audience External, with only the scopes above.

Production homepage and privacy links must describe the actual application and
be publicly accessible. The live construction page is not evidence that these
requirements are met. Verify domain ownership in Search Console with an Owner
or Editor of the production Cloud project. Domain ownership is not yet checked.
Confirm the production callback origin before configuring a client; the current
application route is `/account/streaming/youtube/callback/`.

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

1. Create or identify the separate production project with owner authorization.
2. Verify domain ownership and prepare publicly accessible production app and
   privacy pages, with any website changes separately authorized.
3. Configure production branding, YouTube Data API and client, keeping credentials
   out of documentation and not installing them into live during this work.
4. Record an English demonstration of Connect YouTube, Google consent with app
   name and client ID visible, the connected channel and evidence selection.
   Use an unlisted demonstration video and omit secrets and unrelated data.
5. Review the privacy disclosure, scope justification and Google's submission
   declarations, then submit the production brand and sensitive-scope review.
   No verification submission or policy attestation has been made yet.

The overview also displayed a generic incremental-authorisation advisory.
Current code sends `include_granted_scopes=true`; the advisory alone does not
establish an implementation fault. Recheck it against the final production client.

## Official references

- [Production OAuth policy compliance](https://developers.google.com/identity/protocols/oauth2/production-readiness/policy-compliance)
- [Sensitive scope verification and demonstration requirements](https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification)


# Google production verification preparation

Prepared 29 November 2026. This is a recording plan, not a completed demo or
Google approval. No production credentials, release switches or live content
were changed during preparation. Eury remains connected to staging.

## Verified console inventory

Read-only inspection of Rat Race Production (`top-vial-516118-f2`):

| Field | Observed value |
| --- | --- |
| App name | The Great Spiffo's Rat Race |
| Audience | External, Testing |
| Authorized domain | tgsrr.com, ownership already verified |
| Support email | eurymachus1984@gmail.com |
| Developer contact | dev@sentineltech.co.uk |
| Homepage, privacy and terms links | Blank |
| Logo | Blank |
| Web client | Rat Race Production Website |
| Redirect URI | https://tgsrr.com/account/streaming/youtube/callback/ |
| JavaScript origins | None |

Client ID: `797782299826-eecmbvmct44tm5jda9qmuvbb0qvadmie.apps.googleusercontent.com`.
The client secret remains securely held by the owner and must not appear in
the recording or repository.

## Prepared branding fields

- Homepage: `https://tgsrr.com/`.
- Privacy: `https://tgsrr.com/privacy/`.
- Keep the existing app name, contacts and authorized domain.
- Use the existing rat artwork, not a new identity. The presentation package
  maps its header logo, favicon and social image to DeadRat:
  `deployment/site-presentation/media/2b600970bf5709629af5e970ca20ca947d0b50c1d932e4062862501c9307d9c6.png`.
  Inspected PNG: 32 by 32 pixels, 359 bytes, transparent background.
  The console recommends a square 120 by 120 image under 1 MB. Prepare a
  faithful enlarged export if required at upload, preserving the pixel art.
- Terms URL is optional; do not invent a page or substitute the game's terms
  for this application's terms.

Before saving these links, publish the prepared app description and current
privacy notice at those public URLs under separately approved live scope.
The construction announcement can remain, with registration and intake closed.
Use the current privacy template, not the historical proposed paragraph in
the readiness document.

## Recording script

Use English consent screens and a clean browser window without password-manager
popups. Record the actual production client flow once a suitable callback route
is approved and available. Do not present staging-client consent as production
consent. Do not revoke Eury's existing grant for this demonstration.

1. Show the homepage identity, app purpose and privacy link. Say: "This is an
   unofficial Project Zomboid challenge. Participants may attach video evidence
   to a run. Connecting YouTube is optional."
2. Open the participant connection controls and select Connect YouTube. Show
   the complete Google authorization flow, app identity and expanded scope
   details. Requested scopes are `openid` and
   `https://www.googleapis.com/auth/youtube.readonly`.
3. Explain: "OpenID identifies the connected Google account. YouTube read-only
   access retrieves its channel and recent video metadata for this picker.
   The app cannot upload, edit or delete videos."
4. Complete consent and show the return to the same participant, with the
   correct channel. Keep passwords, tokens and authorization codes out of the
   recording. The public client ID can be shown as supporting console evidence.
5. Open the test submission form, select YouTube and refresh media. Show recent
   videos, thumbnails, titles, publication dates and durations. Select one and
   enter a start/end offset. Use test evidence only; do not submit a real run.
6. Explain the implemented distinction: picker metadata is temporary and
   refreshed or expired; submitted evidence retains the video reference and
   selected offsets. Show the privacy and disconnect controls without
   disconnecting Eury. Simulated revocation tests are supporting engineering
   evidence, not a recording of a real Google revocation.
7. Review the recording for readable consent details, matching app identity,
   scope coverage and accidental personal/secret exposure. Upload only when
   authorized and retain a reviewer-accessible URL for the verification form.

## Outstanding dependencies

Owner decision, 29 November: record on live during the separately authorized
admin-first production rollout, using the production client and existing live
callback. No separate demo environment is needed, and staging credentials stay
separate. Public construction, registration, submission and RR2 gates remain
closed while the authorized admin previews the participant flow and picker.

Per-feature admin preview is now implemented with false-default database flags.
An active signed-in superuser needs Construction's Allow admin preview flag and
RR2's separate flag to reach the picker while both public gates remain closed.
Isolated tests verify that flow, public blocking and callback validation without
a Google token exchange. This is access-policy evidence, not a completed real
production consent recording. Preserve Eury's staging connection and verify the
deployed setup during the separately approved admin-first rollout.

Public homepage/privacy publication, logo upload, full recording and actual
verification submission remain outstanding. No verification readiness claim
is made from the picker acceptance alone.

## Official requirements checked

Google requires a publicly accessible app homepage and linked privacy notice
that explains Google-data handling. See [brand verification](https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification).
Its [demo guidance](https://support.google.com/cloud/answer/13804565?hl=en)
requires the full OAuth flow, complete English consent screen and demonstrated
use of the requested scopes, with the same application identity.

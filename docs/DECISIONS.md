# Decisions

## 2026-12-06 - Trial IPv6 /64 release preview eligibility on staging

Accept exact public IPv4 and IPv6 addresses and strict public IPv6 /64
network addresses. The network admits every device in the subnet to
request-scoped preview eligibility. Ingress proof, per-feature flags,
authentication and permissions still apply. An anonymous preview signup
uses the regular age gate. Signed-in admin and theme previews display the
form without submitting it or calling interactive validation.
This rollout applies to staging.

## 2026-12-04 - Throttle participant and admin password sign-in

Password sign-in shares durable, atomic rate buckets across public,
compact and admin forms. In a fixed 15-minute window, allow 30 attempts
per network and eight per submitted account on that network. Use exact
trusted IPv4 or an IPv6 /64. Give unverified proxy traffic a separate
shared bucket. Hosted client identity requires the authenticated ingress
proof. Return a generic 429 with Retry-After for both known and unknown
accounts. Attempts do not extend the window. Password recovery uses its
own limits. The account-and-network scope avoids cross-network account
lockout and leaves distributed credential attacks a separate concern.
The middleware change falls outside the current web-only deployment
allowlist.

## 2026-12-03 - Gate RR1 rankings with claims and updates

Rat Race 1.0 Leaderboard and Hall of Fame visibility follows the existing
RR1 claims and updates switch, including its Admin preview flag. When
closed, the rankings are hidden in navigation and direct access is
blocked. The rankings remain published in the editor. This supersedes
the earlier decision to show them independently of RR1 intake.

## 2026-12-03 - IP eligibility for release previews

Release-control superusers can enable IP preview for exact public IPv4 and
IPv6 addresses. The master toggle and list start off and empty. A trusted
match qualifies only for existing per-feature Admin preview flags.
Construction preview is also needed while construction is on. The IP
does not supply identity, staff privileges or object permissions. Demo
signup uses the regular age, CSRF, Turnstile, rate-limit and verification
flow. Disable the master toggle to withdraw IP eligibility. Accounts and
sessions follow their ordinary lifecycle.
[Ingress setup and acceptance](PRODUCTION_DEPLOYMENT.md#ip-preview-ingress)

## 2026-12-03 - Standard live website cutover and maintenance

Keep the persistent proxy available during releases. For compatible
releases, prestart candidate web, maintain one worker and select the
candidate only after exact-release readiness. Observe public traffic
through the switch and bounded drain. Additive PostgreSQL migrations
qualify for this path only after locking, data and old/new compatibility
checks. Use expand-contract releases or planned branded maintenance for
incompatible changes, a coordinated writer pause or a disruptive
infrastructure change. Reopen only after full readiness and use a
verified restore when the old release cannot use the current schema.
Release controls and admin previews carry forward.
[Standard deployment process](PRODUCTION_DEPLOYMENT.md#standard-windows-deployment-process)

## 2026-12-03 - Review Workshop mod variants by exact pair

Use the uploader's Steam footer for internal Project Zomboid Mod IDs.
Missing, invalid or conflicting declarations block new requests and require
an uploader correction. Preserve case. Recheck the declaration on submit
and create one review per Workshop ID and Mod ID, with independent votes
and rulings. Keep the Workshop artwork, categories and subscriber cache at
the item level. Group catalogue IDs only when they share an item and ruling.
The List and pinned sections put ruling prose behind accessible info buttons.

Keep old package-level rulings as history. Map only the known official
`3554864233` / `TGSRR` pair and require a fresh review for ambiguous variants.
For RR2, match the latest export's active mods to the current exact rulings.
Missing required evidence, unknown pairs, mismatches and disallowed mods
require a moderator. Other approval checks still apply. A later ruling change
affects subsequent reviews even if the run's mod list stays the same.

## 2026-11-30 - Public YouTube picker, deliberate unlisted links allowed

The API-backed picker offers and caches public videos only. Exclude unlisted,
private and unknown-visibility cached items. Participants may deliberately paste
an unlisted URL as evidence; this is user-supplied evidence, not picker discovery.
Provider checks may validate that supplied ID without adding it to the picker
cache. Private videos are unsuitable. Unverifiable links need moderator review.
The separate Google verification demonstration may remain Unlisted.

## 2026-11-29 - Existing pre-launch live database is disposable

Owner confirmed that the existing live database does not need to be kept.
The first admin rollout may use a fresh baseline without migrating its data.
A temporary coordinated rollback checkpoint is an operational precaution, not a
long-term retention requirement. Current authorization is read-only preflight
and planning only; no reset or deletion is authorized yet. Future live data
created after the rollout remains subject to normal preservation requirements.

## 2026-11-29 - Per-feature superuser preview overrides

- Add an off-by-default Allow admin preview checkbox beside each release
  control: construction, registration, Workshop submissions, RR1 intake and RR2.
- Only signed-in active superusers can use or configure overrides. Staff and
  ordinary participants remain subject to public release gates.
- Construction preview bypasses construction only. Closed RR2 still requires
  its own preview checkbox. Normal permissions and validation remain in force.
- Show an Admin preview: release closed banner and prevent privileged response
  caching. Preview is not a sandbox: permitted actions can write real data.
- Registration preview displays the form without creating an account while
  signed in as the admin. Background publishing and approval services continue
  to obey public release switches; preview does not authorize publication.
- Preserve current public switches and provider connections; stage the new
  controls with all overrides off. Live deployment is separate.

## 2026-11-29 - Record Google consent during admin-first production rollout

- Use the production Google client on live during the separately authorized
  admin-first rollout to record the consent flow and YouTube picker for review.
- Do not create a separate demo environment or replace staging credentials
  merely to record production verification evidence.
- Keep the public construction page and public registration/submission/RR2
  gates closed. An authorized admin needs restricted access to the participant
  flow, picker and OAuth callback for the recording.
- That admin access is an intended rollout requirement, not verified current
  behavior. First inspect and test construction-mode access and the callback on
  staging, including rejection of anonymous and ordinary participant access.
  Check the separate RR2 gate as well; admin access must not imply public intake.
- Public app-description/privacy disclosures required for Google remain a
  separate limited publication step. No live change is authorized by this note.
- Keep Eury's existing staging connection intact during these checks.

## 2026-11-29 - Separate YouTube picker cache from submitted evidence

- Refresh or expire titles, thumbnails and other API metadata in the picker
  cache as required. Do not copy that metadata permanently into submissions.
- Submitted YouTube evidence retains only the video ID, participant-selected
  start/end timestamps and participant notes. Construct watch/embed URLs when
  needed rather than storing duplicate URLs. Apply this to revision snapshots too.
- Do not add automatic expiry or periodic revalidation of submitted video IDs.
  Treat them as submitted evidence references, separate from the picker cache.
- Preserve run results and review outcomes when cleaning picker data. Existing
  account-data requests and evidence-retention rules remain separate concerns.
- This is the owner's agreed implementation design, not a claim of explicit
  approval or an ID-specific exemption from Google. Earlier audit wording that
  treated submitted IDs as necessarily requiring refresh/deletion is superseded.
- Implemented and verified on staging in `58e66c99`. Staging had no
  submitted evidence to normalize. Live deployment remains separate.

## 2026-11-28 - Workshop reviewer ownership at launch

- Eurymachus will handle Workshop mod reviews initially.
- Additional reviewers will sign up themselves, after which the owner will
  assign their reviewer roles. Their onboarding does not block initial review
  coverage by the owner.
- This records Workshop review responsibility only. It does not grant roles,
  create accounts, enable submissions or change live.

## 2026-11-28 - Launch Workshop catalogue with the required mod only

- Start the public catalogue with the official required Workshop item
  `3554864233` only. Do not import a starting list of other mod rulings.
- Participants may submit other mods for review when Workshop intake opens;
  submission does not itself approve a mod for use in Rat Race 2.0.
- The catalogue policy applies to RR2; RR1 retains its existing rules.
- This settles the initial catalogue contents. Reviewer ownership and public
  opening remain separate decisions. No release switches or live changes are
  authorized by this documentation decision.

## 2026-11-28 - Required Workshop mod applies to Rat Race 2.0 only

- The owner confirmed Workshop item `3554864233` is the correct official mod.
- It is required for Rat Race 2.0 runs only. Rat Race 1.0 retains its existing
  rules; the RR2 catalogue policy does not impose new requirements on RR1.
- Required-mod card and expanded catalogue guidance must state this edition
  boundary explicitly. This decision does not activate RR2 or authorize live changes.

## 2026-11-27 - Deploy live administration before public opening

- The first live phase makes authorized admin access available while the public
  construction page remains up. Public intake and publishing stay disabled.
- Configure live integration credentials in the superuser admin, then connect
  Steam, prepare and decompile the game reference, and import/review game data.
  Live has no provider configuration to migrate; do not copy staging credentials
  or records. Bootstrap database/signing/encryption secrets remain host-managed.
- Public opening is a separate owner-authorized step after administration-side
  setup and acceptance are complete. Existing RR 1.0 handover and RR 2 activation
  gates still apply. Application deployment alone does not open public access.
- The procedure is recorded in PRODUCTION_DEPLOYMENT.md and
  FIRST_RELEASE_READINESS.md. This decision authorizes documentation, not live
  execution or deletion of existing production data.

## 2026-11-26 - Accept local-only backup risk for initial launch

- The owner explicitly accepts that loss of OSWALD or its storage could lose
  both application data and local backups. Off-host backups and recovery from
  them are future improvements, not initial launch blockers.
- Keep protected local backups, verified restoration and visible failure/stale
  backup checks. This acceptance does not imply protection from host/disk loss.
- Authorize automatic local backups and failure checks on staging only.
  Live remains untouched; retention deletion is not part of this work.

## 2026-11-26 - Show participants only their pending mod submissions

- Add "Your mods awaiting review" to the participant dashboard, showing only
  that participant's pending submissions. Hide the section when empty.
- Remove each submission from this section once a final ruling is made.
  Notifications carry the result and public reason; the catalogue shows the
  current ruling. Do not duplicate allowed/disallowed history on the dashboard.
- Keep the full pending queue, reviewer votes and internal discussion private
  to authorized reviewers. This provides receipt and progress visibility without
  presenting unreviewed mods as endorsed.

## 2026-10-11 - Adopt numbered challenge editions

- The Great Spiffo's Rat Race remains the overall brand. Rat Race 1.0 and
  Rat Race 2.0 are official edition names; a future edition may be Rat Race 3.0.
- Rat Race 1.0 is still running. Rat Race 2.0 is in development. Each edition
  has separate standings. A new edition means a deliberate new challenge
  ruleset and competition, not a routine fix, game build or channel change.
- Replace public Legacy/Unstable challenge labels with Rat Race 1.0, and
  Stable-era challenge labels with Rat Race 2.0. Technical game-channel names
  and internal legacy identifiers retain their existing meanings.
- Spreadsheet handover is not challenge closure. Active 1.0 runs can continue
  through the existing claim, evidence submission and moderation journey.
- This supersedes earlier affectionate-era naming and archive/final wording.


This file records settled project decisions so they do not need to be repeatedly
reconstructed. Add new entries briefly, with the date and reason.

## 2026-07-13 — The repository covers the whole challenge

The existing Workshop repository will encompass the Project Zomboid mod and the
wider Rat Race platform. Project-level website and documentation files will live
outside `Contents/`.

## 2026-07-13 — Preserve the Workshop boundary

Only Project Zomboid Workshop deliverables belong under `Contents/`. The PZ
publisher uploads `Contents/` as item content and handles the root `preview.png`
and `workshop.txt` separately.

## 2026-07-13 — Updates are cumulative snapshots

Participants will paste an encoded update code into the website. Each update is a
self-contained snapshot containing the run's data from its beginning through the
current point, including per-in-game-day aggregate deltas and relevant current or
lifetime tables. Updates are not declarations that a run has finished.

## 2026-07-13 — Start with a Participant Registry

The first website milestone is verified participant registration and nickname
reservation. Report ingestion, moderation, leaderboards, and analytics are later
milestones.

## 2026-07-13 — Use a documented, self-hosted web stack

The website will be a single Django application backed by PostgreSQL and packaged
with Docker Compose. Production will run in an isolated Ubuntu Hyper-V virtual
machine on the existing OVH dedicated server. Microsoft 365 will provide ordinary
transactional email. Cloudflare's free DNS, Tunnel, HTTPS, and Turnstile services
are planned once the final domain is chosen.

Documentation, reproducible setup, backup and recovery instructions, and a
plain-language operator guide are completion requirements rather than later work.

## 2026-08-01 - Use tgsrr.com as the public domain

The project has purchased `tgsrr.com` through Spaceship.com. Spaceship is the
domain registrar, and its website is the current place to manage DNS records and
other domain settings. This settles the previously pending public-domain choice
and supersedes the earlier assumption that Cloudflare would necessarily provide
authoritative DNS. Hosting, HTTPS, traffic protection and other production
services remain separate deployment decisions.

## 2026-07-13 — Qualify the word “official”

The website and mod are official to The Great Spiffo's Rat Race community
challenge. They are not official Project Zomboid or The Indie Stone products.
Public wording must make that distinction clear and avoid implying endorsement.

## 2026-07-14 — Participants are permanent login accounts

Signup creates a participant with a public nickname, private email login, and
securely hashed password. Verification activates the account. Administrators may
promote that same account to Workshop Mod Approver, Run Submission Approver,
Moderator, or Challenge Administrator and
thereby grant scoped `/admin/` access. Signup never grants staff or superuser
privileges automatically.

## 2026-07-15 — Closed accounts retain anonymous challenge history

Processing an approved account-closure request removes the participant login and
personal identity. Future `Run.participant` relationships are nullable and use
`SET_NULL`, preserving each run independently without combining former
participants. Detached runs display as `Former Rat Racer`, have no participant
profile link, and may remain in anonymous aggregate statistics. A closure receipt
retains only a random reference and request/process timestamps. This supersedes
the briefly considered shared Redacted-account design.

## 2026-07-15 — Sentinel Tech Ltd operates the challenge website

Sentinel Tech Ltd is the data controller for The Great Spiffo's Rat Race
challenge website and its participant data. Privacy and account-data enquiries
use `support@tgsrr.com`.

## 2026-07-15 — Use a documented participant-data retention schedule

Sentinel Tech Ltd will apply the retention schedule in `docs/RETENTION.md`.
Identifiable information has finite, purpose-based periods; genuinely anonymised
challenge history and non-personal closure receipts may be retained indefinitely.
The schedule is reviewed at least annually and when the platform's purpose or
processing changes.

## 2026-07-15 — Use contract, legitimate interests, and legal obligation

Core participant-account and challenge services use contract as their lawful
basis. Security, abuse prevention, moderation, validation, challenge integrity,
essential logs, and anonymisation use legitimate interests subject to the
assessment in `docs/LAWFUL_BASES.md`. Applicable compliance processing uses
legal obligation. Consent is reserved for genuinely optional future processing.
Privacy-notice acknowledgement is recorded as acknowledgement, not consent.

## 2026-07-15 — Keep operator identity in environment-backed settings

Public legal/operator details are deployment configuration, not participant
data or routinely editable site content. Django exposes central `SITE_*`
settings to templates, with version-controlled development defaults and
environment-variable overrides for production. Sentinel Tech Ltd's verified
Companies House number is `10998950`.

Reusable approved brand vocabulary follows the same configuration path: full
and short titles, tagline, welcome message, former-participant label, and Indie
Stone disclaimer. Longer editorial and policy content remains version-controlled
or becomes deliberately administrator-managed content in a future data model.

## 2026-07-15 — Manage reusable branding through a singleton backend record

Reusable presentation vocabulary is editable through one non-deletable Site
Branding record. Environment-backed values remain safe defaults, while database
values update rendered pages immediately. Superusers inherit access normally;
the Branding Administrator group grants scoped view/change permissions and no
participant-management access.

## 2026-07-15 — Complete UK rights and complaint information before visual branding

The participant privacy notice describes access, correction, erasure,
restriction, portability, objection, the normal one-calendar-month response
period, and the UK ICO complaint route. The operator procedure is documented in
`docs/PRIVACY_REQUESTS.md`.

The next product milestone is the front-end visual brand and signup-launch
experience. Run/report ingestion is deliberately deferred until Project Zomboid
B42 Stable and the challenge rules are finalised.

## 2026-07-15 — Use self-declared 18+ participation eligibility

Participation is limited to people aged 18 or over. Signup requires a clear
self-declaration and records its timestamp and policy version. This is an
eligibility acknowledgement, not age verification. The website does not collect
dates of birth or identity documents; accounts reasonably believed to belong to
an under-18 participant may be disabled and investigated or removed.

## 2026-07-15 — Use structured, backend-managed visual themes

Visual styling is managed as reusable Website Theme records, with one active
theme selected by Branding. Authorised branding administrators can edit
validated design tokens, privately preview a theme on the real signup page,
duplicate it, restore supplied presets, and activate an approved result. The
system does not accept arbitrary administrator-authored CSS. This supports safe
experimentation now and a clean hand-off to professional designers later.

## 2026-07-16 — Keep brand and editorial wording out of public templates

Reusable challenge identity, homepage introduction, joining steps, calls to
action, and participant terminology are managed through the singleton Branding
record with environment-backed defaults. Themes control presentation only.
Generic interface instructions, validation messages, accessibility labels, and
administrative controls remain version-controlled application text.

## 2026-07-16 — Run updates require explicit human approval

The blanket human-approval requirement below is superseded by the 2026-09-11
decision, "Separate submission reviews, audits and challenge runs". Immutable
evidence, baseline protection and transactional application remain required.

Each encoded upload is an immutable, complete cumulative snapshot identified by
the mod-generated run ID. Uploading and decoding a snapshot must not add to,
replace, or otherwise alter canonical approved run data.

The review system compares a pending submission with the latest approved
snapshot for the same run. Previously approved daily data that has changed must
be prominently highlighted alongside other validator findings, including
whether the run was opened in debug mode. Validators classify and explain
findings for moderators; they never approve submissions automatically.

Only an authorised moderator's explicit approval applies a submission to the
canonical run data. Denied, invalid, older, duplicate, and superseded
submissions remain immutable audit records and do not become comparison
baselines. Approval and denial record the moderator, timestamp, and decision
reason, and applying an approval must be transactional.

## 2026-08-03 - Limit active runs per participant and challenge mode

Each Challenge Mode owns a configurable maximum number of active runs per
participant, defaulting to one. The limit counts active run identities, whether
their first submission is pending or approved. A later submission for the same
active run is an update and does not consume another slot.

A participant may deactivate their own active run without moderator review.
Deactivation is irreversible: the run becomes Abandoned, any pending submissions
for it are declined, later exports for that run ID are rejected, and its active
slot becomes available immediately. The participant interface must show an
explicit confirmation warning before applying this action.

## 2026-08-25 - Let validated terminal submissions release active-run slots

The active-run limit uses the latest structurally valid reported lifecycle while
moderation is pending. A run whose latest valid export reports death does not
consume an active slot, so the participant may upload a new active run without
waiting for the terminal submission to be reviewed. Approval remains the sole
authority for the official lifecycle, rankings, and historical presentation.

Challenge Modes configure the maximum active runs and maximum pending deceased
runs per participant. Pending deceased runs are unlimited by default. A scoped
participant and challenge-mode override may narrow either limit, must retain a
moderation reason, may expire, and records the administrator who set it. An
active run cannot be approved while an earlier terminal submission remains
unresolved or doing so would exceed the participant's approved active-run limit.

## 2026-09-01 - Correct submission evidence without replacing the export

A participant may revise the stream evidence attached to a submission while it
is still in the moderation queue. The tracker export, checksum, event ledger,
run identity, and submission identity remain immutable. Every effective
evidence snapshot is retained as a separate revision in chronological order.

Moderators may place the oldest unresolved submission into Awaiting Evidence
with a required explanation. The participant receives a notification linking
directly to the evidence update page. Updating evidence returns the submission
to Received and refreshes its automated evidence assessment. The unresolved
submission continues to block later submissions for the same run until it is
updated and reviewed.

Participants may also correct evidence proactively from their pending run on
the account dashboard. Approved and declined submissions remain locked.
Declining a submission is a decision about that submitted snapshot, not an
invalidation of the run identity.

Approval must independently enforce the immutable approved event prefix. A red
blocking assessment cannot be approved, and an export older than the newest
submitted snapshot is rejected before entering the queue.

## 2026-07-17 - Use a constrained, reusable page system

Public editorial content will evolve through backend-managed Pages assembled
from ordered, approved section types. Editors may change content, order sections,
and hide sections, but cannot enter arbitrary HTML, CSS, or JavaScript. Responsive
layout and accessibility remain responsibilities of the version-controlled
section templates.

The existing homepage is the first managed page and is seeded automatically from
the previous Branding content without changing its public presentation. Branding
retains global identity, theme selection, and shared terminology. Page-specific
copy belongs to Pages. The old homepage fields remain temporarily as migration
and startup fallbacks, but are no longer presented in the Branding editor.

Signup, authentication, participant accounts, privacy, and administration remain
structured application screens rather than editable page-builder content. The
architecture should favour reuse by future Sentinel Tech websites, while new
components are added only for proven Rat Race requirements rather than attempting
to build a general-purpose WordPress replacement now.

## 2026-07-18 - Keep brand images optional and deployment-specific

Branding provides separate managed slots for a header logo, favicon, social
sharing image, homepage feature image, and decorative background image. Every
slot has its own enable switch, so an uploaded asset can be hidden without being
deleted and the public website always retains a text or theme fallback.

Uploaded files live in deployment media storage and are not committed to Git or
silently reused by another website. This keeps the reusable website framework
generic and makes the Rat Race operator responsible for supplying only assets it
is entitled to use. Media storage must be persistent and included in deployment
backups.

The Rat Race footer includes configurable acknowledgement text and an external
link to The Indie Stone's terms. This is distinct from the non-affiliation
disclaimer and may be disabled or changed through Branding if the applicable
terms or attribution wording change.

## 2026-07-18 - Manage uploaded images through a reusable media library

Uploaded website images are reusable records with a friendly editable name and
their original filename retained as metadata. Administrators choose existing
images for Branding rather than uploading a separate copy into every image slot.
The Branding image picker supports immediate validated multi-file upload with
per-file previews and feedback. Assigning a selected image to Branding remains a
normal saved form change. Images that are currently in use cannot be deleted.

## 2026-07-18 - Keep operational website settings superuser-only

Deployment-wide safety limits belong in a singleton Website Settings record
rather than being duplicated in templates or JavaScript. These settings are
available only to superusers under Website Administration because changing them
affects every editor and may alter storage, performance, or security exposure.

The maximum individual image upload size is the first managed setting. Browser
feedback and server-side validation both use the same stored value, with a
10 MB fallback while the database is unavailable during initial setup.
## Branding image presentation controls

- Uploaded images remain reusable source assets. Visual adjustments are stored as branding configuration and do not modify the original files.
- Background images support opacity, theme overlay, saturation, brightness, contrast, position, scale and fixed or scrolling placement.
- Homepage feature images support crop or contain fitting, standard, natural, short, tall or custom heights, and a selectable focal position.
- Existing sites retain the previous presentation by default: a covering fixed background, 28% theme overlay, neutral filters, and a feature image constrained to a maximum height of 24rem.

## 2026-07-19 - Compose pages from responsive sections and approved blocks

The public page system uses a constrained hierarchy: a Page owns publishing,
navigation and its default content width; ordered Sections may override that
width and select an approved responsive column layout and background treatment;
Blocks provide content inside those sections. Application features such as
signup, accounts, submissions and leaderboards remain code-controlled components
that may be placed by approved section types rather than recreated by editors.

Pages support narrow, standard, wide and full-width content. Sections may inherit
that setting or override it, and may extend their background to the viewport
edges while keeping their content constrained. Column layouts automatically
collapse to one column on small screens. This gives editors meaningful layout
control without exposing arbitrary HTML, CSS, absolute positioning or a fragile
freeform canvas.

The existing Section Item records are the first reusable block type and remain
compatible with the seeded homepage. Future block types should be added only
when a real content need is identified and must provide safe validation,
responsive rendering and accessible markup in version-controlled templates.

## 2026-07-21 - Pages own managed public navigation

Public editorial navigation is configured with the Page records it represents:
each published page may supply a navigation label, visibility, and order. Managed
pages use `/pages/<slug>/`, protecting code-controlled application routes from
editable slug collisions. Home remains at `/` and cannot be deleted or renamed.
Sign-up, authentication, and participant-account controls remain code-controlled.

Superseded by the hierarchical navigation decision below.

## 2026-07-21 - Separate page addresses from hierarchical navigation

Page content, canonical public addresses, and menu placement are separate
concerns. Pages use editable root or nested paths, while Navigation Items form
an ordered tree of links and non-clickable headings with a maximum depth of
three. The public menu provides desktop dropdowns and explicit mobile expansion.
Application routes are reserved and always take precedence over managed paths.
Legacy `/pages/<slug>/` links permanently redirect to canonical Page addresses.

## 2026-07-24 - Separate website identity from streaming connections

A Participant is the enduring Rat Race account. Twitch and YouTube are optional
connected streaming identities owned by that account, and a participant may
connect either or both. Provider email matches must never silently merge local
accounts.

The first integration milestone is channel linking and selection of recent
stream evidence for submissions. Twitch or Google alternative sign-in may follow
after linking, unlinking, collision handling and recovery behaviour are proven.
Google is the authentication provider for YouTube, so public wording distinguishes
**Continue with Google** from **Connect YouTube**. Full requirements and the
intended implementation order are recorded in `docs/STREAMING_INTEGRATIONS.md`.

## 2026-07-24 - Versioned Project Zomboid catalogue

Stable identifiers in run exports remain immutable evidence. Human-readable
names, typed metadata, icons, aliases and game-version applicability live in a
separate website catalogue and may be corrected without rewriting submissions.
Unknown or ambiguous identifiers remain visible and are never guessed.

The administrator portal exposes this data under **Project Zomboid Catalogue**.
A scoped **Zomboid Integration** role may maintain it without participant or
website-configuration permissions. The catalogue schema is recreated by Django
migrations, while the maintained Build 42.19 baseline is stored as versioned
JSON and imported idempotently with `manage.py import_zomboid_catalogue`.

## 2026-07-28 - Import typed catalogue data from the installed game

The common Catalogue Entry is deliberately a lean versioned identity and
resolver layer. It owns kind, stable ID, display name, version applicability,
activation and shared presentation identity. Kind-specific classification and
gameplay metadata belong to one-to-one detail records; aliases and assets remain
shared relationships. A detail table is added when a kind has meaningful
structured metadata, not merely to mirror every possible kind.

Traits, occupations, skills, animals and Rat Race deliverables currently have
typed detail records. In particular, Project Zomboid's internal skill parent is
stored as the skill's `category` on Skill Details rather than as a generic
Catalogue Entry category or a misleading website `parent_skill_id`.

`manage.py import_pz_catalogue --game-version <version>` reads Project Zomboid's
generated character definitions, English translations and decompiled perk
registration data from an explicitly selected installed build. It updates the
catalogue idempotently and never infers a display identity from an image
filename. Every discovered icon receives a deterministic asset relationship.
Loose source images are copied into managed deployment media; texture-pack-only
art retains its exact PZ texture key until an approved pack-extraction or
supplied-asset workflow exists. Contextual screenshots remain editorial media,
not automatically guessed catalogue icons.

## 2026-07-28 - Keep animal evidence raw and taxonomy website-owned

The mod exports Project Zomboid's authoritative raw animal type without
normalising its species or life stage. The website catalogue maps known raw
identifiers to a display name, stable species identity and optional life stage.
This permits species- and stage-based presentation without changing historical
evidence or the export contract.

Unknown and modded animal identifiers remain valid raw evidence and resolve as
unclassified; the website must not guess a species from an unfamiliar name.
The maintained Build 42.19 catalogue initially includes the known baby-animal
identifiers `rabbitkit`, `chick`, `lamb`, `piglet` and `calf`.

## 2026-07-28 - Keep Steam authentication outside the web process

The authoritative catalogue source is a full authenticated Project Zomboid
installation maintained by a restricted host service account. SteamCMD's cached
login session remains in its protected `config.vdf`; Steam passwords, Steam
Guard codes and persistent login material are never stored in Django or Git.

The super-admin records source health and auditable update jobs and receives
notifications for build changes, failures and required reauthentication.
An HTTP admin action and the scheduler may only enqueue an auditable update job.
A separately supervised worker claims jobs and runs SteamCMD through fixed
host-side arguments. Duplicate queued/running work is suppressed. Updated game
files produce a reviewable catalogue proposal rather than silently changing
live catalogue presentation.

## 2026-07-24 - Use official streaming-provider brand assets

Streaming-channel rows and provider-specific actions use the supplied official
Twitch Glitch and YouTube icon PNGs rather than approximate glyphs. Both assets
retain their original transparent source canvases. CSS presents them through
fixed-width icon slots and crops the YouTube canvas at display time, keeping row
labels and actions aligned without modifying the source artwork.

## 2026-07-25 - Link Discord as an optional identity

Discord is an optional connected identity, not an alternative Rat Race account
or a streaming-evidence provider. The first milestone requests only Discord's
`identify` OAuth scope and stores the immutable Discord user ID, current display
metadata, and encrypted OAuth credentials. It does not install a bot, inspect
servers, request email access, or silently merge participant accounts.

## 2026-07-25 - Use one persistent Save action in administration

Backend editing forms expose one action labelled **Save**. Its contract is to
save the current record and continue editing it, including when the record is
first created. The alternative Django admin actions **Save and add another**,
**Save and continue editing**, and the redirecting plain **Save** are not shown.
Save is disabled when the displayed state matches the saved state, activates
when a change is made, and returns to disabled after a successful save.
Purpose-specific workflow actions such as approving or declining a submission
remain distinct from ordinary form saving.

## 2026-07-25 - Map raw challenge evidence on the website

The mod exports the exact Project Zomboid challenge ID and game-mode name as
objective evidence inside the format-3 schema-1 projection. It does not classify
a run as official or unofficial. The website owns editable challenge-mode
display names, aliases, ordering, activation, and grouping.

Every submission preserves the raw challenge evidence and an optional mapping to
a managed Challenge Mode. A run separately preserves its first reported
challenge evidence and the current approved snapshot. Unknown IDs are accepted
and shown as unmapped. When an existing save exposes an empty ID, the website may
map its exact game-mode name while preserving the empty raw ID; exports predating
the entire field remain legacy/unspecified.
Changing challenge ID during a run is a dangerous review finding and prevents
approval. Submission moderation, run eligibility, challenge mode, and lifecycle
remain separate concepts. The existing run approval label is **Verified**, not
**Official**, reserving official/unofficial for a future organiser-owned
eligibility decision.
## 2026-07-25 — Live participant notifications

- Notification rows in the database remain authoritative.
- ASGI Server-Sent Events carry only a `notifications-changed` invalidation;
  browsers then fetch the authenticated JSON summary.
- A visible signed-in page falls back to a 60-second summary poll if SSE is
  unavailable, so missed live delivery does not lose notifications.
- Toasts show the notification title but not its message body. Initial page
  loading does not raise a toast.
- WSGI remains supported for ordinary requests but the live endpoint refuses to
  hold a WSGI worker. Local and live SSE operation uses
  `config.asgi:application`.
- The initial database-checking stream is limited to local/small single-process
  use. Multi-worker production requires a shared event bus such as Redis.
# Website-triggered decompilation uses validated immutable outputs

- The super-admin website queues decompilation; the web process does not run
  Java or Vineflower inline.
- A separately supervised operations worker runs a pinned Vineflower release.
- Every result is written to a new build/job directory and validated before the
  reference source points to it. The previous output remains available for
  rollback.
- The installed Steam build and active decompiled build are tracked separately,
  making a required rebuild explicit after a game update.
- The decompiler JAR is provisioned and checksum-verified on each host rather
  than committed to Git.

## 2026-07-29 - Keep destructive run-data reset explicit and isolated

Pre-launch contract changes may invalidate all development run records. A
superuser-only System Operations danger zone may therefore purge the complete
run-data graph after an exact typed confirmation. The transaction removes
challenge runs, their immutable submissions, and submission-category
notifications together. It must not remove participants, authentication data,
platform integrations, challenge configuration, catalogue data, website
content, or site configuration. This is an explicit maintenance operation, not
a normal run-moderation bulk action.

## 2026-07-29 - Reconcile catalogue artwork after approved imports

- Installed Project Zomboid data remains authoritative for catalogue identity,
  typed details and deterministic texture keys.
- Approving a reviewed catalogue snapshot queues PZwiki artwork reconciliation
  in the existing background operations worker; HTTP requests do not perform
  network downloads.
- PZWiki is the presentation authority for supported catalogue artwork,
  including traits, occupations and item artwork such as weapons, tools, books
  and magazines. Missing artwork is reported rather than guessed.
- Asset records keep the authoritative game texture evidence separate from the
  provenance of the image currently served. A packed texture reference records
  that the game asset exists but does not displace a usable PZwiki image.
- Project Zomboid updater runs record unpacked or packed game provenance but do
  not replace PZWiki presentation artwork. The PZWiki reconciliation may replace
  provisional game-sourced presentation files. Manual overrides remain
  protected and require an explicit administrator decision to replace.
- The reconciliation may be queued automatically after catalogue approval or
  manually from the Project Zomboid reference source admin page. Shared Wiki
  filenames are downloaded once per run and reused across matching entries.
- Catalogue approval and artwork enrichment use separate records. Catalogue
  import reviews record only the reviewed game-data decision. Each PZWiki
  reconciliation is a dedicated background job with its own trigger, requester,
  lifecycle timestamps, status and summary. A wiki failure is visible and
  retryable without changing or rolling back the approved catalogue review.

## 2026-07-29 - Model Project Zomboid items by evidence and capabilities

- Every Project Zomboid item is one `item` catalogue entry identified by its
  exact full item type, such as `Base.BoneClub`.
- `ItemDetails` owns item-specific data; the shared catalogue entry remains the
  lean identity, version, alias and asset lookup layer.
- Exact Project Zomboid `DisplayCategory` identifiers resolve through the
  dedicated `ItemDisplayCategory` table, which owns their translated display
  names. Items reference those records rather than copying category strings.
- A deterministically identified weapon skill references the existing
  `SkillDetails` record. Unknown or insufficient weapon evidence leaves the
  relationship empty; it is never guessed from a display label.
- Exact generated item fields are retained as raw evidence. Website
  capabilities are deterministic interpretations of that evidence and may
  overlap: an item can simultaneously be a tool and weapon, and literature can
  additionally be a book or magazine.
- Separate weapon, tool, literature or collectible catalogue entries are not
  created for the same item. Future presentation and statistics query item
  capabilities and detailed fields instead.
- Better Item Info is a useful behavioural reference, but the website derives
  its catalogue from the installed Project Zomboid definitions rather than
  importing another mod's authored output.

## 2026-07-30 - Keep public navigation available on long pages

- The desktop navigation and account controls form a sticky full-width bar at
  the top of the viewport once the page header scrolls away.
- On compact layouts the hamburger, account, and notification controls remain
  together in a sticky bar.
- On compact guest layouts, labelled Sign In and Sign Up actions sit directly
  beside the hamburger. The expandable navigation contains only managed site
  links.
- The compact bar hides when the reader scrolls down and returns when they
  scroll up, reducing obstruction without making navigation hard to recover.
- An open navigation, account, or notification panel keeps the compact bar
  visible so active interaction is never dismissed by incidental scrolling.
- Reduced-motion preferences disable the bar transition.

## 2026-07-30 - Separate public event visibility from participant analysis

- The landing page, a top-ten summary, the current leaderboard, and the Mods
  catalogue are publicly visible. These views help
  spectators follow the event and prospective participants understand it
  before creating an account.
- The public leaderboard shows each participant's active personal best. Runs
  that are inactive are not valid for the current leaderboard, and the website
  does not maintain separate current leaderboards for active and inactive runs.
- Signed-in participants may browse a filterable historical view containing all
  runs, including inactive runs.
- Individual run data, detailed statistics, and analytical charts are available
  only to signed-in participants.
- Future record notifications are opt-in website notifications, not email. A
  participant may be notified when someone exceeds a previous Rat Race record.
- Live Rat Race stream or channel embeds remain a possible public feature, not
  a settled requirement.

## 2026-07-31 - Register code-managed pages alongside editorial pages

- The Website Content administration area distinguishes editorial Pages from
  Code-managed Pages.
- A Code-managed Page represents a stable application route whose templates,
  queries, access control and behaviour remain implemented in version-controlled
  code. Administrators do not recreate or edit that functionality as page
  content.
- Each registered route has a stable code key, display identity, description,
  availability state and code-enforced audience such as public, signed-in
  participant or staff. Administration may not weaken its security boundary.
- Navigation placement remains separate from page availability. A Navigation
  Item may target either an editorial Page or a registered Code-managed Page,
  while address-driven destinations such as an individual run need not appear
  in navigation.
- Known application routes are installed deterministically so their registry
  records cannot drift from the routes implemented by the website.
- This registry is the foundation for replacing the current test navigation
  with the launch information architecture.

## 2026-07-31 - Use permanent team voting for mod policy

- Mod review is a permanent team workflow used for both the historical mod list
  and future participant requests submitted with a Steam Workshop link.
- The active official policy uses the concise states `Allowed`, `Disallowed`
  and `Pending review`. The active game is implied, so these states are not
  labelled Stable in ordinary administration or public presentation.
- Every imported historical mod separately records its `Previous Unstable
  ruling` as `Allowed`, `Disallowed`, `Not reviewed` or `Unknown`. This is
  provenance for reviewers, not the current official ruling.
- An optional `Unstable ruling notes` field may preserve a known historical
  reason without changing the active ruling.
- Eligible team members vote `Allow`, `Disallow` or `Discuss`. Not voting is
  sufficient when a team member does not wish to take a position, so there is
  no separate Abstain vote.
  Individual votes and reasons remain attributable. Rejections and requests for
  discussion should include a concise reason.
- Voting produces a recommendation and disagreement queue. It does not directly
  change public policy. An authorised reviewer records the final ruling,
  reviewer, timestamp and rationale after considering the team result.
- The final reviewer may start from a reusable Allowed or Disallowed public
  rationale template. Its text is copied into the ordinary rationale field for
  review and editing, and the confirmed wording is stored rather than a template
  identifier. Public wording references policy and does not expose individual
  votes or internal discussion.
- The public Mods page exposes only the active official ruling and appropriate
  public rationale. It is one searchable catalogue with ruling filters for
  Allowed and Disallowed rather than separate pages. Individual votes, internal
  discussion and historical Unstable provenance remain team-facing.
- Only mods explicitly listed as `Allowed` or `Required` may be used in a Rat
  Race run. `Disallowed` and unlisted mods cannot be used. Cosmetic or
  quality-of-life characteristics guide review decisions but do not exempt an
  unlisted mod from review and publication in the catalogue.
- A `More Info` action opens an in-page rules modal. It explains that an eligible
  mod must be purely cosmetic and must not provide information unavailable in
  the unmodded game, using generalised examples without linking to individual
  Workshop items.
- The official TGSRR mod is a distinguished `Required` entry. It remains pinned
  above the ordinary mod results and is visually highlighted so participants do
  not mistake it for an optional Allowed mod.
- Selected `Allowed` mods may also carry a separate `Recommended` flag. They
  appear in a curated section above ordinary mod rulings and are not duplicated
  in the results below. Recommended is presentation guidance, not an additional
  official ruling, and a Disallowed mod cannot remain recommended.
- The Mods page has a `Submit for review` action at the top right. It opens an
  in-page modal where a participant enters a Steam Workshop item ID and a
  required `Reason for adding this mod`.
- Before submission, the website validates the Workshop ID format, confirms the
  item exists through Steam, and checks the local catalogue for an existing
  Allowed, Disallowed or pending record. Existing rulings are shown instead of
  creating a duplicate request.
- A valid new request enters `Pending review` and the permanent team voting and
  authorised final-review workflow. Participant submissions never publish an
  Allowed or Disallowed ruling directly.
- The modal has a clear Submit action and reports field, Steam-validation and
  duplicate errors without discarding the participant's entered reason.
- Existing mods should be imported with their historical provenance before
  ratification. The voting interface was subsequently reprioritised and
  implemented on 1 August 2026.
- On 1 August 2026 the approval journey was reprioritised. The existing mod table
  remains temporary development and import data and will be wiped before the
  completed workflow is tested from a clean state.
- Approval authority is split into two named roles. `Workshop Mod Approver`
  grants access to the mod queue and team voting but not final publication.
  `Run Submission Approver` grants access to review, approve and decline run
  submissions but does not grant mod-voting authority. The former generic
  `Approver` role is retired and receives no permissions after role bootstrap;
  its members must be deliberately assigned to the appropriate scoped role.

## 2026-08-04 - Import the Rat Race 1.0 handover datasets after deployment

- The Rat Race 1.0 Leaderboard and Rat Race 1.0 Hall of Fame are separate public views of
  one legacy run per historical participant. The Leaderboard shows the current
  approved submission for active runs. The Hall of Fame shows the best approved
  submission across all legacy runs.
- The spreadsheet handover date has not yet been selected. Production may therefore be
  deployed with an empty legacy dataset and populated later through a protected
  super-admin import screen.
- The importer accepts two CSV exports, validates both without changing public
  data, presents row counts, merged-run counts and warnings, then requires an
  explicit confirmation before replacing the imported dataset.
- Rows are merged by a normalized historical participant name. A participant
  present in the Rat Race 1.0 Leaderboard begins Active. A Hall-of-Fame-only record
  begins Inactive. Team-controlled lifecycle changes remain separate from the
  imported results.
- Imported streaming-channel or source-link columns are ignored and never
  stored. Until a future claim is approved, the historical participant name is
  displayed. After approval, the current participant nickname and their chosen
  primary streaming channel provide public identity and channel linking.
- Each imported result is retained as an approved legacy submission. The
  import record preserves the original CSV texts, filenames, hashes, preview,
  uploader and import time for auditability.
- Historical Unstable data remains separate from verified website
  `ChallengeRun` and `RunSubmission` records. Missing exports, character names,
  event ledgers and review timestamps must not be invented.
- The claim and participant legacy-submission journeys are implemented alongside
  the importer; active Rat Race 1.0 runs can continue after handover.
- An authenticated participant may submit one legacy run claim for team review.
  Claim details are immutable in administration and reviewed through explicit
  Approve or Decline actions rather than a generic edit form. Decline requires a
  retained reason; both decisions record the reviewer and time and notify the
  participant. Approval links the historical run to the current participant,
  after collision checks prevent either side from being linked elsewhere.
- Participants with a pending or declined claim see that state on their
  dashboard. An approved claimant instead sees a dedicated Rat Race 1.0
  panel below a clear edition divider. It shows one result: the current
  Leaderboard submission when the legacy run is Active, or the Hall of Fame
  best when it is Inactive or Deceased. A lifecycle tag identifies that state.
  These Unstable results remain visually and logically separate from verified
  Stable runs.
- Legacy ranking tables show the Claim column only while the signed-in
  participant may still need the claim journey. Once an approved claim or linked
  legacy run exists for that participant, the entire Claim column and its
  controls are hidden.
- Legacy ranking tables label approval provenance as `Last approved`, not
  `Last verified`. Imported results use the confirmed import approval time;
  later participant submissions use their own approval time. Missing approval
  provenance is shown as `Not recorded` rather than left blank. Stable ranking
  tables continue to use `Last verified` for approved signed run exports. The
  legacy column shows only the short approval date; Stable verification may
  continue to show both date and time.
- Only the participant linked through an approved claim may submit an update to
  an Active legacy run. The required result fields are character name, zombie
  kills, Time Survived, Level 10 skill count, completed outposts and whether the
  run remains Alive or is Dead. Evidence is a connected Twitch or YouTube VOD,
  or a manually entered VOD URL, with optional start and end offsets.
- Time Survived accepts either `YY:MM:DD:HH` or a word form such as `1 year 5
  months 20 days 6 hours`. The website retains the participant's original text,
  normalizes the full value and calculates decimal days. The interface provides
  a concise tooltip and live interpretation; moderators verify the evidence and
  do not perform the conversion.
- Participant legacy progress is calculated automatically using the same public
  weighting as Stable rankings: progress toward one million kills supplies 50%,
  progress through 13 outposts supplies 25%, and progress through 35 Level 10
  skills supplies 25%. Each category is capped at completion.
- Only one participant update may be pending for a legacy run. Approval makes
  the submission current, makes it the Hall of Fame best only when its progress,
  kills, outposts, skills and survival time outrank the existing best, and marks
  the run Deceased when death is reported. Decline requires a retained reason.
  Both decisions record the reviewer and time and notify the participant.

## 2026-07-31 - Keep the public leaderboard concise and gate survivor details

- The public current leaderboard is sorted by weighted challenge completion
  using the approved snapshot's partial category progress. Zombie kills provide
  50% of the score; outposts and skills provide 25% each.
- Its main presentation begins with a compact primary-stream icon and includes
  rank, racer and survivor identity, total zombie kills, outposts completed,
  maxed skills, in-game day and the last verified update time.
- Participant and survivor identity are separate leaderboard columns. The
  participant name will link to a public participant profile once that page's
  public-data contract is settled. The survivor link retains the signed-in
  detail gate. The Build column uses the PZWiki Ball-peen Hammer artwork as its
  heading and each row uses that survivor's starting occupation icon as the
  control that opens the starting-build modal. Custom occupations use the
  website-owned Custom Occupation icon.
- A participant may select one connected account as their `Primary streaming
  channel`. The setting is provider-neutral so Twitch, YouTube and later
  supported streaming providers use the same relationship.
- The leaderboard icon uses the selected provider's official mark, has an
  accessible channel label, and opens the participant's public channel in a new
  tab. A participant without an eligible primary channel has no linked icon.
- Only a currently connected streaming account owned by that participant may be
  selected. Disconnecting or invalidating the selected account clears or
  disables the primary relationship safely; the website never guesses a
  replacement channel.
- The provider icon may present cached `Live`, `Offline`, `Unknown` or `Stale`
  status. A provider failure becomes Unknown rather than falsely reporting
  Offline, and streaming status never affects challenge ranking.
- Twitch live status uses verified `stream.online` and `stream.offline` EventSub
  notifications for prompt changes, backed by periodic batched reconciliation,
  startup reconciliation and a stale threshold. Other providers implement the
  same contract through their own adapters when supported.
- Live-status changes emit only a public-safe leaderboard invalidation marker.
  Open leaderboard pages fetch refreshed public data through the same SSE and
  visible-tab polling pattern used elsewhere; browsers never query providers
  directly.
- Outposts and maxed skills should be presented as progress counts, such as
  `8 / 13` and `12 / 35`, where the total improves comprehension.
- Participant and survivor remain separate columns. The survivor identity links
  to the individual survivor record.
- Detailed character and run information remains visible only to signed-in
  participants. It does not expand the public leaderboard table.
- Selecting a survivor while signed out opens an access prompt rather than
  navigating away immediately. The prompt heading is `Sign in to view survivor
  details` and explains that a Rat Race account is required to view detailed
  character and run information.
- The prompt offers `Sign Up`, `Sign In` and `Close`. Sign-up and sign-in preserve
  the selected survivor URL as the return destination after authentication.
- Each leaderboard entry also offers a compact `Show Build` control beside the
  survivor identity. It does not add trait columns to the main leaderboard.
- For signed-in participants, `Show Build` opens an in-page modal showing the
  survivor name, starting profession, starting positive and negative traits,
  and starting skill boosts when included. The modal also links to the full
  survivor record.
- The build is sourced only from the canonical approved run snapshot. Starting
  choices remain distinct from currently effective traits so acquired or
  removed traits never rewrite the original build.
- Desktop and compact layouts use the same accessible modal content rather than
  relying on hover-only behaviour.
- Desktop and mobile use the same compact columnar leaderboard. Narrow screens
  scroll the leaderboard panel horizontally, following the survivor skills-list
  pattern, rather than transforming each entry into a card.
- For signed-out visitors, `Show Build` opens the access prompt with the heading
  `Sign in to view survivor builds`. It explains that an account is required to
  view the starting profession and traits, and offers `Sign Up`, `Sign In` and
  `Close` while preserving the intended survivor destination.

## 2026-08-02 - Build rankings as a configurable managed-page block

- Managed Pages may include a reusable `Ranking Table` block backed by canonical
  run and challenge data. It is not limited to hard-coded Current Leaderboard,
  Hall of Fame or Rat Race 1.0 Hall of Fame presets.
- The block exposes a bounded, validated query configuration. Administrators may
  filter by challenge mode, game or challenge build, run lifecycle and selected
  participants. Appropriate filters support multiple selected values through an
  add-and-remove control rather than a browser-native multi-select box.
- Values selected within one filter use OR semantics. Different filters use AND
  semantics. For example, Standard mode AND (Active OR Completed) is valid. The
  editor displays a human-readable summary of the effective query.
- Result selection may choose every eligible run, the best eligible run per
  participant or the latest eligible run per participant. The block also
  controls the primary ordering, deterministic tie-breaking, maximum row count,
  visible column set and column order.
- Display controls may enable the heading, introductory copy, score-weighting
  note, starting-build action and detailed-run links. Presentation choices never
  alter ranking eligibility or canonical values.
- Django owns all query construction, scoring, eligibility, privacy and link
  gating. Editors cannot enter arbitrary database queries, expose pending or
  declined submissions, include unapproved snapshots or bypass signed-in run
  detail restrictions.
- The intended initial configurations are: Current Leaderboard for active runs,
  Hall of Fame for each participant's strongest eligible Stable terminal run,
  and Rat Race 1.0 Hall of Fame for imported Unstable-build personal bests. Legacy
  results remain visibly and logically separate from Stable rankings.

## 2026-08-05 - Treat participant history as a focused signed-in profile

- A signed-in Rat Racer may open another participant's profile by selecting
  their linked name in a Stable or claimed Legacy ranking table.
- The profile shows the participant's nickname, approved avatar, join date,
  Personal Best, Active Runs, Past Runs and claimed Rat Race 1.0 record when
  available. Individual Stable runs link to their approved detail pages.
- The profile does not expose submission history, pending or declined
  submissions, evidence review, or moderation details.
- Navbar participant search is a later nice-to-have discovery layer. Ranking
  links are sufficient for the initial profile journey.

## 2026-08-06 - Lead the homepage with community scale and clear destinations

- The homepage does not embed a ranking table. Rankings remain available as
  dedicated managed pages and navigation destinations.
- An Alternate surface - full width section treatment gives the Community
  Statistics block an edge-to-edge fill with top and bottom rules only. It
  communicates the current scale of the challenge using only verified runs with
  approved canonical submissions.
- Statistics are selected and ordered from a code-owned metric catalogue.
  Editors may control presentation but cannot author database queries or include
  pending, declined or unverified submissions.
- `Rats in the Race` is the public label for currently active verified runs. It
  is not repeated as a separate Active Runs or Survivors Still Running metric.
- Homepage journey prompts use the dedicated Call-to-Action Cards block. Each
  card is one complete accessible link with a heading, concise explanation,
  alt text and validated destination rather than presenting passive numbered
  registration steps or a separate button.
# 2026-08-09 - Publish exploit guidance beneath Rules

- Exploit guidance is a dedicated managed public page at `/exploits/`, not a
  hard-coded template or an extension of the Mods catalogue.
- The Exploits navigation item sits under Rules immediately after Mods.
- The page publishes the general fair-play boundary, evidence expectations for
  accidental discovery and a managed area for specific rulings.
- An exploit or edge case is not approved merely because no specific ruling has
  been published. Rat Racers should ask publicly before relying on uncertain
  behaviour in an official run.
# 2026-08-09 - Managed tab sections support horizontal and vertical orientation

- Tab orientation is configured at section level, independently of tab count and content.
- Existing and newly created tab sections default to horizontal orientation.
- Vertical tabs use a left-hand rail on wider layouts and return to the horizontal mobile scroller on narrow layouts.
- Both orientations retain the existing card styling, fade transition, URL fragments, and accessible tab semantics.

# 2026-08-14 - Keep acceptance staging persistent and operationally isolated

- `dev.tgsrr.com` is the persistent acceptance environment. It follows the
  Windows production deployment shape beneath `G:\RatRace_Staging`, but uses
  separate database, ports, services, scheduled tasks, secrets, storage, logs,
  releases and callback URLs.
- Staging may be publicly reachable for team testing because application account
  verification remains required. It must always carry conspicuous development
  labelling and crawler exclusion, and its data may be reset without notice.
- Production data is not cloned wholesale. If representative data becomes
  necessary, copy only the minimum sanitised run-submission fixture required for
  the acceptance case; never copy account credentials, tokens or private media.
- Provider integrations are configured and proven in staging first. Promotion
  to production copies only the individually verified provider fields or adds
  the verified production callback explicitly; the staging environment file is
  never copied wholesale.
- Reusing a production integration is opt-in, not implicit. At initial staging
  deployment only Microsoft Graph mail is reused, protected by the staging
  recipient allowlist. Other providers remain explicitly unconfigured.

# 2026-08-14 - Unify website and mod development

- Website and Project Zomboid mod contracts now evolve together on the unified
  `codex/rat-race-dev` branch.
- GitHub is the synchronization point for development and deployment consumers.
- The canonical authoring workspace is the local
  `The Great Spiffo's Rat Race` worktree.
- Deployment hosts consume commits read-only through fast-forward fetch or pull
  operations and immutable releases. They do not author or merge changes.
- The old `codex/website-dev` and `codex/outpost-tracker-dev` worktrees are
  temporarily retained, but they are no longer authoring workspaces.

# 2026-08-15 - Make approved runs the normalized data authority

- Every submission retains its raw export as immutable evidence.
- Searchable authoritative records belong to `ChallengeRun`, not to a pending
  or declined submission.
- Only approval refreshes run-owned authoritative records. Approval, the
  authoritative refresh, and the approved-submission pointer update are one
  atomic database transaction.
- The latest approved export represents accepted current state and complete
  verified history. Import rebuilds authority from that complete export rather
  than trusting only its new tail.
- Pending and declined submissions never affect graphs, rankings, filters,
  public records, or community statistics.
- Website catalogue records provide stable resolution and presentation. Raw
  Project Zomboid identifiers, BuildingDef IDs, registry versions, and
  coordinates remain preserved evidence.
- Outpost deliverables and whole outposts retain first completion as the sole
  permanent milestone. Each also exports a bounded lifecycle summary with
  first completion, latest completion, latest regression, completion count,
  regression count, and current state.
- Later outpost and deliverable completions and regressions update bounded run
  state only. They do not append ledger events. Projection schema 2 exports
  sparse non-default outpost, deliverable, town, and landmark evidence; the
  website expands omissions from its versioned catalogues. Partial-history
  flags are presence-only and default to false when omitted.
- The complete field map and implementation order are maintained in
  [RUN_EXPORT_AUTHORITY_CONTRACT.md](RUN_EXPORT_AUTHORITY_CONTRACT.md).

# 2026-08-15 - Use canonical Project Zomboid map coordinate links

- A Project Zomboid map link for an observed tile uses exactly
  `https://map.projectzomboid.com?{x}x{y}x{z}`.
- `{x}`, `{y}`, and `{z}` are the preserved integer coordinates from the
  evidence record, in that order. Example:
  `https://map.projectzomboid.com?1912x14381x0`.
- Do not add `version`, `layer`, or alternative coordinate query parameters to
  the canonical link.
- Links to starting locations use the observed `character.startingLocation`
  coordinates, not a town, outpost, landmark, or catalogue anchor.
- The signed-in player-facing run page shows only `Spawn choice` and
  `Starting location`. Random selection is labelled `Random Spawn, KY`;
  explicit selection uses the resolved region display name. The resolved
  region selected by Random remains retained evidence but is not revealed in
  the ordinary player-facing summary.
- Starting location shows plain `x, y` coordinates followed by a separate
  `View map` external link. The canonical URL retains `z`, opens in a new tab,
  displays an external-link indicator, and has the accessible label
  `View starting location on the Project Zomboid Map`.
- BuildingDef ID, capture timestamps, schema and registry provenance remain
  stored evidence and are not part of the ordinary player-facing panel.

# 2026-08-16 - Cache immutable export event blocks locally

- Format 4 exports use a compressed manifest and independently compressed
  blocks of at most 64 ordered ledger events.
- The local block cache is disposable derived data. The append-only ledger
  remains authoritative.
- An exact repeat export reuses all unchanged blocks. A later export reuses
  its unchanged prefix and rebuilds only its changed or appended tail.
- Cache version changes, missing entries and invalid cache metadata cause a
  rebuild from the ledger.
- The website stores successfully decoded blocks as content-addressed verified
  data. Later submissions may reuse a block only when its checksum, sequence
  range, starting ledger hash and terminal ledger hash all match.
- Every submission still verifies the manifest, ordered sequence boundaries and
  complete ledger hash chain. Missing or mismatched cached data is decompressed
  and decoded from the submitted export.
- Format-3 exports remain accepted as immutable legacy evidence.

# 2026-08-17 - Incrementally materialize approved append-only run history

- An approved submission may preserve existing sealed daily authority only when
  every previously approved event is an exact prefix of the newly verified
  ledger.
- Approval processes only events beyond that approved cursor, replaces the
  mutable active-day record from the current projection, and retains sealed
  historical rows unchanged.
- A missing baseline, changed prefix, incompatible legacy state or any failed
  continuity check uses the complete authority rebuild path.
- Verified-block reuse and incremental authority refresh remain inside the
  existing immutable-submission and atomic-approval model. They change cost,
  not evidence or moderation semantics.

# 2026-08-18 - Store cumulative statistics and daily deltas independently

- The mod exports independently authoritative cumulative observations and
  sparse daily deltas. A cumulative value is never reconstructed by summing
  daily deltas.
- Daily deltas support timelines, comparisons, filters, and graphs. Missing
  sparse delta fields mean zero, while explicit partial provenance means the
  interval began from an incomplete collector baseline.
- Fixed daily scalar values belong on `RunDailyRecord`. Non-zero keyed or
  paired dimensions belong in `RunDailyMetric`, retaining raw identifiers and
  catalogue links where available.
- Current cumulative statistic families use one typed
  `RunStatisticSummary` row per run and kind. Their non-zero item, animal,
  trap, fluid, injury, and paired dimensions use `RunStatisticMetric`.
- Graphs, filters, search, rankings, and public statistics query normalized
  authority only. Projection JSON remains immutable compatibility evidence,
  not an analytical database.

# 2026-08-22 - Use request-scoped PostgreSQL connections under ASGI

- Production and staging web processes run Django through Uvicorn and ASGI.
- `POSTGRES_CONN_MAX_AGE` is fixed at zero and positive values are rejected at
  application startup and by deployment checks.
- PostgreSQL capacity is not used to mask application connection lifecycle
  defects.
- Windows release replacement is deployment-name and installation-root scoped.
  It must stop the full matching launcher tree, prove both new task trees are
  running the requested release, and verify web readiness plus the current
  worker heartbeat before reporting success.

# 2026-08-22 - Keep reference filesystem paths in protected deployment settings

- The Project Zomboid reference-source record stores the Steam account name and
  operational state, but administrators do not configure filesystem paths.
- SteamCMD, the game installation, Java, and Vineflower resolve exclusively
  from `STEAMCMD_EXECUTABLE`, `PZ_REFERENCE_ROOT`, `JAVA_EXECUTABLE`, and
  `VINEFLOWER_JAR` in the protected deployment environment.
- Validated decompiled outputs use immutable build/job directories beneath
  `PZ_REFERENCE_ROOT/tgsrr_decompiled`.
- Legacy database path columns remain for compatibility but have no operational
  precedence. Administration presents resolved values read-only.
- Catalogue reviews snapshot the resolved installation and build/job paths;
  approval rejects a snapshot when those resolved values or build IDs changed.

# 2026-08-22 - Serve persistent media explicitly in direct-ASGI deployments

- `MEDIA_URL` is the root-relative `/media/` and is independent of `DEBUG`.
- Direct Uvicorn deployments serve persistent uploaded and generated catalogue
  media through an explicit asynchronous route before application catch-alls.
- A requested file must resolve to an ordinary file beneath `MEDIA_ROOT` after
  following filesystem links. Traversal and links escaping the media root are
  rejected.
- Media responses preserve detected content types and provide public browser
  caching headers. WhiteNoise remains responsible only for collected static
  assets.

# 2026-08-25 - Retain the base loot multiplier through year five

- Set `MaximumDiminishedLoot` to `0`, so no additional generated loot is
  removed and the configured `0.04` category multipliers remain fully retained.
- Set `DaysUntilMaximumDiminishedLoot` to `1825`, representing the agreed
  five-year horizon. The horizon does not alter loot while the maximum
  reduction remains zero.
- This replaces the unstable rule of 90% additional removal over ten years.

# 2026-09-11 - Separate submission reviews, audits and challenge runs

- Adopt [SUBMISSION_REVIEW_POLICY.md](SUBMISSION_REVIEW_POLICY.md) as the agreed
  target policy. Implemented in the local website worktree on 11 September;
  team acceptance and deployment remain outstanding.
- Require human approval for new runs and newly introduced mod changes, debug
  use, outpost completions, explicit time-deviation events, reconciliation or
  recovery events, and other significant findings. Previously reviewed events
  in cumulative exports do not repeatedly trigger review.
- Automatically approve eligible updates to approved runs when validation and
  VOD evidence checks pass and no earlier submission remains unresolved. Preserve
  blocking checks, immutable history and atomic canonical updates on both paths.
- Missing or incorrect VOD evidence goes to Awaiting Evidence. Uncertain cases
  go to Pending Approval with a specific reason. Evidence corrections trigger
  reassessment without replacing the export.
- Provide three distinct administration areas named **Submission Reviews**,
  **Submission Audits**, and **Challenge Runs**, with linked submission history
  and separate submission, audit and run-level decisions.
- Keep **Auto-Approved** visible only to moderators; retain acceptance provenance
  separately from subsequent audit state. All submissions remain inspectable.
- Embed VODs on submission records where supported, retaining direct links.
  Aim to audit within seven days of broadcast, sooner where possible; later
  disputes require team discussion and expired footage alone is not wrongdoing.
- Omit mass approval from the revised journey. This replaces the earlier blanket
  human-approval requirement and the earlier discussion proposal for mass approval.

# 2026-08-30 - Disclose LLM-assisted development at subscription and project-information surfaces

- Use the approved wording recorded in
  [DEVELOPMENT_DISCLOSURE.md](DEVELOPMENT_DISCLOSURE.md).
- The Steam Workshop description is the primary disclosure point because it is
  visible before a player subscribes to the mod.
- The website publishes the same complete statement on a public project
  information page. A footer link may expose that page, but the development
  disclosure remains separate from The Indie Stone non-affiliation disclaimer.
- The space-constrained in-game `mod.info` description does not need the complete
  statement. It may later link or point to the full public disclosure.

# 2026-09-11 - Unify run moderation with saved views

- Replace three top-level moderation pages with one Challenge Runs workspace.
- Seed shared Needs Review, No Recent Audit, Active and All views. Remember the
  moderator's last visible, accessible view across sessions and devices.
- Store view definitions separately from each user's hidden state, order and
  remembered filters. Personal views are private; only administrators with the
  dedicated permission can publish or change shared views.
- Sharing never grants access to additional runs. Unavailable remembered tabs
  fall back to Needs Review, then the first visible view.
- Preserve run-local Overview, Submissions and Audits. Approval, audits and run
  validity remain separate decisions. VOD urgency uses the operational seven-day
  window, with a closing filter for the final 48 hours and separate unknown dates.

### Evidence configuration and automatic approval (2026-09-12)
Evidence required governs both manual and automatic approval. When disabled, missing evidence does not block clean updates after first human approval. Integrity, lifecycle and other review triggers remain enforced. This supersedes the earlier rule requiring verified evidence for every automatic approval.

### Review of abandoned runs (2026-09-12)
Abandonment stops future participation, not review of existing submissions. Pending submissions remain reviewable and approval preserves abandoned lifecycle and participant deactivation. Active-run admission limits do not apply to this historical approval. Invalidated runs remain excluded from review. This supersedes the earlier closed-run queue exclusion for abandoned runs.

## 2026-10-14 - Record daily absolute weight alongside its delta

- Store measured `weightKilograms` in completed and active days, using the same
  sample as the signed daily change. Preserve observations even on unchanged days.
- Keep current weight independently authoritative. Do not calculate missing
  historical observations backwards from it or rewrite old ledger evidence.
- Website approval retains optional daily weights as nullable normalized fields.
  Weight graphs use measured daily observations, with weekly and calendar-month
  averages as in Better Daily Reports. Missing daily weights remain gaps.

## 2026-10-14 - Record outdoor weather extremes throughout each run

- Track global outdoor weather regardless of whether the player is indoors,
  in a vehicle or outside. Do not use body temperature, watch/local heat-source
  temperature or wind chill for this metric.
- Preserve daily minimum/maximum observations and independent run-wide
  minimum/maximum observations with their in-game timestamps and UTC.
  Sample on initialization and once per game minute; ties retain the first
  occurrence. These are sampled records, not guaranteed continuous extrema.
- Include completed days, the active day and run-wide records in exports.
  Existing saves disclose partial coverage, with no historical backfill.
- Approval stores the independently exported run-wide extrema in a run-owned
  summary alongside daily authority. Each new approved submission refreshes
  that summary; pending submissions do not change displayed records. The
  thermometer modal groups days into weekly/monthly extrema, not averages.

# 2026-10-24 - Review Rat Race 1.0 claims in the list workspace

The claims list is the primary review screen, with richer claim summaries and
inline approval. Full information and reasoned decline are available in a modal.
Old individual claim links open that modal in the list. Existing authorization,
collision checks, transactional decisions and notifications remain authoritative.

# 2026-10-27 - Allow a participant to reclaim after a decline

A declined Rat Race 1.0 claim does not permanently bar the same participant
from claiming that record. Show Claim again when otherwise eligible, and return
the existing claim to Pending review on resubmission with a new submission time
and cleared decision fields. Ownership and other open claims still prevent
conflicting claims. A fresh moderator decision is required.
# 2026-11-10 - Maintain Rat Race 1.0 separately for 42.22.2

- Use `codex/rat-race-1.0-maintenance` as a temporary legacy maintenance line,
  starting from the legacy `master` baseline at `a6e997c1`.
- Port only required compatibility fixes. Keep RR 2.0 features on
  `codex/rat-race-dev`; do not merge that development branch into the 1.0 line.
- Verify the public Workshop baseline and test the legacy package before
  publishing. Branch creation alone does not establish 42.22.2 compatibility.

# 2026-11-19 - Require 20,000 food calories at each RR 2 outpost

- Increase the food requirement from 5,000 to 20,000 calories per outpost.
  The owner chose the higher target to add challenge and stocking work.
- Retain existing non-spoilable-food and storage eligibility rules, including
  nested bags in qualifying world-object containers in registered ground-floor
  rooms. This decision does not add livestock, fluid calories or new storage modes.
- Implementation and validation remain pending. Existing-run transition must
  preserve immutable historical completion evidence.
- Other extra supply/location ideas remain proposals. This decision applies
  to RR 2 only, not the separate legacy RR 1.0 maintenance release.

# 2026-11-19 - Require player-crafted outpost weapons and tools in RR 2

- Weapons and tools supplied for outpost requirements must have been crafted
  by the player. The subsequent equipment decision on 19 November makes one
  forged crowbar and one forged sledgehammer mandatory at every outpost.
- Crafting should give the challenge's Blacksmithing progression a practical
  purpose. Exact recipe unlock levels and acquisition effort need verification
  before finalizing the equipment list.
- Remaining counts, condition, eligible items, duplicate/shared credit, firearms/ammunition
  and earlier-craft handling remain open. The Brazilian challenge's 20 weapons
  and 10 tools have not been adopted.
- Implementation and individual-item provenance verification remain pending.

## 2026-11-21 - Count leisure reading by stable item type

- Collect completed leisure-reading actions including rereads; exclude titles,
  individual copy identities and per-read event logs. Do not infer unique content.
- Preserve counts keyed by exact PZ full item type, such as `Base.Book_Art` and
  `Base.Paperback_Art`, under `entertainment.literature`. These language-independent
  IDs support later category aggregation and translated presentation. Do not
  collapse stored evidence into five category totals. Paperbacks remain distinct.
- Include reviewed entertainment books/paperbacks, comics, magazines, crosswords
  and word searches. Exclude skill books, recipe literature and other print media.
  Broad `base:literature`, `base:magazine` tags and `Base.Book*` prefixes alone are
  insufficient classification. Unknown mod types need explicit future review.
- Maintain independent cumulative counts and sparse daily deltas, normalized
  into approved-run authority. Missing old coverage is unknown, never zero.
  Reading duration/effort and human attention are not implied by completion counts.
- TV/VHS collection and title histories remain outside this implementation.

## 2026-11-27 - Fresh installation baseline before admin-first rollout

- Owner explicitly approved replacing the development migration chain with a
  fresh-install baseline. Existing local/staging database contents do not impose
  an upgrade compatibility requirement; those environments may be rebuilt clean.
- Preserve provider credentials, encryption keys and host configuration in
  verified restricted recovery backups. They must not be lost during reset or
  embedded in migrations, source control or public evidence.
- Retain required setup data, validate installation from empty, and rehearse the
  admin-first construction-page workflow. Live remains untouched during this work.
- This supersedes earlier instructions to retain the development migration graph
  and its populated-upgrade tests for this first baseline. It does not authorize
  silently applying the replacement history to an existing database.
- RR2's unfinished export contract can add ordinary incremental migrations later.
  Those migrations must preserve real configuration/data created after baseline
  installation. The broader RR2 contract cleanup remains a separate gate.
- See MIGRATION_BASELINE.md for inventory, credential recovery and installation.

## 2026-11-21 - Consolidate RR 2 to one launch schema before live rollout

- Mandatory final rollout gate: simplify the mod and website together to one
  supported launch data contract, with a scoped reset of RR 2 development data.
  Obsolete development exports/saves do not require ongoing compatibility.
- Remove redundant section versions and compatibility-only decoders, conversions,
  fallbacks and tests. Retain explicit version identification, launch-contract
  validation, and justified encoding/integrity versions without reusing an old
  identifier for an incompatible structure.
- This supersedes earlier requirements to retain format-3/schema-1 RR 2 evidence
  indefinitely, including the 16 August decision. Existing compatibility can
  remain during development until this coordinated launch gate is completed.
- Preserve real Rat Race 1.0 history and maintenance support, accounts, site
  content, configuration and unrelated production records. Inventory reset targets
  and any evidence to retain; do not erase database migration history blindly.
- Preserve partial-coverage indicators needed during normal supported operation,
  recovery and integrity checks. They are not all legacy compatibility.
- `PRODUCTION_DEPLOYMENT.md` defines the required acceptance checks. No current
  data deletion or compatibility removal is performed by recording this policy.

### Initial deployment and RR 1.0 import order (21 November 2026)

- Initial production deployment starts with a clean database, created through
  launch migrations and required setup/approved seed data. Do not clone the
  development/staging database or retain test runs, submissions, claims or
  rehearsal imports. RR 1.0 and RR 2 challenge-run datasets are empty at deployment.
- Import real RR 1.0 results only after deployment and readiness verification,
  at the team's agreed spreadsheet handover. Retain source spreadsheets until
  the import is verified. RR 1.0 does not close at handover.
- Earlier preservation wording protects RR 1.0 functionality/source evidence
  and records once imported, plus subsequent production data. It does not require
  preloading RR 1.0 results or carrying development records into the clean launch.
- This clarifies the rollout policy only; no database reset or import occurs now.

## 2026-11-22 - Simplify entertainment now; audit wider launch cleanup separately

- Entertainment has no separate schema version. Current exports must provide
  its literature counts and tracked daily maps. Reject obsolete development
  versions and missing collector state rather than backfilling compatibility.
- Preserve genuine bootstrap partial coverage and the current encoder's empty
  table representation. Exact item-type counts and rereading semantics stay intact.
- Keep the applied 0071 migration dependency node as a no-op; remove its legacy
  history transformation without resetting or rewriting current database records.
- A separate chat audits wider launch cleanup only. No broad implementation,
  migration consolidation, reset, deletion or deployment is authorized by that
  audit. The coordinated clean-launch policy remains unchanged.

## 2026-11-22 - Fresh launch runs and approved rollbacks; no entertainment partial flag

- Launch supports fresh challenge runs and explicitly approved rollbacks only.
  A tracked checkpoint rollback is a recovery/integrity operation, not a partial
  collector baseline. Preserve its approval, lineage and superseded-evidence
  safeguards; no arbitrary mid-save bootstrap is part of the launch contract.
- Remove entertainment partial fields now from persistent state, cumulative and
  daily exports, validation and normalization. Reject obsolete partial fields
  instead of treating them as current evidence. No database reset is requested.
- This supersedes earlier entertainment bootstrap/partial retention guidance.
  The wider cleanup chat remains audit-only. Implement its eventual cleanup once
  the code has settled, rather than starting broad changes during development.

## 2026-11-22 - Freeze the final contract before wider audit and cleanup

- Continue development and testing until the owner confirms: this is the final
  mod/export contract. Then audit the settled implementation again, perform the
  coordinated cleanup, and verify the complete launch journey before deployment.
- The earlier audit is provisional evidence, not a frozen implementation plan.
  Recheck file references, migration dependencies and concurrent changes. Keep
  entertainment's separately authorized cleanup separate from wider work.
- Fresh runs and explicitly approved tracked-checkpoint rollbacks are the only
  supported launch paths. Remove obsolete bootstrap and missing-collector
  compatibility after tracing its producers and consumers. Rollbacks do not
  justify retaining collector partial-history flags. Preserve rollback approval,
  lineage, superseded evidence and integrity/recovery protections independently.
- Observation-specific unknowns, sparse zero/false encoding and catalogue
  provenance require individual assessment; they are not automatically legacy.
  This narrows the earlier general partial-coverage retention guidance.
- The detailed deferred audit inventory is in `PRODUCTION_DEPLOYMENT.md`.
  Recording these notes authorizes no code cleanup, data reset, migration
  application, commit or deployment. Clean initial production and subsequent
  RR 1.0 spreadsheet handover remain unchanged.

## 2026-11-25 - Review database readiness before proposing cleanup

- Add a database-readiness checkpoint after the current release-switch work.
  Review unused/duplicate tables and fields, relationships and deletion behaviour,
  fresh-install migrations, populated-upgrade preservation and retention.
- Record findings and evidence before proposing changes. Separate first-release
  blockers from optional simplification and deferred work; an empty table or a
  similar field name alone does not establish redundancy.
- Keep deeper RR 2 restructuring deferred until the contract is final. Reducing
  table count is not a launch requirement.
- FIRST_RELEASE_READINESS.md contains the pending checklist and findings location.
  Recording the checkpoint authorizes no schema/data change, reset, migration
  execution or deployment.

## 2026-11-25 - Open community features before RR 2 activation

- Deploy one application with RR 2 code and migrations included, but RR 2
  disabled behind a server-enforced release switch. Public concept/coming-soon
  content may remain; unfinished RR 2 actions and statistics must stay isolated.
- Open verified accounts and Workshop mod requests first. Move RR 1.0 claims
  and updates onto the website as soon as their hosted rehearsal and final
  spreadsheet handover are verified. Do not wait for the final RR 2 contract.
- Rehearse initial rollout repeatedly from empty application data on isolated
  hosted staging. Preserve infrastructure and protected configuration. Reset
  scope, backup and execution need a separate explicit authorization.
- Initial production is clean with approved setup/seed data, never a cloned
  development or staging database. After real accounts/submissions exist,
  preserve them permanently. Later RR 2 deployment upgrades that database.
- Test later RR 2 upgrades on staging containing representative first-release
  accounts, credentials, Workshop requests, RR 1.0 history and pending reviews.
  An empty-install rehearsal does not prove preservation of live data.
- Keep the prior cleanup audit: installation, migration, content and operational
  cleanup are first-release gates; final contract/compatibility cleanup waits
  until the contract settles and remains mandatory before RR 2 activation.
  Unresolved RR 2 statistics/page decisions can remain deferred while isolated.
- This supersedes the combined rollout ordering in the 21/22 November notes,
  not their integrity, migration-history or real-data preservation requirements.
  FIRST_RELEASE_READINESS.md holds the detailed rollout and current audit.
- This request authorizes recording and auditing only. No wipe, migration,
  configuration change, compatibility removal or deployment is authorized now.

## 2026-11-23 - Keep alarm hints out of logs

- Do not log alarm locations, building IDs, bounds, state, expiry or nearby
  counts in normal or debug mode. Chunk summaries can also reveal nearby alarms.
- Remove alarm discovery, validation, trigger, hit and debug teleport traces
  from the active 42.22 implementation. Alarm mechanics remain unchanged.

## 2026-11-25 - Retain evidence for active runs before starting expiry

- The owner confirmed that scheduled moderation-evidence expiry must preserve
  evidence while a run is active. Afterwards use the latest relevant run-end,
  decision or closure date for the two-year period.
- Explicitly reviewed account-closure redaction remains a separate earlier-removal
  path. Holds and pending reviews must prevent scheduled destruction.
- First-release implementation covers RR 1.0 and Workshop moderation text and
  retains scores, ownership/claim decisions and published policy. RR 2 evidence
  restructuring/expiry remains behind its contract and activation gates.

## 2026-11-25 - Authorize the candidate staging rehearsal

- Following isolated PostgreSQL acceptance, the owner authorized the next
  staging rehearsal, including provider journeys and operational checks.
- Deploy the tested application through the existing dev branch Git workflow
  to staging only, preserving its populated data and capturing a protected,
  coordinated rollback point before migration or cutover.
- Keep RR 2 disabled. Use synthetic staging records where needed and prevent
  outbound mail and leaderboard publishing during automated rehearsal.
- This does not authorize live deployment, existing-data wipes, host reboot,
  real-user messages, or applying retention expiry to existing records.
- Record actual checks and remaining interactive/provider gates separately;
  this authorization is not launch sign-off.


## 2026-11-28 - Use exact world sprites for missing inventory icon keys

- A reviewed moveable with no Icon or IconsForTexture and an explicit
  WorldObjectSprite may use that exact installed-game sprite as provisional
  presentation artwork. Preserve wiki and manual images, and record the pack,
  sprite key and checksum. Do not infer artwork from names or replace a
  unrelated icon through this rule. Default-icon moveables may use their
  explicit WorldObjectSprite through the same extraction rule.
- Hidden clothing overlays remain in the catalogue with an explicit source
  explanation. Character material textures must not be misrepresented as
  inventory icons. base:unemployed has no game icon key but uses the approved
  website-owned image, as recorded in the presentation decision below.


## 2026-11-28 - Preserve approved Custom Occupation presentation

- base:unemployed uses the existing website-owned Profession_custom.png.
  Absence of a game IconPathName does not imply missing website artwork.
  Register that exact image as a protected manual catalogue asset during
  reconciliation, retaining the existing public-display fallback.


## 2026-11-28 - Accept artwork coverage for first launch

- Owner accepts the six unresolved concrete object images as optional polish:
  Hematite, HematiteLarge, Malachite, MalachiteLarge, Mov_WhiteHalfCounter and
  Mov_IndustrialDishwasher. Text labels suffice; these images do not block launch.
- Generic Base.Moveable and hidden character overlays do not need specific
  inventory icons. Preserve honest report classifications instead of adding
  guessed assets or claiming every catalogue record has an image.
- Mark the artwork launch check complete. Other administration-side acceptance,
  deployment and public-opening gates remain separate. Live remains untouched.


## 2026-11-28 - Superuser-owned database release controls

- Owner requested admin control of construction, registration, submissions and
  RR2. Store five independent booleans in one ReleaseConfiguration record;
  Workshop requests and RR1 claims/updates remain separate controls.
- Only active superusers may view or edit this record, regardless of staff model
  permissions. Disable deletion and audit admin saves through standard history.
- Existing environment values apply only until a record exists. Preserve them
  when initializing staging. Thereafter database reads are authoritative, without
  process caching or a restart requirement. Database failures close access.
- Construction keeps admin and health routes accessible. Opening construction
  does not enable registration, either submission intake, RR2 or publishing.
- These are operational settings, excluded from presentation package imports.
  Back them up with the environment's database. Live changes remain separately
  authorized; this implementation and deployment are staging only.

## 2026-11-28 - Homepage introduction for the community release

- The owner approved describing the site as a marathon Project Zomboid
  challenge, with Rat Race 1.0 still running and Rat Race 2.0 in development.
- The homepage's managed introduction uses the fixed `[[home-invitations]]`
  marker for its closing sentence. Invite anonymous visitors to create an
  account while registration is open, invite mod submissions while Workshop
  intake is open, and retain the existing Discord link in every case.
- Apply this copy to the canonical presentation package and the staging
  homepage alone. RR1 rankings and navigation are separate editorial decisions.

## 2026-11-28 - Keep RR1 rankings visible before the handover

- Keep the Rat Race 1.0 Leaderboard and Hall of Fame published and in
  navigation. Both introductions say “Rat Race 1.0 is still running.
  Existing results are being prepared for transfer to this website.”
- Show the update invitation only while RR1 intake is enabled. Keep table
  selection, weighting and ordinary filtered-empty messages independent.
- After the final handover is reconciled, remove the transfer sentence from
  both ranking blocks' Introduction fields and the canonical presentation
  package. Keep the RR1 status sentence and each page's ranking explanation.

## 2026-11-28 - Clarify public development and moderation disclosures

- The owner approved the revised statement in
  [DEVELOPMENT_DISCLOSURE.md](DEVELOPMENT_DISCLOSURE.md). Keep the Codex
  assistance paragraph and describe human oversight, automated checks and
  participant moderation with human review where required. The website uses
  that wording. Matching the Steam Workshop description is a separate
  publishing follow-up.
- The privacy notice describes automatic avatar approval or rejection and
  pending human review when screening cannot complete. Participants can use
  the published contact details to ask for review.

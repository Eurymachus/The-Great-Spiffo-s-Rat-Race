# Staging release handover, 29 November 2026

## Selected candidate and boundary

Application build: `cc16cf5fb4cb72dfeb6c876a41a3d74c581bc9df`.
Running release on OSWALD: `G:\RatRace_Staging\releases\cc16cf5`.
This is the selected staging application candidate, not authorization to deploy
or open live. Documentation commits after this build do not change its code.
One web and one matching worker are ready; 32 migrations applied, none pending.

Protected handover artifact on OSWALD:
`G:\RatRace_Staging\handover-20261129T192625Z-cc16cf5`.
The receipt and presentation export contain no provider credentials or participant
records. All 11 artifact file hashes verified. The application is pinned by its
Git SHA and existing immutable release directory, not a cloned staging database.

| Artifact | SHA-256 |
| --- | --- |
| SHA256SUMS.txt | `74e034bbdf322921eb29b9161dae55f2a6862ec4f2c50a95f3d1542353a8d080` |
| receipt.json | `5b9c432ce5379dbc48feac6ecefa20227274c04f9b4119174307251452cefb1d` |
| site-presentation/manifest.json | `e6035510439a217b039a2c3ae782e32f90beb3a7f219f7b9166e7497076ce1db` |
| Exported presentation.json | `9b750b1c66ec2bd10304c5d42962ff02ebe1af26938dbda86e3164e1f42a33ee` |

The previous handover `handover-20261129T181049Z-4c81ccf` is retained.
This refresh adds the approved Junk or Spam guidance to signup, resend-verification
and password-reset confirmations. Read-only staging renders verified all three;
no emails sent. Django system checks passed. One web and worker are ready with
no pending migrations. An initial web-drain timeout recovered and retry succeeded.
Approved presentation export, controls and provider connections are unchanged.

Process-isolation follow-up: `cc16cf5f` passed the Windows PowerShell regression
suite locally and on OSWALD. Real live/staging process trees have zero overlap.
Staging deployed cleanly; live release, task definitions and all 12 process IDs
remained unchanged. The 19:15 scheduled backup check passed. No pending migrations;
release flags, provider connections and presentation unchanged. Prior handovers
remain retained, including `handover-20261129T184012Z-824fe62`.

## Approved content

Repository presentation checksum:
`3d554a1c3b81a4876db009ab1a928b01ded88b5423ce8ebb63fca172dc3ac2a7`.
Approved homepage and RR1 copy match staging. Navigation is semantically identical.
The staging export has regenerated navigation IDs and includes two fields absent
from the older package: all three challenge modes have `evidence_required=True`
and `max_pending_deceased_runs_per_participant=None`, matching current model
defaults. These explain the different export checksum, not new editorial changes.

Retain the approved public copy/navigation, RR1 transfer notices and conditional
intake invitations. Workshop item `3554864233` is required for RR2 only; RR1 keeps
its existing rules. Start with that required mod, then accept other requests when
intake opens. Eurymachus handles initial Workshop reviews. Gallery remains
unpublished. Privacy/Development and error-page copy are also code-backed in the
selected application, so the presentation export alone is not the whole release.

## Observed staging release controls

| Control | Public setting | Allow admin preview |
| --- | --- | --- |
| Construction | On | On |
| Registration | Off | On |
| Workshop submissions | Off | On |
| RR1 claims and updates | Off | On |
| RR2 | Off | On |

Anonymous public access returns construction HTTP 503. Preview requires an active
signed-in superuser and the applicable override; ordinary permissions still apply.
These are recorded staging settings, not instructions to copy them into live.
No switches, provider connections or credentials were changed for this handover.

## Recovery evidence and limitation

Backup `backup-20261129T131816Z-b90f8247` passed manual verification of all 5,161
manifest entries. See [isolated restore evidence](BACKUP_RESTORE_REHEARSAL.md)
for the earlier executed restore and mandatory YouTube sanitization/reconciliation.
This handover does not claim a new restore of this exact backup.

The 17:15 scheduled checker exited 1 and logged event 4101; its prior 16:15 success
receipt remained unchanged. Timing and the installed runner strongly suggest a
collision with the deployment's shared lock, but the generic event does not prove
the cause. Record this as a missed scheduled check, not proven backup corruption.
Follow-up: the next unattended run passed on 29 November at 18:15 GMT.
Task started 18:15:01 and exited 0; success receipt written 18:15:05.451 and
Application event 4100 logged 18:15:05.490. Receipt:
`G:\RatRace_Staging\backup-operations\check-status.json`.
Independent verification also passed all 5,161 entries. The 17:15 miss did not
recur, so the unattended-check follow-up is closed. No manual task launch, repair,
service change or live access was needed. The earlier lock-collision explanation
remains an inference, not a confirmed root cause.

## Microsoft escalation checked

On 29 November, searched all folders of the signed-in Greg.Jones mailbox for
case `01M8H67433KDT0E7DWGKYYEKH1`. Results showed the automated response dated
28 November 13:46 and the human-review escalation sent at 14:18, with no newer
case reply found. No message was sent. Outlook inbox placement remains unresolved.
Successful verification/reset from Junk does not close this acceptance item.

## Remaining boundaries

- Await or explicitly disposition Outlook inbox placement before public opening.
- Complete Google production branding/public links, consent recording and
  verification during separately authorized admin-first live setup.
- Authorize live provisioning separately, with fresh live configuration and a
  clean approved seed installation. Never clone staging accounts or secrets.
- Complete final RR1 source reconciliation before opening claims/updates.
- Keep RR2 activation separate from the initial community release.

Existing account, provider, artwork, content, admin-preview and restore acceptance
is retained. Six optional artwork items and off-host backup remain deferred.
Live was neither accessed nor changed by this handover.

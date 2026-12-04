"""Maintain a participant's primary channel while holding their row lock."""

from django.db import transaction

from .models import Participant, StreamingAccount


STREAMING_PROVIDERS = (StreamingAccount.Provider.TWITCH, StreamingAccount.Provider.YOUTUBE)


def eligible_channels(participant):
    return participant.streaming_accounts.filter(
        provider__in=STREAMING_PROVIDERS, status=StreamingAccount.Status.CONNECTED,
    )


def reconcile_primary_channel(participant):
    eligible = eligible_channels(participant)
    if eligible.filter(pk=participant.primary_streaming_account_id).exists():
        return
    primary = eligible.order_by("connected_at", "pk").values_list("pk", flat=True).first()
    if participant.primary_streaming_account_id != primary:
        participant.primary_streaming_account_id = primary
        participant.save(update_fields=("primary_streaming_account",))


@transaction.atomic
def mark_twitch_reconnect_required(account):
    participant = Participant.objects.select_for_update().get(pk=account.participant_id)
    StreamingAccount.objects.filter(pk=account.pk).update(status=StreamingAccount.Status.RECONNECT_REQUIRED)
    reconcile_primary_channel(participant)

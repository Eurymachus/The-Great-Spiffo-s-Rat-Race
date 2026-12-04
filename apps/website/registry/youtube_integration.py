from administration.provider_credentials import get_provider_credentials, ProviderConfigurationError
import json
import logging
import secrets
from datetime import datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import transaction
from django.utils import timezone

from .streaming import decrypt_token, encrypt_token, TwitchIntegrationError
from .primary_streaming import reconcile_primary_channel


logger = logging.getLogger(__name__)


YOUTUBE_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
YOUTUBE_TOKEN_URL = "https://oauth2.googleapis.com/token"
YOUTUBE_REVOKE_URL = "https://oauth2.googleapis.com/revoke"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
YOUTUBE_CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
YOUTUBE_PLAYLIST_ITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_STATE_SESSION_KEY = "youtube_oauth_state"
YOUTUBE_SCOPES = (
    "openid",
    "https://www.googleapis.com/auth/youtube.readonly",
)


class YouTubeIntegrationError(Exception):
    def __init__(self, message, status=None, reason=""):
        super().__init__(message)
        self.status = status
        self.reason = reason


def youtube_is_configured():
    try:
        credentials = _provider_credentials()
    except YouTubeIntegrationError:
        return False
    return all(
        (
            credentials.client_id,
            credentials.client_secret,
            credentials.redirect_uri,
            settings.STREAMING_TOKEN_ENCRYPTION_KEY,
        )
    )


def _json_request(url, *, data=None, headers=None):
    encoded = urlencode(data).encode("ascii") if data is not None else None
    request = Request(
        url,
        data=encoded,
        headers={"User-Agent": "TGSRR-Website/1.0", **(headers or {})},
    )
    try:
        with urlopen(request, timeout=settings.YOUTUBE_HTTP_TIMEOUT_SECONDS) as response:
            body = response.read()
            return json.loads(body.decode("utf-8")) if body else {}
    except HTTPError as exc:
        error_reason = ""
        try:
            error_payload = json.loads(exc.read().decode("utf-8"))
            error = error_payload.get("error", {})
            error_reason = error if isinstance(error, str) else ""
            error_details = error.get("errors", []) if isinstance(error, dict) else []
            if error_details:
                error_reason = error_details[0].get("reason", "")
        except (AttributeError, UnicodeDecodeError, ValueError):
            pass
        logger.warning(
            "YouTube API request failed with HTTP %s and reason %s.",
            exc.code,
            error_reason or "unknown",
        )
        if error_reason in {"accessNotConfigured", "serviceDisabled"}:
            message = (
                "YouTube Data API v3 is not enabled for this Google Cloud project. "
                "Enable it, wait a few minutes, then connect again."
            )
        elif error_reason in {"insufficientPermissions", "forbidden"}:
            message = (
                "Google did not grant permission to read this YouTube channel. "
                "Please connect again and approve YouTube access."
            )
        elif error_reason in {"dailyLimitExceeded", "quotaExceeded"}:
            message = "The YouTube API quota is currently exhausted. Please try again later."
        else:
            message = "YouTube could not complete the request. Please try again."
        raise YouTubeIntegrationError(
            message,
            status=exc.code,
            reason=error_reason,
        ) from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise YouTubeIntegrationError(
            "YouTube could not complete the request. Please try again."
        ) from exc


def begin_youtube_authorization(request):
    from .models import YouTubeRevocation
    if request.user.deletion_requested_at:
        raise YouTubeIntegrationError("YouTube cannot be connected while account closure is pending.")
    if YouTubeRevocation.objects.filter(participant=request.user).exists():
        raise YouTubeIntegrationError("YouTube disconnection is still being completed. Please try again later.")
    credentials = _provider_credentials()
    if not youtube_is_configured():
        raise YouTubeIntegrationError("YouTube connection is not configured.")
    state = secrets.token_urlsafe(32)
    request.session[YOUTUBE_STATE_SESSION_KEY] = {
        "value": state,
        "created_at": timezone.now().timestamp(),
    }
    params = {
        "response_type": "code",
        "client_id": credentials.client_id,
        "redirect_uri": credentials.redirect_uri,
        "scope": " ".join(YOUTUBE_SCOPES),
        "state": state,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
    }
    return f"{YOUTUBE_AUTHORIZE_URL}?{urlencode(params)}"


def consume_youtube_state(request, supplied_state):
    stored = request.session.pop(YOUTUBE_STATE_SESSION_KEY, None)
    if not stored or not secrets.compare_digest(
        stored.get("value", ""), supplied_state or ""
    ):
        raise YouTubeIntegrationError(
            "The YouTube connection request could not be verified."
        )
    if timezone.now().timestamp() - stored.get("created_at", 0) > 600:
        raise YouTubeIntegrationError(
            "The YouTube connection request expired. Please try again."
        )


def exchange_youtube_code(code):
    credentials = _provider_credentials(required=True)
    return _json_request(
        YOUTUBE_TOKEN_URL,
        data={
            "client_id": credentials.client_id,
            "client_secret": credentials.client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": credentials.redirect_uri,
        },
    )


def fetch_google_identity(access_token):
    identity = _json_request(
        GOOGLE_USERINFO_URL,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    if not identity.get("sub"):
        raise YouTubeIntegrationError("Google returned an invalid account identity.")
    return identity


def fetch_youtube_channel(access_token):
    query = urlencode({"part": "snippet", "mine": "true", "maxResults": 1})
    response = _json_request(
        f"{YOUTUBE_CHANNELS_URL}?{query}",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    items = response.get("items") or []
    if not items or not items[0].get("id"):
        raise YouTubeIntegrationError(
            "No YouTube channel was found for the selected Google account."
        )
    channel = items[0]
    if not channel.get("snippet", {}).get("title"):
        raise YouTubeIntegrationError("YouTube returned an invalid channel identity.")
    return channel


def refresh_youtube_token(account):
    credentials = _provider_credentials(required=True)
    refresh_token = decrypt_token(account.encrypted_refresh_token)
    if not refresh_token:
        raise YouTubeIntegrationError("Reconnect YouTube to renew access.", status=401, reason="invalid_grant")
    token_data = _json_request(
        YOUTUBE_TOKEN_URL,
        data={
            "client_id": credentials.client_id,
            "client_secret": credentials.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        },
    )
    access_token = token_data.get("access_token")
    if not access_token:
        raise YouTubeIntegrationError("YouTube returned an incomplete credential response.")
    account.encrypted_access_token = encrypt_token(access_token)
    account.token_expires_at = timezone.now() + timedelta(
        seconds=int(token_data.get("expires_in", 0))
    )
    account.token_validated_at = timezone.now()
    account.status = account.Status.CONNECTED
    account.save(
        update_fields=(
            "encrypted_access_token",
            "token_expires_at",
            "token_validated_at",
            "status",
        )
    )
    return access_token


def get_valid_youtube_token(account):
    token = decrypt_token(account.encrypted_access_token)
    if not token:
        raise YouTubeIntegrationError("Reconnect YouTube to restore access.", status=401)
    if account.token_expires_at and account.token_expires_at > timezone.now() + timedelta(minutes=2):
        return token
    return refresh_youtube_token(account)


def _youtube_api(url, token, params):
    return _json_request(
        f"{url}?{urlencode(params)}",
        headers={"Authorization": f"Bearer {token}"},
    )


def _youtube_duration_seconds(value):
    total = 0
    number = ""
    for character in (value or "").removeprefix("PT"):
        if character.isdigit():
            number += character
        elif number and character in "HMS":
            total += int(number) * {"H": 3600, "M": 60, "S": 1}[character]
            number = ""
    return total or None


def _refresh_youtube_media(account):
    from .models import StreamingMedia

    expire_youtube_picker_cache()
    token = get_valid_youtube_token(account)
    channel_response = _youtube_api(
        YOUTUBE_CHANNELS_URL,
        token,
        {"part": "snippet,contentDetails", "id": account.channel_identity, "maxResults": 1},
    )
    channels = channel_response.get("items") or []
    if channels and channels[0].get("snippet", {}).get("title"):
        save_channel_metadata(account, channels[0])
    uploads_id = (
        channels[0].get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if channels
        else None
    )
    if not uploads_id:
        raise YouTubeIntegrationError("YouTube could not find this channel's video list.")

    playlist_response = _youtube_api(
        YOUTUBE_PLAYLIST_ITEMS_URL,
        token,
        {
            "part": "contentDetails",
            "playlistId": uploads_id,
            "maxResults": 20,
        },
    )
    video_ids = [
        item.get("contentDetails", {}).get("videoId")
        for item in playlist_response.get("items") or []
    ]
    video_ids = [value for value in video_ids if value]
    if not video_ids:
        StreamingMedia.objects.filter(account=account).delete()
        return 0, 0

    response = _youtube_api(
        YOUTUBE_VIDEOS_URL,
        token,
        {
            "part": "snippet,contentDetails,liveStreamingDetails,status",
            "id": ",".join(video_ids),
            "maxResults": 20,
        },
    )
    videos = [
        item for item in response.get("items") or []
        if item.get("status", {}).get("privacyStatus") == "public"
    ]
    with transaction.atomic():
        for item in videos:
            snippet = item.get("snippet", {})
            thumbnails = snippet.get("thumbnails", {})
            thumbnail = thumbnails.get("medium") or thumbnails.get("default") or {}
            StreamingMedia.objects.update_or_create(
                account=account,
                kind=StreamingMedia.Kind.VIDEO,
                provider_media_id=item["id"],
                defaults={
                    "parent_media_id": "",
                    "title": snippet.get("title", ""),
                    "canonical_url": f"https://www.youtube.com/watch?v={item['id']}",
                    "thumbnail_url": thumbnail.get("url", ""),
                    "published_at": _parse_youtube_datetime(snippet.get("publishedAt")),
                    "duration_seconds": _youtube_duration_seconds(
                        item.get("contentDetails", {}).get("duration")
                    ),
                    "metadata_snapshot": item,
                },
            )
        StreamingMedia.objects.filter(account=account).exclude(
            provider_media_id__in=[item["id"] for item in videos]
        ).delete()
    return len(videos), 0


def _parse_youtube_datetime(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def apply_youtube_credentials(account, token_data, identity, channel):
    from .models import Participant, StreamingAccount, YouTubeRevocation
    owner = Participant.objects.select_for_update().get(pk=account.participant_id)
    if owner.deletion_requested_at:
        raise YouTubeIntegrationError("YouTube cannot be connected while account closure is pending.")
    if account.pk:
        current = StreamingAccount.objects.select_for_update().filter(pk=account.pk).first()
        if current:
            account.encrypted_refresh_token = current.encrypted_refresh_token
    if YouTubeRevocation.objects.filter(participant=account.participant).exists():
        raise YouTubeIntegrationError("YouTube disconnection is still being completed. Please try again later.")
    account.provider_identity = identity["sub"]
    account.channel_identity = channel["id"]
    account.display_name = channel["snippet"]["title"]
    account.channel_url = f"https://www.youtube.com/channel/{channel['id']}"
    account.granted_scopes = str(token_data.get("scope", "")).split()
    account.provider_metadata = {"channel": channel}
    account.encrypted_access_token = encrypt_token(token_data["access_token"])
    refresh_token = token_data.get("refresh_token")
    if refresh_token:
        account.encrypted_refresh_token = encrypt_token(refresh_token)
    account.token_expires_at = timezone.now() + timedelta(
        seconds=int(token_data.get("expires_in", 0))
    )
    account.token_validated_at = timezone.now()
    account.refreshed_at = timezone.now()
    account.status = account.Status.CONNECTED
    account.save()
    reconcile_primary_channel(owner)


def queue_youtube_revocation(account, *, retain_participant=True):
    from .models import YouTubeRevocation
    encrypted = account.encrypted_refresh_token or account.encrypted_access_token
    if encrypted:
        job = YouTubeRevocation.objects.create(
            participant=account.participant if retain_participant else None, encrypted_token=encrypted,
        )
        return job
    return None


def revoke_youtube_account(account):
    job = queue_youtube_revocation(account)
    if job:
        attempt_revocation(job)


@transaction.atomic
def disconnect_youtube_for_closure(participant):
    from .models import Participant, StreamingAccount
    participant = Participant.objects.select_for_update().get(pk=participant.pk)
    for account in StreamingAccount.objects.select_for_update().filter(participant=participant, provider="youtube"):
        # The hourly worker sends this only after the closure request commits.
        queue_youtube_revocation(account)
        account.delete()
    reconcile_primary_channel(participant)


def attempt_revocation(job):
    try:
        _json_request(YOUTUBE_REVOKE_URL, data={"token": decrypt_token(job.encrypted_token)})
    except (YouTubeIntegrationError, TwitchIntegrationError, ImproperlyConfigured) as exc:
        if getattr(exc, "reason", "") == "invalid_token":
            job.delete()
            return
        job.attempts += 1
        job.last_status = getattr(exc, "status", None)
        job.next_attempt_at = timezone.now() + timedelta(minutes=min(60, 2 ** min(job.attempts, 6)))
        job.save(update_fields=("attempts", "last_status", "next_attempt_at"))
        logger.warning("YouTube revocation pending: job=%s attempt=%s status=%s", job.pk, job.attempts, job.last_status)
        return
    job.delete()


def clear_channel_metadata(account):
    account.display_name = "YouTube"
    account.channel_url = ""
    account.provider_metadata = {}
    account.refreshed_at = None
    account.save(update_fields=("display_name", "channel_url", "provider_metadata", "refreshed_at"))
    account.media.all().delete()


@transaction.atomic
def invalidate_youtube_consent(account):
    from .models import Participant
    participant = Participant.objects.select_for_update().get(pk=account.participant_id)
    clear_channel_metadata(account)
    account.status = account.Status.RECONNECT_REQUIRED
    account.encrypted_access_token = ""
    account.encrypted_refresh_token = ""
    account.token_expires_at = None
    account.token_validated_at = None
    account.granted_scopes = []
    account.save(update_fields=("status", "encrypted_access_token", "encrypted_refresh_token",
                                "token_expires_at", "token_validated_at", "granted_scopes"))
    reconcile_primary_channel(participant)


def save_channel_metadata(account, channel):
    if channel.get("id") != account.channel_identity or not channel.get("snippet", {}).get("title"):
        raise YouTubeIntegrationError("YouTube returned an unexpected channel identity.")
    account.display_name = channel["snippet"]["title"]
    account.channel_url = f"https://www.youtube.com/channel/{account.channel_identity}"
    account.provider_metadata = {"channel": channel}
    account.refreshed_at = timezone.now()
    account.save(update_fields=("display_name", "channel_url", "provider_metadata", "refreshed_at"))


def handle_consent_error(account, exc):
    # An expired access token or client configuration error alone is not revoked consent.
    if exc.reason == "invalid_grant":
        invalidate_youtube_consent(account)


def refresh_youtube_media(account):
    from .models import Participant, StreamingAccount
    with transaction.atomic():
        Participant.objects.select_for_update().get(pk=account.participant_id)
        current = StreamingAccount.objects.select_for_update().get(pk=account.pk)
        if current.status != current.Status.CONNECTED:
            raise YouTubeIntegrationError("Reconnect YouTube to restore access.")
        try:
            try:
                return _refresh_youtube_media(current)
            except YouTubeIntegrationError as exc:
                if exc.status != 401 or exc.reason == "invalid_client":
                    raise
                refresh_youtube_token(current)
                return _refresh_youtube_media(current)
        except YouTubeIntegrationError as exc:
            handle_consent_error(current, exc)
            error = exc
    # Raise outside the transaction so cleanup is committed.
    raise error


def maintain_youtube_accounts():
    from django.db.models import Q
    from .models import Participant, StreamingAccount, YouTubeRevocation
    now = timezone.now()
    counts = {"checked": 0, "failed": 0, "expired": 0, "pending_revocations": 0}
    for pk in YouTubeRevocation.objects.filter(next_attempt_at__lte=now).values_list("pk", flat=True)[:50]:
        with transaction.atomic():
            job = YouTubeRevocation.objects.select_for_update().filter(pk=pk, next_attempt_at__lte=now).first()
            if job:
                attempt_revocation(job)
    due = StreamingAccount.objects.filter(provider="youtube").filter(
        Q(refreshed_at__isnull=True) | Q(refreshed_at__lte=now-timedelta(days=1)) |
        Q(token_validated_at__isnull=True) | Q(token_validated_at__lte=now-timedelta(days=1))
    )
    for pk, participant_id in due.values_list("pk", "participant_id").iterator():
        with transaction.atomic():
            if not Participant.objects.select_for_update().filter(pk=participant_id).first():
                continue
            account = StreamingAccount.objects.select_for_update().filter(pk=pk).first()
            if not account:
                continue
            if not account.refreshed_at or account.refreshed_at <= now-YOUTUBE_PICKER_CACHE_AGE:
                clear_channel_metadata(account)
                counts["expired"] += 1
            if account.status != account.Status.CONNECTED:
                continue
            try:
                token = refresh_youtube_token(account)
                channel = fetch_youtube_channel(token)
                save_channel_metadata(account, channel)
                counts["checked"] += 1
            except (YouTubeIntegrationError, TwitchIntegrationError, ImproperlyConfigured) as exc:
                if isinstance(exc, YouTubeIntegrationError):
                    handle_consent_error(account, exc)
                counts["failed"] += 1
                logger.warning("YouTube maintenance failed: status=%s reason=%s", getattr(exc, "status", None), getattr(exc, "reason", "") or "unknown")
    counts["pending_revocations"] = YouTubeRevocation.objects.count()
    return counts


def _provider_credentials(required=False):
    try:
        credentials = get_provider_credentials("youtube")
        if required and not (credentials.client_id and credentials.client_secret):
            raise ProviderConfigurationError()
        return credentials
    except ProviderConfigurationError:
        raise YouTubeIntegrationError("Youtube connection configuration is unavailable.") from None


# Expire before the 30-day limit, allowing room for an hourly worker tick.
YOUTUBE_PICKER_CACHE_AGE = timedelta(days=29)


def expire_youtube_picker_cache(*, now=None):
    from .models import StreamingMedia
    cutoff = (now or timezone.now()) - YOUTUBE_PICKER_CACHE_AGE
    count, _ = StreamingMedia.objects.filter(
        account__provider="youtube", refreshed_at__lte=cutoff,
    ).delete()
    return count

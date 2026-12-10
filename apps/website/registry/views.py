import asyncio
import logging
import re
import uuid
import math
from datetime import timedelta, timezone as datetime_timezone
from smtplib import SMTPException

from django.conf import settings
from administration.provider_credentials import ProviderConfigurationError
from config.release_controls import enabled, admin_preview, current_state
from config.account_audit import record as record_account_event
from config.staging_email import StagingEmailBlocked
from operations.process_control import stop_requested
from operations.runtime_state import rate_limit_retry_at
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import Group
from django.contrib.auth import login as auth_login
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core import signing
from django.core.exceptions import ImproperlyConfigured
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404, JsonResponse, QueryDict, StreamingHttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils import timezone
from django.utils.timesince import timesince
from django.views.decorators.http import require_http_methods
from django.template.loader import render_to_string
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.utils.http import url_has_allowed_host_and_scheme

from pages.models import Page, PageBlock, PageSection

from .forms import (
    AccountClosureRequestForm,
    CountrySettingsForm,
    AgeEligibilityForm,
    AvatarUploadForm,
    PasswordResetRequestForm,
    RegistrationForm,
    CorrectRegistrationEmailForm, ResendVerificationForm,
    SignInForm,
    LegacyRunSubmissionForm,
    RunEvidenceUpdateForm,
    RunSubmissionForm,
    ModReviewRequestForm,
    validate_registration_email,
    validate_registration_nickname,
)
from .avatar_moderation import InvalidAvatar, remove_avatar, submit_avatar
from .models import (
    ChallengeMode,
    ChallengeRun,
    LegacyRun,
    LegacyRunClaim,
    LegacyRunSubmission,
    ExploitRuling,
    Notification,
    Participant,
    ParticipantChallengeModeLimit,
    RunSubmission,
    RunSubmissionEvidenceRevision,
    StreamingAccount,
    StreamingMedia,
    WorkshopMod,
)
from .run_exports import InvalidRunExport
from .run_block_cache import attach_verified_blocks, decode_run_export_cached
from .run_review import capture_preapproval_assessment
from .submission_evidence import record_evidence_revision
from .submission_approval import route_run
from .run_public import build_public_run_context
from .ranking_pages import ranking_origin, run_board
from .vod_evidence import parse_vod_url
from .steam_workshop import (
    SteamWorkshopError,
    MOD_ID_PATTERN,
    fetch_project_zomboid_workshop_item,
    search_project_zomboid_workshop_items,
)
from .challenge_modes import resolve_challenge_mode
from .workshop_catalogue import public_workshop_entries
from .notifications import notify
from .primary_streaming import (
    STREAMING_PROVIDERS, eligible_channels, mark_twitch_reconnect_required, reconcile_primary_channel,
)
from .legacy_submissions import calculate_legacy_progress
from .rate_limit import exceeded, request_ip
from .tokens import create_verification_token, read_verification_token
from .turnstile import validate_turnstile, turnstile_site_key
from .streaming import (
    TwitchIntegrationError,
    apply_twitch_credentials,
    begin_twitch_authorization,
    consume_twitch_state,
    exchange_twitch_code,
    revoke_twitch_account,
    refresh_twitch_media,
    twitch_is_configured,
    validate_twitch_token,
)


class SubmissionBlocked(Exception):
    """Raised when a valid export cannot enter the submission workflow."""


def effective_run_limits(participant, challenge_mode):
    override = ParticipantChallengeModeLimit.objects.filter(
        participant=participant,
        challenge_mode=challenge_mode,
    ).filter(Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())).first()
    active = challenge_mode.max_active_runs_per_participant
    pending_deceased = challenge_mode.max_pending_deceased_runs_per_participant
    if override:
        if override.max_active_runs is not None:
            active = override.max_active_runs
        if override.max_pending_deceased_runs is not None:
            pending_deceased = override.max_pending_deceased_runs
    return active, pending_deceased


def submission_media_payload(form, kind):
    return [
        {
            "value": str(item.pk),
            "title": item.title or item.provider_media_id,
            "thumbnail_url": item.thumbnail_url,
            "published_at": item.published_at.isoformat() if item.published_at else "",
            "duration_seconds": item.duration_seconds,
            "provider": item.account.provider,
        }
        for item in form.media_by_id.values()
        if item.kind == kind
    ]

from .discord_integration import (
    DiscordIntegrationError,
    apply_discord_credentials,
    begin_discord_authorization,
    consume_discord_state,
    discord_is_configured,
    exchange_discord_code,
    fetch_discord_identity,
    revoke_discord_account,
)
from .youtube_integration import (
    YouTubeIntegrationError,
    apply_youtube_credentials,
    begin_youtube_authorization,
    consume_youtube_state,
    exchange_youtube_code,
    fetch_google_identity,
    fetch_youtube_channel,
    refresh_youtube_media,
    revoke_youtube_account,
    youtube_is_configured,
)
from .verification_email import send_password_reset_email, send_verification_email


logger = logging.getLogger(__name__)


def managed_page_queryset():
    return Page.objects.prefetch_related(
        "sections__blocks__items",
        "sections__blocks__gallery_images__image",
    )


def prepare_managed_page(page):
    if not page:
        return page
    column_counts = {
        "single": 1,
        "two": 2,
        "wide_left": 2,
        "wide_right": 2,
        "three": 3,
        "four": 4,
    }
    for section in page.sections.all():
        columns = [[] for _ in range(column_counts.get(section.layout, 1))]
        for block in section.blocks.all():
            if block.is_visible:
                columns[min(block.column, len(columns) - 1)].append(block)
        section.render_columns = columns
        if section.section_type == PageSection.SectionType.TABS:
            section.render_tabs = [
                {"config": config, "blocks": columns[index], "index": index}
                for index, config in enumerate(section.normalised_tabs())
            ]
    return page


def home(request, *, privacy_auto_open=False, about_auto_open=False):
    page = get_object_or_404(
        managed_page_queryset(), slug="home", is_published=True
    )
    if not page.is_visible_to(request.user):
        raise Http404
    prepare_managed_page(page)
    return render(request, "registry/home.html", {"managed_page": page, "privacy_auto_open": privacy_auto_open, "about_auto_open": about_auto_open})


def page_detail(request, page_path):
    page = get_object_or_404(
        managed_page_queryset(), public_path=page_path.strip("/"), is_published=True
    )
    if not page.is_visible_to(request.user):
        raise Http404
    if page.slug == "home":
        return redirect("registry:home")
    prepare_managed_page(page)
    context = {"managed_page": page}
    if (page.slug, page.public_path) == ("challenge-rules", "rules"):
        for section in page.sections.all():
            if not section.is_visible:
                continue
            if section.section_type == PageSection.SectionType.CONTENT and section.layout == PageSection.Layout.SINGLE:
                blocks = section.render_columns[0]
                roles = [(block.block_type, block.text_role) for block in blocks]
                stock_intro = [
                    (PageBlock.BlockType.SEPARATOR, PageBlock.TextRole.PARAGRAPH),
                    (PageBlock.BlockType.TEXT, PageBlock.TextRole.EYEBROW),
                    (PageBlock.BlockType.TEXT, PageBlock.TextRole.PARAGRAPH),
                ]
                seeded_intro = [
                    (PageBlock.BlockType.TEXT, PageBlock.TextRole.EYEBROW),
                    (PageBlock.BlockType.TEXT, PageBlock.TextRole.HEADING),
                    (PageBlock.BlockType.TEXT, PageBlock.TextRole.PARAGRAPH),
                ]
                if roles in (stock_intro, seeded_intro) and all(
                    block.audience == PageBlock.Audience.EVERYONE for block in blocks
                ):
                    context.update(
                        rules_intro=section,
                        rules_kicker=page.title if roles == stock_intro else blocks[0].content,
                        rules_heading=blocks[1].content,
                        rules_description=blocks[2].content,
                    )
            break
    return render(request, "registry/page.html", context)


def legacy_page(request, slug):
    page = get_object_or_404(Page, slug=slug, is_published=True)
    if not page.is_visible_to(request.user):
        raise Http404
    return redirect(page.get_absolute_url(), permanent=True)


@require_http_methods(["GET", "POST"])
def sign_in(request):
    if request.user.is_authenticated:
        return redirect("registry:account")
    form = SignInForm(request=request, data=request.POST or None)
    next_url = request.POST.get("next") or request.GET.get("next") or reverse("registry:account")
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_url = reverse("registry:account")
    if request.method == "POST" and form.is_valid():
        auth_login(request, form.get_user())
        request.account_audit_outcome = "signed-in"
        request.account_audit_participant = form.get_user()
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"signed_in": True, "redirect": next_url})
        return redirect(next_url)
    if request.method == "POST" and not hasattr(request, "account_audit_outcome"):
        request.account_audit_outcome = "validation-rejected"
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "signed_in": False,
                "error": "The email or password was not recognised, or this account is not yet active.",
            },
            status=400,
        )
    return render(request, "registry/login.html", {"form": form, "next": next_url})


AGE_ELIGIBILITY_SESSION_KEY = "registration_age_eligibility"
AGE_ELIGIBILITY_HANDOFF_KEY = "registration_age_eligibility_handoff"
AGE_ELIGIBILITY_SESSION_SECONDS = 60 * 60


def has_current_age_eligibility(request):
    eligibility = request.session.get(AGE_ELIGIBILITY_SESSION_KEY, {})
    checked_at = eligibility.get("checked_at")
    if (
        eligibility.get("policy_version") != settings.AGE_ELIGIBILITY_POLICY_VERSION
        or not isinstance(checked_at, (int, float))
    ):
        return False
    return timezone.now().timestamp() - checked_at <= AGE_ELIGIBILITY_SESSION_SECONDS


def is_hard_refresh(request):
    cache_control = request.headers.get("Cache-Control", "").casefold()
    pragma = request.headers.get("Pragma", "").casefold()
    return (
        "no-cache" in cache_control
        or "max-age=0" in cache_control
        or "no-cache" in pragma
    )


def deliver_account_email(request, participant, sender, url):
    request.account_audit_participant = participant
    try:
        accepted = sender(participant, url)
    except (StagingEmailBlocked, SMTPException, OSError, ProviderConfigurationError) as exc:
        record_account_event(request, "email-failed", participant=participant, error=exc)
        return False
    if not accepted:
        record_account_event(request, "email-failed-no-acceptance", participant=participant)
        return False
    record_account_event(request, "email-accepted-by-backend", participant=participant)
    return True


def issue_verification(participant, request):
    verification_url = request.build_absolute_uri(
        reverse(
            "registry:verify",
            kwargs={"token": create_verification_token(participant)},
        )
    )
    if not deliver_account_email(request, participant, send_verification_email, verification_url):
        return None
    participant.verification_sent_at = timezone.now()
    participant.save(update_fields=("verification_sent_at",))
    return verification_url


@sensitive_post_parameters("value")
@never_cache
@require_http_methods(["POST"])
def validate_registration_field(request):
    if not has_current_age_eligibility(request):
        return JsonResponse({"error": "Registration eligibility has expired."}, status=403)
    if exceeded("signup-validation-ip", request_ip(request), 120, 60):
        return JsonResponse({"error": "Too many validation requests."}, status=429)

    field_name = request.POST.get("field", "")
    value = request.POST.get("value", "")
    if field_name not in {"nickname", "email", "password"}:
        return JsonResponse({"error": "Unsupported registration field."}, status=400)
    if not value:
        return JsonResponse({"valid": False, "errors": []})

    try:
        if field_name == "nickname":
            cleaned_value = RegistrationForm.base_fields["nickname"].clean(value)
            validate_registration_nickname(cleaned_value)
            message = "This nickname is available."
        elif field_name == "email":
            cleaned_value = RegistrationForm.base_fields["email"].clean(value)
            validate_registration_email(cleaned_value)
            message = "This email address is available."
        else:
            validate_password(value)
            message = "This password meets the requirements."
    except ValidationError as exc:
        return JsonResponse({"valid": False, "errors": list(exc.messages)})

    return JsonResponse({"valid": True, "errors": [], "message": message})


@require_http_methods(["GET", "POST"])
def register(request):
    is_staff_theme_preview = (
        request.method == "GET"
        and request.GET.get("theme-preview")
        and request.user.is_authenticated
        and request.user.has_perm("branding.change_websitetheme")
    )
    is_admin_registration_preview = (
        request.method == "GET" and request.user.is_superuser and admin_preview("registration", request.user)
    )
    if request.user.is_authenticated and not (is_staff_theme_preview or is_admin_registration_preview):
        return redirect("registry:account")
    if request.method == "GET":
        is_age_gate_handoff = request.session.pop(AGE_ELIGIBILITY_HANDOFF_KEY, False)
        if is_hard_refresh(request) and not is_age_gate_handoff:
            request.session.pop(AGE_ELIGIBILITY_SESSION_KEY, None)
    if request.method == "POST" and "age_gate_submission" in request.POST:
        age_form = AgeEligibilityForm(request.POST)
        if age_form.is_valid():
            request.session[AGE_ELIGIBILITY_SESSION_KEY] = {
                "checked_at": timezone.now().timestamp(),
                "policy_version": settings.AGE_ELIGIBILITY_POLICY_VERSION,
            }
            request.session[AGE_ELIGIBILITY_HANDOFF_KEY] = True
            return redirect("registry:register")
        request.account_audit_outcome = "age-validation-rejected"
        return render(
            request,
            "registry/register.html",
            {"age_form": age_form, "show_age_gate": True},
            status=400,
        )

    age_eligible = has_current_age_eligibility(request) or bool(is_staff_theme_preview) or is_admin_registration_preview
    if not age_eligible:
        if request.method == "POST":
            return redirect("registry:register")
        return render(
            request,
            "registry/register.html",
            {"age_form": AgeEligibilityForm(), "show_age_gate": True},
        )

    form = RegistrationForm(request.POST or None)
    status = 200
    if request.method == "POST" and exceeded(
        "signup-ip",
        request_ip(request),
        settings.SIGNUP_RATE_LIMIT,
        settings.SIGNUP_RATE_WINDOW_SECONDS,
    ):
        form.add_error(None, "Too many signup attempts. Please wait and try again.")
        status = 429
    elif request.method == "POST" and form.is_valid():
        if not validate_turnstile(
            request.POST.get("cf-turnstile-response", ""), request_ip(request)
        ):
            request.account_audit_outcome = "captcha-rejected"
            form.add_error(None, "Please complete the human verification and try again.")
            return render(
                request,
                "registry/register.html",
                {
                    "form": form,
                    "turnstile_site_key": turnstile_site_key(),
                },
                status=400,
            )
        participant = Participant.objects.create_user(
            nickname=form.cleaned_data["nickname"],
            nationality=form.cleaned_data["nationality"],
            email=form.cleaned_data["email"],
            password=form.cleaned_data["password"],
            is_active=False,
            privacy_notice_acknowledged_at=timezone.now(),
            privacy_notice_version=settings.PRIVACY_NOTICE_VERSION,
            age_eligibility_confirmed_at=timezone.now(),
            age_policy_version=settings.AGE_ELIGIBILITY_POLICY_VERSION,
        )
        participant.groups.add(Group.objects.get_or_create(name="Participant")[0])
        notify(
            participant,
            title="Registration received",
            message="Your registration has been received. Verify your email address to activate your account.",
            destination=reverse("registry:account"),
        )
        verification_url = issue_verification(participant, request)
        request.account_audit_outcome = "registration-pending"
        request.session["registered_nickname"] = participant.nickname
        request.session["registered_participant_id"] = str(participant.pk)
        request.session["registration_mail_failed"] = verification_url is None
        request.session.pop(AGE_ELIGIBILITY_SESSION_KEY, None)
        request.session.pop(AGE_ELIGIBILITY_HANDOFF_KEY, None)
        request.session.pop("development_verification_url", None)
        if settings.DEBUG and verification_url:
            request.session["development_verification_url"] = verification_url
        return redirect("registry:thanks")
    if request.method == "POST":
        request.account_audit_outcome = "validation-rejected" if status != 429 else "rate-limited"
    return render(
        request,
        "registry/register.html",
        {
            "form": form,
            "turnstile_site_key": turnstile_site_key(),
            "display_only_preview": bool(is_staff_theme_preview or is_admin_registration_preview),
        },
        status=status,
    )


def registration_email_correction_enabled():
    return (settings.BASE_DIR / ".signup-email-correction-enabled").is_file()


def pending_registration_correction_allowed(participant, request):
    return bool(
        participant and request.session.get("registered_participant_id") == str(participant.pk)
        and participant.status == Participant.Status.PENDING and not participant.is_active
        and participant.registered_at >= timezone.now() - timedelta(seconds=settings.VERIFICATION_LINK_MAX_AGE)
        and enabled("registration", request.user)
        and registration_email_correction_enabled()
    )


@transaction.atomic
def correct_pending_email(request, participant, form):
    participant = Participant.objects.select_for_update().get(pk=participant.pk)
    if not pending_registration_correction_allowed(participant, request):
        return 403
    address = form.cleaned_data["email"]
    if address == participant.normalized_email:
        form.add_error("email", "Enter a different email address, or resend the verification email.")
        return 400
    if exceeded("signup-email-correction", str(participant.pk), settings.RESEND_EMAIL_RATE_LIMIT,
                settings.RESEND_RATE_WINDOW_SECONDS) or exceeded(
        "resend-email", address, settings.RESEND_EMAIL_RATE_LIMIT, settings.RESEND_RATE_WINDOW_SECONDS,
    ):
        form.add_error(None, "Too many requests. Please wait and try again.")
        return 429
    try:
        with transaction.atomic():
            participant.email = address
            participant.verification_revision = uuid.uuid4()
            participant.verification_sent_at = None
            participant.save(update_fields=("email", "normalized_email", "verification_revision", "verification_sent_at"))
    except IntegrityError:
        form.add_error("email", "We couldn’t use that address. Try a different one.")
        return 400
    verification_url = issue_verification(participant, request)
    request.session["registration_mail_failed"] = verification_url is None
    request.session.pop("development_verification_url", None)
    if settings.DEBUG and verification_url:
        request.session["development_verification_url"] = verification_url
    return 302


@never_cache
@require_http_methods(["GET", "POST"])
def thanks(request):
    if request.user.is_authenticated:
        return redirect("registry:account")
    nickname = request.session.get("registered_nickname")
    if not nickname:
        return redirect("registry:register")
    participant_id = request.session.get("registered_participant_id")
    # Older signup sessions only recorded the reserved nickname.
    lookup = {"pk": participant_id} if participant_id else {"nickname": nickname}
    participant = Participant.objects.filter(**lookup).first()
    if participant and participant.status == Participant.Status.VERIFIED:
        request.session.pop("development_verification_url", None)
        return render(
            request,
            "registry/verification_result.html",
            {"result": "verified", "participant": participant},
        )
    may_correct = pending_registration_correction_allowed(participant, request)
    status = 200
    correction_form = CorrectRegistrationEmailForm(request.POST if request.method == "POST" else None) if may_correct else None
    if request.method == "POST":
        if not may_correct:
            status = 403
        elif exceeded("resend-ip", request_ip(request), settings.RESEND_IP_RATE_LIMIT,
                      settings.RESEND_RATE_WINDOW_SECONDS):
            correction_form.add_error(None, "Too many requests. Please wait and try again.")
            status = 429
        elif not correction_form.is_valid():
            request.account_audit_outcome = "validation-rejected"
            status = 400
        else:
            status = correct_pending_email(request, participant, correction_form)
            if status == 302:
                return redirect("registry:thanks")
    context = {
        "nickname": nickname,
        "submitted_email": participant.email if may_correct else "",
        "correction_form": correction_form,
        "registration_mail_failed": (
            request.session.get("registration_mail_failed", False)
            and participant is not None
            and participant.verification_sent_at is None
        ),
        "development_verification_url": request.session.get(
            "development_verification_url"
        ),
    }
    return render(request, "registry/thanks.html", context, status=status)


@require_http_methods(["GET", "POST"])
def resend_verification(request):
    form = ResendVerificationForm(request.POST or None)
    development_verification_url = None
    submitted = False
    status = 200
    if request.method == "POST" and exceeded(
        "resend-ip",
        request_ip(request),
        settings.RESEND_IP_RATE_LIMIT,
        settings.RESEND_RATE_WINDOW_SECONDS,
    ):
        form.add_error(None, "Too many requests. Please wait and try again.")
        status = 429
    elif request.method == "POST" and form.is_valid() and exceeded(
        "resend-email",
        form.cleaned_data["email"],
        settings.RESEND_EMAIL_RATE_LIMIT,
        settings.RESEND_RATE_WINDOW_SECONDS,
    ):
        form.add_error(None, "Too many requests. Please wait and try again.")
        status = 429
    elif request.method == "POST" and form.is_valid():
        if not validate_turnstile(
            request.POST.get("cf-turnstile-response", ""), request_ip(request)
        ):
            request.account_audit_outcome = "captcha-rejected"
            form.add_error(None, "Please complete the human verification and try again.")
            status = 400
        else:
            submitted = True
            with transaction.atomic():
                participant = Participant.objects.select_for_update().filter(
                    normalized_email=form.cleaned_data["email"].casefold(),
                    status__in=(Participant.Status.PENDING, Participant.Status.EXPIRED),
                ).first()
                if participant:
                    participant.status = Participant.Status.PENDING
                    participant.save(update_fields=("status",))
                    verification_url = issue_verification(participant, request)
                    if settings.DEBUG and verification_url:
                        development_verification_url = verification_url
    if request.method == "POST" and status == 200 and not submitted:
        request.account_audit_outcome = "validation-rejected"
    return render(
        request,
        "registry/resend_verification.html",
        {
            "form": form,
            "submitted": submitted,
            "development_verification_url": development_verification_url,
            "turnstile_site_key": turnstile_site_key(),
        },
        status=status,
    )


@transaction.atomic
def verify(request, token):
    try:
        payload = read_verification_token(token)
    except signing.SignatureExpired:
        return render(
            request,
            "registry/verification_result.html",
            {"result": "expired"},
            status=400,
        )
    except signing.BadSignature:
        return render(
            request,
            "registry/verification_result.html",
            {"result": "invalid"},
            status=400,
        )

    participant = get_object_or_404(Participant.objects.select_for_update(), id=payload["participant_id"])
    request.account_audit_participant = participant
    revision = str(participant.verification_revision) if participant.verification_revision else None
    if participant.normalized_email != payload["email"] or payload.get("revision") != revision:
        return render(
            request,
            "registry/verification_result.html",
            {"result": "invalid"},
            status=400,
        )
    if participant.status in {
        Participant.Status.EXPIRED,
        Participant.Status.DISABLED,
        Participant.Status.REMOVED,
    }:
        return render(
            request,
            "registry/verification_result.html",
            {"result": "unavailable"},
            status=403,
        )
    if participant.status != Participant.Status.VERIFIED:
        participant.status = Participant.Status.VERIFIED
        participant.verified_at = timezone.now()
        participant.is_active = True
        participant.save(update_fields=("status", "verified_at", "is_active"))
        notify(
            participant,
            title="Account verified",
            message="Your email address has been verified and your participant account is ready.",
            destination=reverse("registry:account"),
        )

    return render(
        request,
        "registry/verification_result.html",
        {"result": "verified", "participant": participant},
    )


def _attach_profile_progress(runs, progress_cache=None):
    progress_cache = progress_cache if progress_cache is not None else {}
    prepared = list(runs)
    for run in prepared:
        if run.pk not in progress_cache:
            progress_cache[run.pk] = (
                build_public_run_context(run)["progress"]
                if run.status == ChallengeRun.Status.OFFICIAL
                and run.approved_submission_id
                else []
            )
        run.profile_progress = progress_cache[run.pk]
    return prepared


def account_dashboard_context(user):
    runs = user.challenge_runs.select_related(
        "challenge_mode", "approved_submission"
    ).prefetch_related(
        "submissions__challenge_mode"
    )
    if not enabled("rr2", user):
        runs = runs.none()
    legacy_run = user.claimed_legacy_runs.select_related(
        "current_submission", "best_submission"
    ).first()
    legacy_claim = None
    if legacy_run is None:
        legacy_claim = user.legacy_run_claims.select_related("run").first()
    legacy_dashboard_submission = None
    if legacy_run is not None:
        legacy_dashboard_submission = (
            legacy_run.current_submission
            if legacy_run.lifecycle == LegacyRun.Lifecycle.ACTIVE
            else legacy_run.best_submission
        )
    pending_legacy_submission = None
    if legacy_run is not None:
        pending_legacy_submission = legacy_run.submissions.filter(
            source=LegacyRunSubmission.Source.PARTICIPANT,
            status=LegacyRunSubmission.Status.RECEIVED,
        ).first()
    personal_best = (
        runs.filter(status=ChallengeRun.Status.OFFICIAL)
        .order_by("-current_kills", "first_submitted_at")
        .first()
    )
    progress_cache = {}
    if personal_best:
        _attach_profile_progress((personal_best,), progress_cache)
    active_runs = _attach_profile_progress(
        runs.filter(lifecycle_status=ChallengeRun.Lifecycle.ACTIVE), progress_cache
    )
    past_runs = list(runs.exclude(lifecycle_status=ChallengeRun.Lifecycle.ACTIVE))
    for dashboard_run in [*active_runs, *past_runs]:
        dashboard_run.evidence_missing = any(
            not submission.resolved_evidence_url and (not dashboard_run.challenge_mode or dashboard_run.challenge_mode.evidence_required) and submission.status in RunSubmission.moderation_queue_statuses()
            for submission in dashboard_run.submissions.all()
        )
    pending_by_run = {}
    pending_submissions = user.run_submissions.filter(
        status__in=RunSubmission.moderation_queue_statuses()
    ).select_related("run", "challenge_mode").order_by("run_id", "-submitted_at")
    if not enabled("rr2", user):
        pending_submissions = pending_submissions.none()
    for submission in pending_submissions:
        pending_run = pending_by_run.get(submission.run_id)
        if pending_run is None:
            submission.pending_submission_count = 1
            pending_by_run[submission.run_id] = submission
        else:
            pending_run.pending_submission_count += 1
    return {
        "personal_best": personal_best,
        "active_runs": active_runs,
        "past_runs": past_runs,
        "pending_runs": list(pending_by_run.values()),
        "pending_mods": user.submitted_workshop_mods.filter(
            ruling=WorkshopMod.Ruling.PENDING,
        ).only("title", "created_at").order_by("-created_at", "-pk"),
        "legacy_run": legacy_run,
        "legacy_claim": legacy_claim,
        "legacy_dashboard_submission": legacy_dashboard_submission,
        "pending_legacy_submission": pending_legacy_submission,
    }


@login_required
def account(request):
    context = account_dashboard_context(request.user)
    context["journey_items"] = (
        {"label": "Dashboard", "url": ""},
    )
    return render(
        request,
        "registry/account.html",
        context,
    )


@login_required
@require_http_methods(["GET"])
def participant_profile(request, participant_id):
    participant = get_object_or_404(
        Participant,
        pk=participant_id,
        status=Participant.Status.VERIFIED,
        is_active=True,
    )
    runs = participant.challenge_runs.filter(
        status=ChallengeRun.Status.OFFICIAL,
        approved_submission__status=RunSubmission.Status.APPROVED,
    ).select_related("challenge_mode", "approved_submission")
    if not enabled("rr2", request.user):
        runs = runs.none()
    legacy_run = participant.claimed_legacy_runs.select_related(
        "current_submission", "best_submission"
    ).first()
    legacy_submission = None
    if legacy_run is not None:
        legacy_submission = (
            legacy_run.current_submission
            if legacy_run.lifecycle == LegacyRun.Lifecycle.ACTIVE
            else legacy_run.best_submission
        )
    groups = {}
    for run in runs.order_by("challenge_mode__display_order", "challenge_mode_id", "first_submitted_at", "pk"):
        group = groups.setdefault(run.challenge_mode_id or run.challenge_mode_display, {
            "mode": run.challenge_mode_display, "runs": [], "mapped": bool(run.challenge_mode_id),
        })
        group["runs"].append(run)
    for group in groups.values():
        board = run_board(group["runs"][0])
        if board:
            group["mode"] = board["mode"]
        if group["mapped"]:
            group["best"] = max(group["runs"], key=lambda run: run.approved_submission.current_kills).pk
    channels = eligible_channels(participant).exclude(channel_url="").only("provider", "channel_url")
    return render(
        request,
        "registry/participant_profile.html",
        {
            "profile_participant": participant,
            "run_groups": groups.values(),
            "profile_channels": [channel for channel in channels if channel.channel_url.startswith("https://")],
            "board_origin": ranking_origin(request),
            "show_rr2_runs": enabled("rr2", request.user),
            "legacy_run": legacy_run,
            "legacy_submission": legacy_submission,
            "journey_items": (
                {"label": "Home", "url": reverse("registry:home")},
                {"label": "Racers"},
                {"label": participant.nickname, "url": ""},
            ),
        },
    )


@login_required
@require_http_methods(["POST"])
def claim_legacy_run(request, run_id):
    next_url = request.POST.get("next") or reverse("registry:account")
    if not url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = reverse("registry:account")

    with transaction.atomic():
        get_object_or_404(Participant.objects.select_for_update(), pk=request.user.pk)
        legacy_run = get_object_or_404(
            LegacyRun.objects.select_for_update(),
            pk=run_id,
        )
        if legacy_run.identity_removed:
            messages.error(request, "This retained Rat Race 1.0 result cannot be claimed.")
            return redirect(next_url)
        if legacy_run.claimed_participant_id:
            if legacy_run.claimed_participant_id == request.user.pk:
                messages.info(request, "This Rat Race 1.0 run is already linked to your account.")
            else:
                messages.error(request, "This Rat Race 1.0 run has already been claimed.")
            return redirect(next_url)

        if LegacyRun.objects.filter(claimed_participant=request.user).exclude(pk=run_id).exists():
            messages.error(request, "Your account is already linked to a Rat Race 1.0 run.")
            return redirect(next_url)

        if LegacyRunClaim.objects.filter(
            participant=request.user,
            status__in=(LegacyRunClaim.Status.PENDING, LegacyRunClaim.Status.APPROVED),
        ).exclude(run=legacy_run).exists():
            messages.error(request, "You already have a Rat Race 1.0 run claim awaiting review.")
            return redirect(next_url)

        claim, created = LegacyRunClaim.objects.get_or_create(
            run=legacy_run,
            participant=request.user,
            defaults={"status": LegacyRunClaim.Status.PENDING},
        )
        if created:
            messages.success(request, "Your Rat Race 1.0 run claim has been submitted for review.")
        elif claim.status == LegacyRunClaim.Status.PENDING:
            messages.info(request, "Your claim for this Rat Race 1.0 run is already awaiting review.")
        elif claim.status == LegacyRunClaim.Status.APPROVED:
            messages.info(request, "This Rat Race 1.0 run is already linked to your account.")
        else:
            claim.status = LegacyRunClaim.Status.PENDING
            claim.submitted_at = timezone.now()
            claim.reviewed_by = None
            claim.reviewed_at = None
            claim.review_note = ""
            claim.save(update_fields=(
                "status", "submitted_at", "reviewed_by", "reviewed_at", "review_note",
            ))
            messages.success(request, "Your Rat Race 1.0 run claim has been submitted for review.")

    return redirect(next_url)


@login_required
@require_http_methods(["GET"])
def public_run_detail(request, run_id):
    run = get_object_or_404(
        ChallengeRun.objects.select_related(
            "participant", "challenge_mode", "approved_submission"
        ),
        pk=run_id,
        status=ChallengeRun.Status.OFFICIAL,
        approved_submission__status=RunSubmission.Status.APPROVED,
        participant__status=Participant.Status.VERIFIED,
        participant__is_active=True,
    )
    context = build_public_run_context(run)
    profile_url = reverse("registry:participant_profile", args=(run.participant_id,))
    origin = ranking_origin(request)
    if origin:
        profile_url += "?" + origin["query"]
    board = run_board(run)
    submission = run.approved_submission
    evidence_url = ""
    parsed = parse_vod_url(submission.resolved_evidence_url)
    if parsed:
        provider, media_id = parsed
        videos = StreamingMedia.objects.filter(
            account__in=eligible_channels(run.participant), account__provider=provider,
            kind=StreamingMedia.Kind.VIDEO, provider_media_id=media_id,
        )
        if provider == "twitch" and videos.filter(metadata_snapshot__viewable="public").exists():
            evidence_url = f"https://www.twitch.tv/videos/{media_id}"
        elif provider == "youtube" and videos.filter(metadata_snapshot__status__privacyStatus="public").exists():
            evidence_url = f"https://www.youtube.com/watch?v={media_id}"
        if evidence_url and submission.evidence_start_seconds:
            separator = "&" if provider == "youtube" else "?"
            evidence_url += f"{separator}t={submission.evidence_start_seconds}s"
    context.update({
        "board_link": origin or board,
        "mode_board": board if origin and board and origin["url"].split("?", 1)[0].split("#", 1)[0] != board["url"] else None,
        "run_mode": board["mode"] if board else run.challenge_mode_display,
        "approved_history": run.submissions.filter(status=RunSubmission.Status.APPROVED)
            .values("pk", "generated_at", "current_kills").order_by("-generated_at", "-pk"),
        "approved_evidence_url": evidence_url,
        "approved_generated_at": submission.generated_at,
        "participant_profile_url": profile_url,
        "journey_items": (
            {"label": "Home", "url": reverse("registry:home")},
            {"label": "Racers"},
            {"label": run.participant.nickname, "url": profile_url},
            {"label": run.character_name or "Rat Race survivor", "url": ""},
        ),
    })
    if (
        request.META.get("HTTP_REFERER", "").split("?", 1)[0].split("#", 1)[0]
        == request.build_absolute_uri(reverse("registry:account"))
        and request.user.is_authenticated
        and request.user.pk == run.participant_id
    ):
        context["return_to_dashboard"] = True
    return render(request, "registry/public_run_detail.html", context)


@require_http_methods(["GET"])
def leaderboard(request):
    return page_detail(request, "leaderboard")


@require_http_methods(["GET"])
def mode_rankings(request, edition, mode):
    from copy import copy
    from .ranking_pages import RANKING_EDITIONS, RANKING_MODES

    variant = RANKING_MODES.get(edition, {}).get(mode)
    if variant is None:
        raise Http404
    mode_name, mode_key = variant
    sample = request.GET.get("preview")
    if not (
        getattr(settings, "STAGING_ENVIRONMENT", False)
        and request.user.is_active and request.user.is_superuser
        and sample in {"sample", "empty"}
    ):
        sample = None
    mode_record = get_object_or_404(ChallengeMode, key=mode_key) if mode_key else None
    sources = (
        ("current-leaderboard", "hall-of-fame") if edition == "rr2"
        else ("legacy-leaderboard", "legacy-hall-of-fame")
    )
    tabs = []
    for slug, label, tab_id in zip(sources, ("Leaderboard", "Hall of Fame"), ("leaderboard", "hall-of-fame")):
        page = get_object_or_404(managed_page_queryset(), slug=slug, is_published=True)
        if not page.is_visible_to(request.user):
            raise Http404
        block = next((
            block for section in page.sections.all() if section.is_visible
            for block in section.blocks.all()
            if block.block_type == PageBlock.BlockType.RANKING_TABLE and block.is_visible
            and (block.audience == PageBlock.Audience.EVERYONE or
                 block.audience == (PageBlock.Audience.SIGNED_IN if request.user.is_authenticated
                                    else PageBlock.Audience.VISITORS))
        ), None)
        if block is None:
            raise Http404
        block = copy(block)
        block.ranking_config = {**block.ranking_config, "show_heading": False}
        if mode_record:
            block.ranking_config.update(source="verified_runs", challenge_modes=[mode_record.pk])
        else:
            block.ranking_config.update(source=slug.replace("-", "_"))
        tabs.append({"page": page, "block": block, "label": label, "id": tab_id})
    return render(request, "registry/mode_rankings.html", {
        "edition_name": RANKING_EDITIONS[edition], "mode_name": mode_name,
        "heading": mode_name,
        "ranking_tabs": tabs, "sample": sample,
        "offshoot": edition == "rr2" and mode != "standard",
        "journey_items": (
            {"label": "Home", "url": reverse("registry:home")},
            {"label": RANKING_EDITIONS[edition]},
            {"label": mode_name},
        ),
    })


@require_http_methods(["GET", "POST"])
def mods_catalogue(request):
    form = ModReviewRequestForm(request.POST or None)
    open_submission_modal = request.method == "POST"
    response_status = 200
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"{reverse('registry:login')}?next={reverse('registry:mods')}")
        account_limited = exceeded("workshop-submit-account", str(request.user.pk), 5, 600)
        ip_limited = exceeded("workshop-submit-ip", request_ip(request), 20, 600)
        if account_limited or ip_limited:
            form.add_error(None, "Too many mod submissions. Please wait ten minutes before trying again.")
            response_status = 429
        elif form.is_valid():
            workshop_id = form.cleaned_data["workshop_id"]
            try:
                steam_item = fetch_project_zomboid_workshop_item(workshop_id)
                declared = steam_item.pop("mod_ids", [])
                declaration_error = steam_item.pop("declaration_error", "")
                if not declared:
                    raise SteamWorkshopError(declaration_error or "No Mod ID was found in the Steam description footer. Ask the uploader to add one.")
                selected = request.POST.getlist("mod_ids")
                if not selected and len(declared) == 1:
                    selected = declared
                if not selected:
                    raise SteamWorkshopError("Select at least one Mod ID to review.")
                if len(selected) > 50 or len(set(selected)) != len(selected) or any(
                    not MOD_ID_PATTERN.fullmatch(value) or value not in declared for value in selected
                ):
                    raise SteamWorkshopError("The selected Mod IDs no longer match Steam. Search for the item again and reselect its current IDs.")
                with transaction.atomic():
                    rows = WorkshopMod.objects.select_for_update().filter(workshop_id=workshop_id).order_by("pk")
                    existing = set(rows.values_list("mod_id", flat=True))
                    if existing.intersection(selected):
                        raise SteamWorkshopError("A selected Mod ID already has a review or ruling. Select only the remaining IDs.")
                    for mod_id in selected:
                        WorkshopMod.objects.create(
                            **steam_item,
                            mod_id=mod_id,
                            ruling=WorkshopMod.Ruling.PENDING,
                            submission_reason=form.cleaned_data["reason"],
                            submitted_by=request.user,
                            steam_checked_at=timezone.now(),
                        )
                    WorkshopMod.objects.filter(pk=rows.first().pk).update(declared_mod_ids=declared)
            except SteamWorkshopError as exc:
                form.add_error("workshop_id", str(exc))
            except IntegrityError:
                form.add_error("workshop_id", "A selected Mod ID already has a review or ruling. Search again to see the remaining IDs.")
            else:
                messages.success(request, "Mod submitted for team review.")
                return redirect("registry:mods")

    query = request.GET.get("q", "").strip()[:100]
    ruling = request.GET.get("ruling", "all")
    view_mode = request.GET.get("view", "cards")
    if view_mode not in {"cards", "list"}:
        view_mode = "cards"
    if ruling not in {"all", WorkshopMod.Ruling.ALLOWED, WorkshopMod.Ruling.DISALLOWED}:
        ruling = "all"
    public_mods = public_workshop_entries()
    required_mods = [mod for mod in public_mods if mod.ruling == WorkshopMod.Ruling.REQUIRED]
    recommended_mods = [mod for mod in public_mods if mod.is_recommended]
    categories = {}
    for mod in public_mods:
        for category in mod.steam_categories:
            categories.setdefault(category.casefold(), category)
    selected_categories = set(request.GET.getlist("category")) & categories.keys()
    query_id = re.fullmatch(r"https?://steamcommunity\.com/sharedfiles/filedetails/\?id=([0-9]{1,20})(?:&.*)?", query, re.I)
    search_query = query_id[1] if query_id else query.casefold()
    mods = [
        mod for mod in public_mods
        if mod.ruling != WorkshopMod.Ruling.REQUIRED and not mod.is_recommended
        and (ruling == "all" or mod.ruling == ruling)
        and (search_query in mod.title.casefold() or search_query in mod.workshop_id
             or any(search_query in mod_id.casefold() for mod_id in mod.displayed_mod_ids))
        and (not selected_categories or any(category.casefold() in selected_categories for category in mod.steam_categories))
    ]
    filters = QueryDict(mutable=True)
    filters.update({"q": query, "ruling": ruling, "view": view_mode})
    clear_categories_query = filters.urlencode()
    filters.setlist("category", sorted(selected_categories))
    filters["view"] = "cards"
    cards_query = filters.urlencode()
    filters["view"] = "list"
    return render(
        request,
        "registry/mods.html",
        {
            "required_mods": required_mods,
            "recommended_mods": recommended_mods,
            "mods": mods,
            "query": query,
            "selected_ruling": ruling,
            "view_mode": view_mode,
            "categories": sorted(categories.items(), key=lambda pair: pair[0]),
            "selected_categories": selected_categories,
            "clear_categories_query": clear_categories_query,
            "cards_query": cards_query,
            "list_query": filters.urlencode(),
            "submission_form": form,
            "open_submission_modal": open_submission_modal,
            "initial_mod_ids": [value for value in request.POST.getlist("mod_ids")[:50] if MOD_ID_PATTERN.fullmatch(value)],
        },
        status=response_status,
    )


@require_http_methods(["GET"])
def exploits_catalogue(request):
    page = get_object_or_404(
        managed_page_queryset(), slug="exploits", public_path="exploits", is_published=True,
    )
    if not page.is_visible_to(request.user):
        raise Http404
    prepare_managed_page(page)
    guidance_sections = [
        section for section in page.sections.all()
        if section.name == "Exploit rulings authority"
        and section.is_visible
        and section.section_type == PageSection.SectionType.CONTENT
        and any(section.render_columns)
    ]
    rulings = ExploitRuling.objects.filter(is_published=True).prefetch_related(
        "example_images__image"
    )
    return render(
        request,
        "registry/exploits.html",
        {"exploit_rulings": rulings, "guidance_sections": guidance_sections},
    )


@login_required
@never_cache
@require_http_methods(["GET"])
def workshop_mod_lookup(request):
    if exceeded(
        "workshop-search-ip",
        request_ip(request),
        30,
        60,
    ):
        return JsonResponse(
            {"error": "Too many Workshop searches. Please wait and try again."},
            status=429,
        )
    query = request.GET.get("q", "").strip()[:200]
    match = re.search(r"(?:[?&]id=)?([0-9]{6,20})(?:\D|$)", query)
    exact_id = match.group(1) if match and (query.isdigit() or "steamcommunity.com" in query) else ""
    try:
        items = (
            [fetch_project_zomboid_workshop_item(exact_id)]
            if exact_id
            else search_project_zomboid_workshop_items(query)
            if len(query) >= 3
            else []
        )
    except SteamWorkshopError as exc:
        return JsonResponse({"error": str(exc)}, status=503)

    existing = {}
    for mod in WorkshopMod.objects.filter(workshop_id__in=[item["workshop_id"] for item in items]).exclude(mod_id=""):
        existing.setdefault(mod.workshop_id, {})[mod.mod_id] = mod.get_ruling_display()
    results = []
    for item in items:
        results.append(
            {
                **item,
                "reviewed_ids": existing.get(item["workshop_id"], {}),
            }
        )
    return JsonResponse({"results": results})


@login_required
@require_http_methods(["GET"])
def account_dashboard_fragment(request):
    response = render(
        request,
        "registry/_account_dashboard_live.html",
        account_dashboard_context(request.user),
    )
    response["Cache-Control"] = "no-store"
    return response


@login_required
@require_http_methods(["GET", "POST"])
def submit_run(request):
    wants_json = request.method == "POST" and request.headers.get("Accept") == "application/json"
    connected_streaming_accounts = list(
        request.user.streaming_accounts.filter(
            status=StreamingAccount.Status.CONNECTED,
            provider__in=(
                StreamingAccount.Provider.TWITCH,
                StreamingAccount.Provider.YOUTUBE,
            ),
        ).order_by("provider")
    )
    primary = request.user.primary_streaming_account
    selected_provider = (
        primary.provider
        if primary in connected_streaming_accounts
        else connected_streaming_accounts[0].provider if connected_streaming_accounts else ""
    )
    form = RunSubmissionForm(
        request.POST or None,
        participant=request.user,
        selected_provider=selected_provider,
    )
    submission_videos = [
        item
        for item in form.media_by_id.values()
        if item.kind == StreamingMedia.Kind.VIDEO
    ]
    submission_clips = [
        item
        for item in form.media_by_id.values()
        if item.kind == StreamingMedia.Kind.CLIP
    ]
    selected_video_id = str(form["evidence_video"].value() or "")
    selected_clip_ids = {
        str(value) for value in (form["evidence_clips"].value() or [])
    }
    submission_blocked_message = ""
    submission_blocked_run = None
    if request.method == "POST" and form.is_valid():
        try:
            decoded = decode_run_export_cached(form.cleaned_data["run_export"])
        except InvalidRunExport as exc:
            form.add_error("run_export", str(exc))
        else:
            challenge_mode = resolve_challenge_mode(
                decoded.challenge_id, decoded.challenge_game_mode
            )
            existing = ChallengeRun.objects.filter(run_id=decoded.run_id).first()
            newest_submission = (
                existing.submissions.order_by("-event_sequence", "-generated_at").first()
                if existing
                else None
            )
            if existing and existing.participant_id != request.user.id:
                form.add_error(
                    "run_export",
                    "This run is already associated with another participant account.",
                )
            elif existing and existing.participant_deactivated_at:
                submission_blocked_message = (
                    "This run was deactivated and cannot receive further updates. "
                    "Start a new character to submit another run."
                )
                form.add_error(None, submission_blocked_message)
            elif RunSubmission.objects.filter(checksum=decoded.checksum).exists():
                form.add_error("run_export", "This exact export has already been submitted.")
            elif newest_submission and decoded.event_sequence < newest_submission.event_sequence:
                form.add_error(
                    "run_export",
                    "This export is older than the latest version already submitted for this run.",
                )
            elif (
                newest_submission
                and decoded.event_sequence == newest_submission.event_sequence
                and decoded.event_hash != newest_submission.event_hash
            ):
                form.add_error(
                    "run_export",
                    "This export conflicts with the existing ledger for this run.",
                )
            else:
                try:
                    with transaction.atomic():
                        Participant.objects.select_for_update().get(pk=request.user.pk)
                        locked_existing = (
                            ChallengeRun.objects.select_for_update()
                            .filter(run_id=decoded.run_id)
                            .first()
                        )
                        if locked_existing and locked_existing.participant_deactivated_at:
                            raise SubmissionBlocked(
                                "This run was deactivated and cannot receive further updates. "
                                "Start a new character to submit another run."
                            )
                        locked_newest = (
                            RunSubmission.objects.select_for_update()
                            .filter(run=locked_existing)
                            .order_by("-event_sequence", "-generated_at")
                            .first()
                            if locked_existing
                            else None
                        )
                        if (
                            locked_newest
                            and decoded.event_sequence < locked_newest.event_sequence
                        ):
                            raise SubmissionBlocked(
                                "This export is older than the latest version already submitted for this run."
                            )
                        if (
                            locked_newest
                            and decoded.event_sequence == locked_newest.event_sequence
                            and decoded.event_hash != locked_newest.event_hash
                        ):
                            raise SubmissionBlocked(
                                "This export conflicts with the existing ledger for this run."
                            )
                        reported_lifecycle = decoded.lifecycle
                        if challenge_mode:
                            active_limit, deceased_limit = effective_run_limits(
                                request.user, challenge_mode
                            )
                            active_runs = ChallengeRun.objects.select_for_update().filter(
                                participant=request.user,
                                challenge_mode=challenge_mode,
                                reported_lifecycle_status=ChallengeRun.Lifecycle.ACTIVE,
                            )
                            if locked_existing:
                                active_runs = active_runs.exclude(pk=locked_existing.pk)
                            active_count = active_runs.count()
                            if reported_lifecycle == ChallengeRun.Lifecycle.ACTIVE and active_count >= active_limit:
                                submission_blocked_run = (
                                    active_runs.select_related("challenge_mode")
                                    .prefetch_related("submissions__challenge_mode")
                                    .order_by("first_submitted_at", "pk")
                                    .first()
                                )
                                noun = "run" if active_limit == 1 else "runs"
                                raise SubmissionBlocked(
                                    f"You already have the maximum of {active_limit} active {noun} "
                                    f"for {challenge_mode.display_name}. Deactivate an existing "
                                    "run before submitting a new character."
                                )
                            adds_pending_deceased = (
                                reported_lifecycle == ChallengeRun.Lifecycle.DECEASED
                                and (not locked_existing or locked_existing.reported_lifecycle_status != ChallengeRun.Lifecycle.DECEASED)
                            )
                            if adds_pending_deceased and deceased_limit is not None:
                                pending_deceased = ChallengeRun.objects.filter(
                                    participant=request.user,
                                    challenge_mode=challenge_mode,
                                    reported_lifecycle_status=ChallengeRun.Lifecycle.DECEASED,
                                    submissions__status__in=RunSubmission.moderation_queue_statuses(),
                                ).distinct().count()
                                if pending_deceased >= deceased_limit:
                                    raise SubmissionBlocked(
                                        f"You already have the maximum of {deceased_limit} pending deceased runs for {challenge_mode.display_name}."
                                    )
                        run, _ = ChallengeRun.objects.get_or_create(
                            run_id=decoded.run_id,
                            defaults={
                                "participant": request.user,
                                "export_format": decoded.format,
                                "generated_at": decoded.generated_at,
                                "current_kills": decoded.current_kills,
                                "event_sequence": decoded.event_sequence,
                                "event_hash": decoded.event_hash,
                                "challenge_mode": challenge_mode,
                                "challenge_id": decoded.challenge_id,
                                "challenge_game_mode": decoded.challenge_game_mode,
                                "starting_challenge_mode": challenge_mode,
                                "starting_challenge_id": decoded.challenge_id,
                                "starting_challenge_game_mode": decoded.challenge_game_mode,
                                "reported_lifecycle_status": reported_lifecycle,
                            },
                        )
                        run.participant = request.user
                        if not run.approved_submission_id:
                            run.export_format = decoded.format
                            run.generated_at = decoded.generated_at
                            run.current_kills = decoded.current_kills
                            run.event_sequence = decoded.event_sequence
                            run.event_hash = decoded.event_hash
                            run.character_name = decoded.character_name
                            run.bootstrapped = decoded.bootstrapped
                            run.latest_projection = decoded.projection
                            run.latest_events = decoded.events
                            run.challenge_mode = challenge_mode
                            run.challenge_id = decoded.challenge_id
                            run.challenge_game_mode = decoded.challenge_game_mode
                            run.reported_lifecycle_status = reported_lifecycle
                            run.save()
                        elif run.reported_lifecycle_status != reported_lifecycle:
                            run.reported_lifecycle_status = reported_lifecycle
                            run.save(update_fields=("reported_lifecycle_status", "updated_at"))
                        selected_media = form.media_by_id.get(
                            form.cleaned_data.get("evidence_video")
                        )
                        selected_clips = [
                            form.media_by_id[value]
                            for value in form.cleaned_data.get("evidence_clips", [])
                        ]
                        submission = RunSubmission.objects.create(
                            run=run,
                            baseline_submission=run.approved_submission,
                            submitter=request.user,
                            checksum=decoded.checksum,
                            raw_export="".join(form.cleaned_data["run_export"].split()),
                            export_format=decoded.format,
                            generated_at=decoded.generated_at,
                            current_kills=decoded.current_kills,
                            event_sequence=decoded.event_sequence,
                            event_hash=decoded.event_hash,
                            projection=decoded.projection,
                            reported_lifecycle_status=reported_lifecycle,
                            challenge_mode=challenge_mode,
                            challenge_id=decoded.challenge_id,
                            challenge_game_mode=decoded.challenge_game_mode,
                            evidence_provider=(
                                selected_media.account.provider if selected_media else ""
                            ),
                            evidence_media_type=(
                                selected_media.kind if selected_media else ""
                            ),
                            evidence_media_id=(
                                selected_media.provider_media_id if selected_media else ""
                            ),
                            evidence_url=(
                                selected_media.canonical_url
                                if selected_media
                                else form.cleaned_data.get("manual_evidence_url", "")
                            ),
                            evidence_title=selected_media.title if selected_media else "",
                            evidence_start_seconds=form.cleaned_data.get(
                                "evidence_start_seconds"
                            ),
                            evidence_end_seconds=form.cleaned_data.get(
                                "evidence_end_seconds"
                            ),
                            evidence_clips=[
                                {
                                    "provider": clip.account.provider,
                                    "media_id": clip.provider_media_id,
                                    "url": clip.canonical_url,
                                    "title": clip.title,
                                    "parent_media_id": clip.parent_media_id,
                                    "vod_offset_seconds": clip.vod_offset_seconds,
                                }
                                for clip in selected_clips
                            ] + form.cleaned_data.get("additional_vod_urls", []),
                        )
                        capture_preapproval_assessment(submission)
                        attach_verified_blocks(submission, decoded)
                        record_evidence_revision(
                            submission, RunSubmissionEvidenceRevision.Source.INITIAL
                        )
                        transaction.on_commit(lambda run_id=run.pk: route_run(run_id))
                except SubmissionBlocked as exc:
                    submission_blocked_message = str(exc)
                    form.add_error(None, submission_blocked_message)
                else:
                    notify(
                        request.user,
                        category=Notification.Category.SUBMISSION,
                        title="Submission received",
                        message="Your Rat Race export was received. Check your submission status for approval or evidence requests.",
                        destination=reverse("registry:account"),
                    )
                    if wants_json:
                        return JsonResponse({"ok": True, "redirect": reverse("registry:account")})
                    return redirect("registry:account")
    if wants_json:
        payload = {"ok": False, "errors": form.errors.get_json_data()}
        if submission_blocked_message:
            payload["blocked_html"] = render_to_string(
                "registry/includes/submission_blocked.html",
                {
                    "submission_blocked_message": submission_blocked_message,
                    "submission_blocked_run": submission_blocked_run,
                },
                request=request,
            )
        return JsonResponse(payload, status=400)
    return render(
        request,
        "registry/submit_run.html",
        {
            "form": form,
            "streaming_accounts": connected_streaming_accounts,
            "selected_provider": form.selected_provider,
            "cached_media_count": (
                sum(
                    account.media.filter(kind=StreamingMedia.Kind.VIDEO).count()
                    for account in connected_streaming_accounts
                    if account.provider == form.selected_provider
                )
            ),
            "submission_blocked_message": submission_blocked_message,
            "submission_blocked_run": submission_blocked_run,
            "submission_videos": submission_videos,
            "submission_clips": submission_clips,
            "selected_video_id": selected_video_id,
            "selected_clip_ids": selected_clip_ids,
            "all_modes_require_evidence": not ChallengeMode.objects.filter(evidence_required=False).exists(),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def submit_legacy_run(request):
    legacy_run = request.user.claimed_legacy_runs.select_related(
        "current_submission", "best_submission"
    ).first()
    if legacy_run is None:
        messages.error(request, "An approved Rat Race 1.0 run claim is required before submitting an update.")
        return redirect("registry:account")
    if legacy_run.lifecycle != LegacyRun.Lifecycle.ACTIVE:
        messages.error(request, "Only an Active Rat Race 1.0 run can receive participant updates.")
        return redirect("registry:account")
    if LegacyRunSubmission.objects.filter(
        run=legacy_run,
        source=LegacyRunSubmission.Source.PARTICIPANT,
        status=LegacyRunSubmission.Status.RECEIVED,
    ).exists():
        messages.info(request, "Your Rat Race 1.0 run already has an update awaiting review.")
        return redirect("registry:account")

    connected_streaming_accounts = list(
        request.user.streaming_accounts.filter(
            status=StreamingAccount.Status.CONNECTED,
            provider__in=(StreamingAccount.Provider.TWITCH, StreamingAccount.Provider.YOUTUBE),
        ).order_by("provider")
    )
    primary = request.user.primary_streaming_account
    selected_provider = (
        primary.provider
        if primary in connected_streaming_accounts
        else connected_streaming_accounts[0].provider if connected_streaming_accounts else ""
    )
    form = LegacyRunSubmissionForm(
        request.POST or None,
        participant=request.user,
        selected_provider=selected_provider,
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            get_object_or_404(Participant.objects.select_for_update(), pk=request.user.pk)
            locked_run = LegacyRun.objects.select_for_update().get(pk=legacy_run.pk)
            if locked_run.claimed_participant_id != request.user.pk:
                raise Http404
            if locked_run.lifecycle != LegacyRun.Lifecycle.ACTIVE:
                form.add_error(None, "This Rat Race 1.0 run is no longer Active.")
            elif LegacyRunSubmission.objects.filter(
                run=locked_run,
                source=LegacyRunSubmission.Source.PARTICIPANT,
                status=LegacyRunSubmission.Status.RECEIVED,
            ).exists():
                form.add_error(None, "An update for this Rat Race 1.0 run is already awaiting review.")
            else:
                selected_media = form.media_by_id.get(form.cleaned_data.get("evidence_video"))
                LegacyRunSubmission.objects.create(
                    run=locked_run,
                    status=LegacyRunSubmission.Status.RECEIVED,
                    source=LegacyRunSubmission.Source.PARTICIPANT,
                    character_name=form.cleaned_data["character_name"],
                    zombie_kills=form.cleaned_data["zombie_kills"],
                    survival_time_input=form.cleaned_data["survival_time"],
                    survival_time_full=form.normalized_survival_time,
                    survival_days=form.survival_days,
                    outposts_cleared=form.cleaned_data["outposts_cleared"],
                    maxed_skills=form.cleaned_data["maxed_skills"],
                    challenge_progress=calculate_legacy_progress(
                        form.cleaned_data["zombie_kills"],
                        form.cleaned_data["outposts_cleared"],
                        form.cleaned_data["maxed_skills"],
                    ),
                    reports_death=form.cleaned_data["run_state"] == "dead",
                    submitted_by=request.user,
                    evidence_provider=selected_media.account.provider if selected_media else "",
                    evidence_media_type=selected_media.kind if selected_media else "",
                    evidence_media_id=selected_media.provider_media_id if selected_media else "",
                    evidence_url=(selected_media.canonical_url if selected_media else form.cleaned_data.get("manual_evidence_url", "")),
                    evidence_title=selected_media.title if selected_media else "",
                    evidence_start_seconds=form.cleaned_data.get("evidence_start_seconds"),
                    evidence_end_seconds=form.cleaned_data.get("evidence_end_seconds"),
                )
                notify(
                    request.user,
                    category=Notification.Category.SUBMISSION,
                    title="Rat Race 1.0 update received",
                    message="Your Rat Race 1.0 update is awaiting moderator review.",
                    destination=reverse("registry:account"),
                )
                messages.success(request, "Your Rat Race 1.0 run update has been submitted for review.")
                return redirect("registry:account")

    return render(request, "registry/submit_legacy_run.html", {
        "form": form,
        "legacy_run": legacy_run,
        "streaming_accounts": connected_streaming_accounts,
        "selected_provider": form.selected_provider,
        "cached_media_count": sum(
            account.media.filter(kind=StreamingMedia.Kind.VIDEO).count()
            for account in connected_streaming_accounts
            if account.provider == form.selected_provider
        ),
    })


@login_required
@require_http_methods(["GET", "POST"])
def update_run_submission_evidence(request, submission_id):
    submission = get_object_or_404(
        RunSubmission.objects.select_related("run", "challenge_mode"),
        pk=submission_id,
        submitter=request.user,
        status__in=RunSubmission.moderation_queue_statuses(),
    )
    connected_streaming_accounts = list(
        request.user.streaming_accounts.filter(
            status=StreamingAccount.Status.CONNECTED,
            provider__in=(
                StreamingAccount.Provider.TWITCH,
                StreamingAccount.Provider.YOUTUBE,
            ),
        ).order_by("provider")
    )
    selected_provider = submission.evidence_provider
    if not selected_provider:
        primary = request.user.primary_streaming_account
        selected_provider = (
            primary.provider
            if primary in connected_streaming_accounts
            else connected_streaming_accounts[0].provider
            if connected_streaming_accounts
            else ""
        )
    initial = {
        "evidence_provider": selected_provider,
        "manual_evidence_url": (
            submission.resolved_evidence_url
        ),
        "additional_vod_urls": "\n".join(item["url"] for item in submission.resolved_evidence_clips if item.get("kind") == "video"),
        "evidence_start_seconds": submission.evidence_start_seconds,
        "evidence_end_seconds": submission.evidence_end_seconds,
    }
    form = RunEvidenceUpdateForm(
        request.POST or None,
        participant=request.user,
        selected_provider=selected_provider,
        initial=initial,
    )
    if request.method == "GET":
        selected_media = next(
            (
                item
                for item in form.media_by_id.values()
                if item.provider_media_id == submission.evidence_media_id
            ),
            None,
        )
        if selected_media:
            form.initial["evidence_video"] = str(selected_media.pk)
            form.initial["manual_evidence_url"] = ""
        clip_media_ids = {
            clip.get("media_id")
            for clip in submission.resolved_evidence_clips
            if isinstance(clip, dict)
        }
        form.initial["evidence_clips"] = [
            str(item.pk)
            for item in form.media_by_id.values()
            if item.provider_media_id in clip_media_ids
        ]
    if request.method == "POST" and form.is_valid():
        selected_media = form.media_by_id.get(form.cleaned_data.get("evidence_video"))
        selected_clips = [
            form.media_by_id[value]
            for value in form.cleaned_data.get("evidence_clips", [])
        ]
        with transaction.atomic():
            locked = get_object_or_404(
                RunSubmission.objects.select_for_update(),
                pk=submission.pk,
                submitter=request.user,
                status__in=RunSubmission.moderation_queue_statuses(),
            )
            locked.evidence_provider = (
                selected_media.account.provider if selected_media else ""
            )
            locked.evidence_media_type = selected_media.kind if selected_media else ""
            locked.evidence_media_id = (
                selected_media.provider_media_id if selected_media else ""
            )
            locked.evidence_url = (
                selected_media.canonical_url
                if selected_media
                else form.cleaned_data["manual_evidence_url"]
            )
            locked.evidence_title = selected_media.title if selected_media else ""
            locked.evidence_start_seconds = form.cleaned_data.get(
                "evidence_start_seconds"
            )
            locked.evidence_end_seconds = form.cleaned_data.get("evidence_end_seconds")
            locked.evidence_clips = [
                {
                    "provider": clip.account.provider,
                    "media_id": clip.provider_media_id,
                    "url": clip.canonical_url,
                    "title": clip.title,
                    "parent_media_id": clip.parent_media_id,
                    "vod_offset_seconds": clip.vod_offset_seconds,
                }
                for clip in selected_clips
            ] + form.cleaned_data.get("additional_vod_urls", [])
            locked.status = RunSubmission.Status.RECEIVED
            locked.preapproval_assessed_at = None
            locked.save(
                update_fields=(
                    "evidence_provider",
                    "evidence_media_type",
                    "evidence_media_id",
                    "evidence_url",
                    "evidence_title",
                    "evidence_start_seconds",
                    "evidence_end_seconds",
                    "evidence_clips",
                    "status",
                    "preapproval_assessed_at",
                )
            )
            record_evidence_revision(
                locked, RunSubmissionEvidenceRevision.Source.PARTICIPANT
            )
            capture_preapproval_assessment(locked)
            transaction.on_commit(lambda run_id=locked.run_id: route_run(run_id))
        messages.success(request, "Your stream evidence has been updated.")
        return redirect("registry:account")

    submission_videos = [
        item for item in form.media_by_id.values() if item.kind == StreamingMedia.Kind.VIDEO
    ]
    submission_clips = [
        item for item in form.media_by_id.values() if item.kind == StreamingMedia.Kind.CLIP
    ]
    return render(
        request,
        "registry/update_run_submission_evidence.html",
        {
            "form": form,
            "submission": submission,
            "streaming_accounts": connected_streaming_accounts,
            "selected_provider": form.selected_provider,
            "submission_videos": submission_videos,
            "submission_clips": submission_clips,
            "selected_video_id": str(form["evidence_video"].value() or ""),
            "selected_clip_ids": {
                str(value) for value in (form["evidence_clips"].value() or [])
            },
            "cached_media_count": len(submission_videos),
        },
    )


@login_required
@require_http_methods(["POST"])
def deactivate_run(request, run_id):
    return_to_submission = request.POST.get("return_to_submission") == "1"
    wants_json = "application/json" in request.headers.get("Accept", "")
    if request.POST.get("confirm_deactivation") != "deactivate":
        if wants_json:
            return JsonResponse(
                {"ok": False, "message": "Run deactivation was not confirmed."},
                status=400,
            )
        messages.error(request, "Run deactivation was not confirmed.")
        return redirect("registry:account")

    with transaction.atomic():
        run = get_object_or_404(
            ChallengeRun.objects.select_for_update(),
            pk=run_id,
            participant=request.user,
        )
        if run.participant_deactivated_at:
            if wants_json:
                return JsonResponse(
                    {"ok": False, "message": "This run has already been deactivated."},
                    status=409,
                )
            messages.info(request, "This run has already been deactivated.")
            return redirect("registry:account")
        if run.lifecycle_status != ChallengeRun.Lifecycle.ACTIVE:
            if wants_json:
                return JsonResponse(
                    {"ok": False, "message": "Only an active run can be deactivated."},
                    status=409,
                )
            messages.error(request, "Only an active run can be deactivated.")
            return redirect("registry:account")

        deactivated_at = timezone.now()
        run.lifecycle_status = ChallengeRun.Lifecycle.ABANDONED
        run.reported_lifecycle_status = ChallengeRun.Lifecycle.ABANDONED
        run.participant_deactivated_at = deactivated_at
        run.save(update_fields=(
            "lifecycle_status", "reported_lifecycle_status",
            "participant_deactivated_at", "updated_at"
        ))
        run.submissions.filter(
            status__in=RunSubmission.moderation_queue_statuses()
        ).update(
            status=RunSubmission.Status.DECLINED,
            reviewed_at=deactivated_at,
            review_note="Run deactivated by participant.",
        )

    if wants_json:
        return JsonResponse(
            {
                "ok": True,
                "message": "The active run was deactivated. You can now submit this character.",
            }
        )
    messages.success(request, "The run has been permanently deactivated.")
    if return_to_submission:
        return redirect("registry:submit_run")
    return redirect("registry:account")


@login_required
@require_http_methods(["GET", "POST"])
@never_cache
def account_settings(request):
    country_form = CountrySettingsForm(
        request.POST if request.method == "POST" else None, instance=request.user
    )
    if request.method == "POST" and country_form.is_valid():
        country_form.save()
        messages.success(request, "Your country / territory has been updated.")
        return redirect("registry:account_settings")
    accounts = {
        account.provider: account
        for account in request.user.streaming_accounts.all()
    }
    streaming_accounts = [
        {
            "provider": provider,
            "label": label,
            "account": accounts.get(provider),
            "connection_available": provider != StreamingAccount.Provider.YOUTUBE or enabled("youtube_connect", request.user),
            "configured": (
                provider == StreamingAccount.Provider.TWITCH
                and twitch_is_configured()
            )
            or (
                provider == StreamingAccount.Provider.DISCORD
                and discord_is_configured()
            )
            or (
                provider == StreamingAccount.Provider.YOUTUBE
                and youtube_is_configured()
            ),
            "connect_url": reverse(
                "registry:connect_discord"
                if provider == StreamingAccount.Provider.DISCORD
                else "registry:connect_twitch"
                if provider == StreamingAccount.Provider.TWITCH
                else "registry:connect_youtube"
            ),
            "disconnect_url": reverse(
                "registry:disconnect_discord"
                if provider == StreamingAccount.Provider.DISCORD
                else "registry:disconnect_twitch"
                if provider == StreamingAccount.Provider.TWITCH
                else "registry:disconnect_youtube"
            ),
            "can_be_primary": provider in STREAMING_PROVIDERS,
            "is_primary": bool(
                accounts.get(provider)
                and request.user.primary_streaming_account_id
                == accounts[provider].id
            ),
        }
        for provider, label in StreamingAccount.Provider.choices
    ]
    return render(
        request,
        "registry/account_settings.html",
        {
            "streaming_accounts": streaming_accounts,
            "country_form": country_form,
            "journey_items": (
                {"label": "Dashboard", "url": reverse("registry:account")},
                {"label": "Settings", "url": ""},
            ),
        },
    )


@login_required
def connect_twitch(request):
    try:
        return redirect(begin_twitch_authorization(request))
    except TwitchIntegrationError as exc:
        return _connection_error(request, "Twitch connection unavailable", str(exc))


def _connection_error(request, title, message):
    messages.error(request, message)
    destination = reverse("registry:account_settings")
    notify(request.user, title=title, message=message, destination=destination)
    return redirect(destination)


@login_required
def twitch_callback(request):
    try:
        consume_twitch_state(request, request.GET.get("state"))
        if request.GET.get("error"):
            raise TwitchIntegrationError("Twitch access was not granted.")
        code = request.GET.get("code")
        if not code:
            raise TwitchIntegrationError("Twitch did not return an authorization code.")
        token_data = exchange_twitch_code(code)
        identity = validate_twitch_token(token_data["access_token"])
        owner = StreamingAccount.objects.filter(
            provider=StreamingAccount.Provider.TWITCH,
            provider_identity=identity["user_id"],
        ).exclude(participant=request.user).first()
        if owner:
            raise TwitchIntegrationError(
                "That Twitch channel is already connected to another Rat Race account."
            )
        account = StreamingAccount.objects.filter(
            participant=request.user,
            provider=StreamingAccount.Provider.TWITCH,
        ).first()
        if account is None:
            account = StreamingAccount(
                participant=request.user,
                provider=StreamingAccount.Provider.TWITCH,
                provider_identity=identity["user_id"],
                channel_identity=identity["user_id"],
                display_name=identity["login"],
                channel_url=f"https://www.twitch.tv/{identity['login']}",
            )
        with transaction.atomic():
            apply_twitch_credentials(account, token_data, identity)
    except (IntegrityError, KeyError, TwitchIntegrationError) as exc:
        if not isinstance(exc, TwitchIntegrationError):
            logger.warning("Twitch callback returned incomplete or conflicting data (%s).", type(exc).__name__)
        message = (
            str(exc)
            if isinstance(exc, TwitchIntegrationError)
            else "Twitch returned an incomplete or conflicting account response."
        )
        return _connection_error(request, "Twitch was not connected", message)
    else:
        notify(
            request.user,
            title="Twitch connected",
            message=f"Your Twitch channel, {account.display_name}, is now linked.",
            destination=reverse("registry:account_settings"),
        )
    return redirect("registry:account_settings")


@login_required
def connect_youtube(request):
    try:
        return redirect(begin_youtube_authorization(request))
    except YouTubeIntegrationError as exc:
        notify(
            request.user,
            title="YouTube connection unavailable",
            message=str(exc),
            destination=reverse("registry:account_settings"),
        )
        return redirect("registry:account_settings")


@login_required
@transaction.atomic
def youtube_callback(request):
    try:
        consume_youtube_state(request, request.GET.get("state"))
        # Serialize the complete exchange with closure and disconnect requests.
        from .models import YouTubeRevocation
        owner = Participant.objects.select_for_update().get(pk=request.user.pk)
        if owner.deletion_requested_at or YouTubeRevocation.objects.filter(participant=owner).exists():
            raise YouTubeIntegrationError("YouTube cannot be connected while account closure or disconnection is pending.")
        if request.GET.get("error"):
            raise YouTubeIntegrationError("YouTube access was not granted.")
        code = request.GET.get("code")
        if not code:
            raise YouTubeIntegrationError(
                "YouTube did not return an authorization code."
            )
        token_data = exchange_youtube_code(code)
        identity = fetch_google_identity(token_data["access_token"])
        channel = fetch_youtube_channel(token_data["access_token"])
        owner = StreamingAccount.objects.filter(
            Q(provider_identity=identity["sub"])
            | Q(channel_identity=channel["id"]),
            provider=StreamingAccount.Provider.YOUTUBE,
        ).exclude(participant=request.user).first()
        if owner:
            raise YouTubeIntegrationError(
                "That YouTube channel is already connected to another Rat Race account."
            )
        account = StreamingAccount.objects.filter(
            participant=request.user,
            provider=StreamingAccount.Provider.YOUTUBE,
        ).first()
        if account is None:
            account = StreamingAccount(
                participant=request.user,
                provider=StreamingAccount.Provider.YOUTUBE,
                provider_identity=identity["sub"],
                channel_identity=channel["id"],
                display_name=channel["snippet"]["title"],
                channel_url=f"https://www.youtube.com/channel/{channel['id']}",
            )
        with transaction.atomic():
            apply_youtube_credentials(account, token_data, identity, channel)
    except (IntegrityError, KeyError, YouTubeIntegrationError) as exc:
        if not isinstance(exc, YouTubeIntegrationError):
            logger.exception("YouTube callback returned incomplete or conflicting data.")
        message = (
            str(exc)
            if isinstance(exc, YouTubeIntegrationError)
            else "YouTube returned an incomplete or conflicting account response."
        )
        notify(
            request.user,
            title="YouTube was not connected",
            message=message,
            destination=reverse("registry:account_settings"),
        )
    else:
        notify(
            request.user,
            title="YouTube connected",
            message=f"Your YouTube channel, {account.display_name}, is now linked.",
            destination=reverse("registry:account_settings"),
        )
    return redirect("registry:account_settings")


@login_required
def connect_discord(request):
    try:
        return redirect(begin_discord_authorization(request))
    except DiscordIntegrationError as exc:
        return _connection_error(request, "Discord connection unavailable", str(exc))


@login_required
def discord_callback(request):
    try:
        consume_discord_state(request, request.GET.get("state"))
        if request.GET.get("error"):
            raise DiscordIntegrationError("Discord access was not granted.")
        code = request.GET.get("code")
        if not code:
            raise DiscordIntegrationError(
                "Discord did not return an authorization code."
            )
        token_data = exchange_discord_code(code)
        identity = fetch_discord_identity(token_data["access_token"])
        owner = StreamingAccount.objects.filter(
            provider=StreamingAccount.Provider.DISCORD,
            provider_identity=identity["id"],
        ).exclude(participant=request.user).first()
        if owner:
            raise DiscordIntegrationError(
                "That Discord account is already connected to another Rat Race account."
            )
        account = StreamingAccount.objects.filter(
            participant=request.user,
            provider=StreamingAccount.Provider.DISCORD,
        ).first()
        if account is None:
            account = StreamingAccount(
                participant=request.user,
                provider=StreamingAccount.Provider.DISCORD,
                provider_identity=identity["id"],
                channel_identity=identity["id"],
                display_name=identity.get("global_name") or identity["username"],
                channel_url=f"https://discord.com/users/{identity['id']}",
            )
        with transaction.atomic():
            apply_discord_credentials(account, token_data, identity)
    except (IntegrityError, KeyError, DiscordIntegrationError) as exc:
        if not isinstance(exc, DiscordIntegrationError):
            logger.warning("Discord callback returned incomplete or conflicting data (%s).", type(exc).__name__)
        message = (
            str(exc)
            if isinstance(exc, DiscordIntegrationError)
            else "Discord returned an incomplete or conflicting account response."
        )
        return _connection_error(request, "Discord was not connected", message)
    else:
        notify(
            request.user,
            title="Discord connected",
            message=f"Your Discord account, {account.display_name}, is now linked.",
            destination=reverse("registry:account_settings"),
        )
    return redirect("registry:account_settings")


@login_required
@require_http_methods(["POST"])
def disconnect_discord(request):
    account = get_object_or_404(
        StreamingAccount,
        participant=request.user,
        provider=StreamingAccount.Provider.DISCORD,
    )
    try:
        revoke_discord_account(account)
    except DiscordIntegrationError:
        return _connection_error(request, "Discord was not disconnected",
                                 "Discord connection configuration is unavailable. Please try again later.")
    account.delete()
    notify(
        request.user,
        title="Discord disconnected",
        message="Your Discord identity is no longer linked to your Rat Race account.",
        destination=reverse("registry:account_settings"),
    )
    return redirect("registry:account_settings")


@login_required
@require_http_methods(["POST"])
def disconnect_twitch(request):
    with transaction.atomic():
        participant = Participant.objects.select_for_update().get(pk=request.user.pk)
        account = get_object_or_404(participant.streaming_accounts, provider=StreamingAccount.Provider.TWITCH)
        try:
            revoke_twitch_account(account)
        except TwitchIntegrationError:
            return _connection_error(request, "Twitch was not disconnected",
                                     "Twitch connection configuration is unavailable. Please try again later.")
        account.delete()
        reconcile_primary_channel(participant)
    notify(
        request.user,
        title="Twitch disconnected",
        message="Your Twitch channel is no longer linked to your Rat Race account.",
        destination=reverse("registry:account_settings"),
    )
    return redirect("registry:account_settings")


@login_required
@require_http_methods(["POST"])
def disconnect_youtube(request):
    with transaction.atomic():
        participant = Participant.objects.select_for_update().get(pk=request.user.pk)
        account = get_object_or_404(
            StreamingAccount.objects.select_for_update(),
            participant=request.user,
            provider=StreamingAccount.Provider.YOUTUBE,
        )
        revoke_youtube_account(account)
        account.delete()
        reconcile_primary_channel(participant)
    notify(
        request.user,
        title="YouTube disconnected",
        message="Your YouTube channel is no longer linked to your Rat Race account.",
        destination=reverse("registry:account_settings"),
    )
    return redirect("registry:account_settings")


@login_required
@require_http_methods(["POST"])
def set_primary_streaming_channel(request):
    account_id = request.POST.get("account_id", "").strip()
    with transaction.atomic():
        participant = Participant.objects.select_for_update().get(pk=request.user.pk)
        if not account_id:
            reconcile_primary_channel(participant)
            return redirect("registry:account_settings")
        try:
            account_id = uuid.UUID(account_id)
        except ValueError as exc:
            raise Http404 from exc
        account = get_object_or_404(eligible_channels(participant), pk=account_id)
        if participant.primary_streaming_account_id == account.pk:
            return redirect("registry:account_settings")
        participant.primary_streaming_account = account
        participant.save(update_fields=("primary_streaming_account",))
    notify(
        request.user,
        title="Primary channel updated",
        message=f"{account.display_name} will be shown on public rankings.",
        destination=reverse("registry:account_settings"),
    )
    return redirect("registry:account_settings")


@login_required
@require_http_methods(["POST"])
def refresh_twitch_media_view(request):
    asynchronous = request.headers.get("x-requested-with") == "XMLHttpRequest"
    account = get_object_or_404(
        StreamingAccount,
        participant=request.user,
        provider=StreamingAccount.Provider.TWITCH,
        status=StreamingAccount.Status.CONNECTED,
    )
    try:
        videos, clips = refresh_twitch_media(account)
    except ImproperlyConfigured:
        message = "The Twitch connection is temporarily unavailable."
        if asynchronous:
            return JsonResponse({"ok": False, "message": message}, status=503)
        notify(
            request.user,
            title="Twitch media could not be refreshed",
            message=message,
            destination=reverse("registry:submit_run"),
        )
    except TwitchIntegrationError as exc:
        if exc.status == 401:
            mark_twitch_reconnect_required(account)
        if asynchronous:
            return JsonResponse({"ok": False, "message": str(exc)}, status=502)
        notify(
            request.user,
            title="Twitch media could not be refreshed",
            message=str(exc),
            destination=reverse("registry:submit_run"),
        )
    else:
        message = f"Found {videos} recent broadcasts and {clips} clips."
        if asynchronous:
            form = RunSubmissionForm(participant=request.user)
            return JsonResponse(
                {
                    "ok": True,
                    "message": message,
                    "videos": [
                        {"value": value, "label": label}
                        for value, label in form.fields["evidence_video"].choices
                    ],
                    "clips": [
                        {"value": value, "label": label}
                        for value, label in form.fields["evidence_clips"].choices
                    ],
                }
            )
        notify(
            request.user,
            title="Twitch media refreshed",
            message=message,
            destination=reverse("registry:submit_run"),
        )
    return redirect("registry:submit_run")


@login_required
@require_http_methods(["POST"])
def refresh_streaming_media_view(request):
    provider = request.POST.get("provider", "")
    if provider not in {
        StreamingAccount.Provider.TWITCH,
        StreamingAccount.Provider.YOUTUBE,
    }:
        return JsonResponse({"ok": False, "message": "Choose a connected streaming channel."}, status=400)
    account = get_object_or_404(
        StreamingAccount,
        participant=request.user,
        provider=provider,
        status=StreamingAccount.Status.CONNECTED,
    )
    try:
        if provider == StreamingAccount.Provider.TWITCH:
            video_count, clip_count = refresh_twitch_media(account)
            label = "Twitch"
        else:
            video_count, clip_count = refresh_youtube_media(account)
            label = "YouTube"
    except (ImproperlyConfigured, TwitchIntegrationError, YouTubeIntegrationError) as exc:
        if provider == StreamingAccount.Provider.TWITCH and getattr(exc, "status", None) == 401:
            mark_twitch_reconnect_required(account)
        message = str(exc) if not isinstance(exc, ImproperlyConfigured) else f"{account.get_provider_display()} is temporarily unavailable."
        return JsonResponse({"ok": False, "message": message}, status=502)

    form = RunSubmissionForm(
        participant=request.user,
        selected_provider=provider,
    )
    clip_suffix = f" and {clip_count} clips" if provider == StreamingAccount.Provider.TWITCH else ""
    return JsonResponse(
        {
            "ok": True,
            "provider": provider,
            "message": f"Found {video_count} recent {label} videos{clip_suffix}.",
            "videos": [
                {"value": "", "title": "Choose a broadcast or video"},
                *submission_media_payload(form, StreamingMedia.Kind.VIDEO),
            ],
            "clips": submission_media_payload(form, StreamingMedia.Kind.CLIP),
        }
    )


def avatar_return_url(request):
    candidate = request.META.get("HTTP_REFERER", "")
    if candidate and url_has_allowed_host_and_scheme(candidate, {request.get_host()}, request.is_secure()):
        return candidate
    return reverse("registry:account")


@login_required
@require_http_methods(["POST"])
def upload_avatar(request):
    form = AvatarUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        notify(request.user, title="Avatar not accepted", message=" ".join(form.errors.get("avatar", ["Choose a valid image."])))
        return redirect(avatar_return_url(request))
    try:
        outcome = submit_avatar(request.user, form.cleaned_data["avatar"])
    except InvalidAvatar as exc:
        form.add_error("avatar", str(exc))
        notify(request.user, title="Avatar not accepted", message=str(exc))
        return redirect(avatar_return_url(request))
    if outcome == "approved":
        notify(request.user, title="Avatar updated", message="Your new avatar has been approved and published.")
    elif outcome == "pending":
        notify(request.user, title="Avatar awaiting review", message="Your avatar is private while it waits for moderation review.")
    else:
        notify(request.user, title="Avatar not accepted", message="Your current avatar has not changed. Please choose another image.")
    return redirect(avatar_return_url(request))


@login_required
@require_http_methods(["POST"])
def delete_avatar(request):
    remove_avatar(request.user)
    return redirect(avatar_return_url(request))


@login_required
def notifications(request):
    notification_filter = request.GET.get("filter", "all")
    if notification_filter not in {"all", "unread"}:
        notification_filter = "all"
    notification_queryset = request.user.notifications.all()
    if notification_filter == "unread":
        notification_queryset = notification_queryset.filter(read_at__isnull=True)
    page = Paginator(notification_queryset, 25).get_page(request.GET.get("page"))
    today = timezone.localdate()
    grouped_notifications = []
    group_lookup = {}
    for notification in page.object_list:
        if notification_filter == "unread":
            group_name = "Unread"
        elif not notification.is_read:
            group_name = "New"
        elif timezone.localdate(notification.created_at) == today:
            group_name = "Today"
        else:
            group_name = "Earlier"
        if group_name not in group_lookup:
            group_lookup[group_name] = {"label": group_name, "notifications": []}
            grouped_notifications.append(group_lookup[group_name])
        group_lookup[group_name]["notifications"].append(notification)
    return render(
        request,
        "registry/notifications.html",
        {
            "notifications": page,
            "notification_page": page,
            "notification_filter": notification_filter,
            "grouped_notifications": grouped_notifications,
        },
    )


def notification_summary_payload(user):
    notifications = list(user.notifications.all()[:5])
    return {
        "unread_count": user.notifications.filter(read_at__isnull=True).count(),
        "notifications": [
            {
                "id": str(notification.pk),
                "title": notification.title,
                  "message": notification.message,
                  "category": notification.category,
                  "category_label": notification.get_category_display(),
                  "created_at": notification.created_at.isoformat(),
                "age": f"{timesince(notification.created_at, timezone.now())} ago",
                "is_read": notification.is_read,
                "open_url": reverse(
                    "registry:open_notification", args=(notification.pk,)
                ),
            }
            for notification in notifications
        ],
        "all_url": reverse("registry:notifications"),
    }


@login_required
@require_http_methods(["GET"])
def notification_summary(request):
    response = JsonResponse(notification_summary_payload(request.user))
    response["Cache-Control"] = "no-store"
    return response


async def _notification_stream_state(user_id):
    notifications = Notification.objects.filter(recipient_id=user_id)
    latest = await notifications.values("id", "created_at").afirst()
    return (
        await notifications.filter(read_at__isnull=True).acount(),
        str(latest["id"]) if latest else "",
        latest["created_at"].isoformat() if latest else "",
    )


class AsyncNotificationEventStream:
    """An explicitly asynchronous SSE iterator for Django's ASGI handler."""

    def __init__(self, user_id):
        self.user_id = user_id

    def __aiter__(self):
        return self._events()

    async def _events(self):
        if stop_requested():
            return
        state = await _notification_stream_state(self.user_id)
        yield b"event: ready\ndata: {}\n\n"
        # An EventSource reconnect has no server-side history. Ask the
        # existing client to fetch the current summary and deduplicate by ID.
        yield b"event: notifications-changed\ndata: {}\n\n"
        elapsed = 0
        try:
            while True:
                await asyncio.sleep(3)
                if stop_requested():
                    return
                elapsed += 3
                next_state = await _notification_stream_state(self.user_id)
                if next_state != state:
                    state = next_state
                    yield b"event: notifications-changed\ndata: {}\n\n"
                    elapsed = 0
                elif elapsed >= 18:
                    yield b": keep-alive\n\n"
                    elapsed = 0
        except asyncio.CancelledError:
            return


@login_required
@require_http_methods(["GET"])
async def notification_stream(request):
    # A long-lived response would occupy a WSGI worker. Refuse the stream there
    # so the browser's ordinary polling fallback remains the safe degradation.
    if not hasattr(request, "scope"):
        response = JsonResponse(
            {"detail": "Live notifications require the ASGI application."},
            status=503,
        )
        response["Cache-Control"] = "no-store"
        return response

    user = await request.auser()
    user_id = user.pk

    response = StreamingHttpResponse(
        AsyncNotificationEventStream(user_id),
        content_type="text/event-stream",
    )
    response["Cache-Control"] = "no-cache, no-store"
    response["X-Accel-Buffering"] = "no"
    return response


@login_required
@require_http_methods(["GET"])
def open_notification(request, notification_id):
    notification = get_object_or_404(
        Notification, pk=notification_id, recipient=request.user
    )
    if notification.read_at is None:
        notification.read_at = timezone.now()
        notification.save(update_fields=("read_at",))
    destination = notification.destination or reverse("registry:notifications")
    if not destination.startswith("/") or destination.startswith("//"):
        destination = reverse("registry:notifications")
    return redirect(destination)


@login_required
@require_http_methods(["POST"])
def mark_notifications_read(request):
    request.user.notifications.filter(read_at__isnull=True).update(read_at=timezone.now())
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "unread_count": 0})
    next_url = request.POST.get("next", "")
    if next_url.startswith("/") and not next_url.startswith("//"):
        return redirect(next_url)
    return redirect("registry:notifications")


def about_notice(request):
    if current_state()["construction"]:
        return render(request, "maintenance.html", {"about_auto_open": True})
    return home(request, about_auto_open=True)


def privacy_notice(request):
    if current_state()["construction"]:
        return render(request, "maintenance.html", {"privacy_auto_open": True})
    return home(request, privacy_auto_open=True)


def development_disclosure(request):
    return render(request, "registry/development_disclosure.html")


@login_required
@require_http_methods(["GET"])
@never_cache
def download_my_data(request):
    from .participant_data import first_release_data

    participant = request.user
    payload = {
        "format_version": 2,
        "exported_at": timezone.now().isoformat(),
        "participant": {
            "id": str(participant.id),
            "nickname": participant.nickname,
            "nationality": participant.nationality.code,
            "email": participant.email,
            "status": participant.status,
            "registered_at": participant.registered_at.isoformat(),
            "verified_at": (
                participant.verified_at.isoformat()
                if participant.verified_at
                else None
            ),
            "privacy_notice_acknowledged_at": (
                participant.privacy_notice_acknowledged_at.isoformat()
                if participant.privacy_notice_acknowledged_at
                else None
            ),
            "privacy_notice_version": participant.privacy_notice_version,
            "age_eligibility_confirmed_at": (
                participant.age_eligibility_confirmed_at.isoformat()
                if participant.age_eligibility_confirmed_at
                else None
            ),
            "age_policy_version": participant.age_policy_version,
            "roles": list(
                participant.groups.order_by("name").values_list("name", flat=True)
            ),
            "connected_accounts": [
                {
                    "provider": account.provider,
                    "provider_identity": account.provider_identity,
                    "display_name": account.display_name,
                    "profile_url": account.channel_url,
                    "status": account.status,
                    "granted_scopes": account.granted_scopes,
                    "provider_metadata": account.provider_metadata,
                    "connected_at": account.connected_at.isoformat(),
                    "refreshed_at": (
                        account.refreshed_at.isoformat()
                        if account.refreshed_at
                        else None
                    ),
                }
                for account in participant.streaming_accounts.all()
            ],
            "deletion_requested_at": (
                participant.deletion_requested_at.isoformat()
                if participant.deletion_requested_at
                else None
            ),
            "notifications": [
                {
                    "id": str(notification.id),
                    "category": notification.category,
                    "title": notification.title,
                    "message": notification.message,
                    "destination": notification.destination,
                    "created_at": notification.created_at.isoformat(),
                    "read_at": notification.read_at.isoformat() if notification.read_at else None,
                }
                for notification in participant.notifications.all()
            ],
            "challenge_runs": [
                {
                    "run_id": run.run_id,
                    "status": run.status,
                    "lifecycle_status": run.lifecycle_status,
                    "character_name": run.character_name,
                    "generated_at": run.generated_at.isoformat(),
                    "current_kills": run.current_kills,
                    "event_sequence": run.event_sequence,
                    "event_hash": run.event_hash,
                    "bootstrapped": run.bootstrapped,
                    "first_submitted_at": run.first_submitted_at.isoformat(),
                    "updated_at": run.updated_at.isoformat(),
                    "submissions": [
                        {
                            "id": str(submission.id),
                            "status": submission.status,
                            "checksum": submission.checksum,
                            "generated_at": submission.generated_at.isoformat(),
                            "current_kills": submission.current_kills,
                            "event_sequence": submission.event_sequence,
                            "event_hash": submission.event_hash,
                            "submitted_at": submission.submitted_at.isoformat(),
                            "reviewed_at": (
                                submission.reviewed_at.isoformat()
                                if submission.reviewed_at
                                else None
                            ),
                        }
                        for submission in run.submissions.all()
                    ],
                }
                for run in participant.challenge_runs.prefetch_related("submissions")
            ],
        },
    }
    payload["participant"].update(first_release_data(participant))
    payload["participant"]["deletion_request_note"] = participant.deletion_request_note
    payload["participant"]["deletion_request_reference"] = participant.deletion_request_reference
    response = JsonResponse(payload, json_dumps_params={"indent": 2})
    response["Content-Disposition"] = (
        'attachment; filename="rat-race-participant-data.json"'
    )
    return response


@login_required
@require_http_methods(["GET", "POST"])
def request_account_closure(request):
    if request.user.deletion_requested_at:
        return redirect("registry:account_closure_received")

    form = AccountClosureRequestForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            from .youtube_integration import disconnect_youtube_for_closure
            Participant.objects.select_for_update().get(pk=request.user.pk)
            request.user.deletion_requested_at = timezone.now()
            request.user.deletion_request_reference = uuid.uuid4()
            request.user.deletion_request_note = form.cleaned_data["note"].strip()
            request.user.save(
                update_fields=(
                    "deletion_requested_at",
                    "deletion_request_reference",
                    "deletion_request_note",
                )
            )
            disconnect_youtube_for_closure(request.user)
        return redirect("registry:account_closure_received")
    return render(request, "registry/account_closure.html", {"form": form})


@login_required
def account_closure_received(request):
    if not request.user.deletion_requested_at:
        return redirect("registry:account_closure")
    return render(request, "registry/account_closure_received.html")


@require_http_methods(["GET", "POST"])
@never_cache
def password_reset_request(request):
    if request.user.is_authenticated:
        return redirect("registry:account")
    form = PasswordResetRequestForm(request.POST or None)
    submitted = False
    development_reset_url = None
    status = 200
    if request.method == "POST" and exceeded(
        "password-reset-ip",
        request_ip(request),
        settings.PASSWORD_RESET_IP_RATE_LIMIT,
        settings.PASSWORD_RESET_RATE_WINDOW_SECONDS,
    ):
        form.add_error(None, "Too many requests. Please wait and try again.")
        status = 429
    elif request.method == "POST" and form.is_valid() and exceeded(
        "password-reset-email",
        form.cleaned_data["email"],
        settings.PASSWORD_RESET_EMAIL_RATE_LIMIT,
        settings.PASSWORD_RESET_RATE_WINDOW_SECONDS,
    ):
        form.add_error(None, "Too many requests. Please wait and try again.")
        status = 429
    elif request.method == "POST" and form.is_valid():
        if not validate_turnstile(
            request.POST.get("cf-turnstile-response", ""), request_ip(request)
        ):
            request.account_audit_outcome = "captcha-rejected"
            form.add_error(None, "Please complete the human verification and try again.")
            status = 400
        else:
            submitted = True
            participant = Participant.objects.filter(
                normalized_email=form.cleaned_data["email"].casefold(),
                status=Participant.Status.VERIFIED,
                is_active=True,
            ).first()
            if participant:
                uid = urlsafe_base64_encode(force_bytes(participant.pk))
                token = default_token_generator.make_token(participant)
                reset_url = request.build_absolute_uri(
                    reverse(
                        "registry:password_reset_confirm",
                        kwargs={"uidb64": uid, "token": token},
                    )
                )
                if deliver_account_email(request, participant, send_password_reset_email, reset_url) and settings.DEBUG:
                    development_reset_url = reset_url
    if request.method == "POST" and status == 200 and not submitted:
        request.account_audit_outcome = "validation-rejected"
    retry_seconds = None
    if status == 429:
        window = settings.PASSWORD_RESET_RATE_WINDOW_SECONDS
        deadlines = [rate_limit_retry_at(
            "password-reset-ip", request_ip(request), settings.PASSWORD_RESET_IP_RATE_LIMIT, window,
        )]
        if form.cleaned_data.get("email"):
            deadlines.append(rate_limit_retry_at(
                "password-reset-email", form.cleaned_data["email"], settings.PASSWORD_RESET_EMAIL_RATE_LIMIT, window,
            ))
        now = timezone.now()
        retry_at = max((value for value in deadlines if value), default=now + timedelta(seconds=window))
        retry_seconds = max(1, math.ceil((retry_at - now).total_seconds()))
        # Round up so the displayed time never invites a premature retry.
        if retry_at.second or retry_at.microsecond:
            retry_at = retry_at.replace(second=0, microsecond=0) + timedelta(minutes=1)
        form.errors.pop("__all__", None)
        form.add_error(None, "Too many requests. Try again after " + retry_at.astimezone(datetime_timezone.utc).strftime("%H:%M UTC on %d %b") + ".")
    response = render(
        request,
        "registry/password_reset_request.html",
        {
            "form": form,
            "submitted": submitted,
            "development_reset_url": development_reset_url,
            "turnstile_site_key": turnstile_site_key(),
        },
        status=status,
    )
    if retry_seconds is not None:
        response["Retry-After"] = str(retry_seconds)
    return response


@require_http_methods(["GET", "POST"])
def password_reset_confirm(request, uidb64, token):
    try:
        participant_id = urlsafe_base64_decode(uidb64).decode("utf-8")
        participant = Participant.objects.get(pk=participant_id)
    except (ValueError, UnicodeDecodeError, Participant.DoesNotExist):
        participant = None

    if participant is None or not default_token_generator.check_token(
        participant, token
    ):
        return render(
            request,
            "registry/password_reset_confirm.html",
            {"valid_link": False},
            status=400,
        )

    form = SetPasswordForm(participant, request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("registry:password_reset_complete")
    return render(
        request,
        "registry/password_reset_confirm.html",
        {"valid_link": True, "form": form},
    )


@never_cache
def password_reset_complete(request):
    if request.user.is_authenticated:
        return redirect("registry:account")
    return render(request, "registry/password_reset_complete.html")

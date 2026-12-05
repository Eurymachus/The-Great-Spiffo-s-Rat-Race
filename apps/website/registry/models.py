from django.utils import timezone
from .evidence_storage import MinimalEvidenceMixin
import uuid

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django_countries.fields import CountryField


class ParticipantManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, nickname, password=None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        if not nickname:
            raise ValueError("A participant nickname is required.")
        email = self.normalize_email(email).casefold()
        participant = self.model(email=email, nickname=nickname, **extra_fields)
        participant.set_password(password)
        participant.save(using=self._db)
        return participant

    def create_superuser(self, email, nickname, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("status", Participant.Status.VERIFIED)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("A superuser must have staff and superuser access.")
        return self.create_user(email, nickname, password, **extra_fields)


class Participant(AbstractUser):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending verification"
        VERIFIED = "verified", "Verified"
        EXPIRED = "expired", "Expired"
        DISABLED = "disabled", "Disabled"
        REMOVED = "removed", "Removed"

    class AvatarStatus(models.TextChoices):
        NONE = "none", "No avatar"
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Declined"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None
    nickname = models.CharField(max_length=40)
    nationality = CountryField("country / territory", blank=True, blank_label="Prefer not to say")
    normalized_nickname = models.CharField(max_length=40, unique=True, editable=False)
    email = models.EmailField(unique=True)
    normalized_email = models.EmailField(unique=True, editable=False)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    registered_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_sent_at = models.DateTimeField(null=True, blank=True)
    verification_revision = models.UUIDField(null=True, blank=True, editable=False)
    last_page_activity_at = models.DateTimeField(null=True, blank=True, editable=False)
    privacy_notice_acknowledged_at = models.DateTimeField(null=True, blank=True)
    privacy_notice_version = models.CharField(max_length=20, blank=True)
    age_eligibility_confirmed_at = models.DateTimeField(null=True, blank=True)
    age_policy_version = models.CharField(max_length=20, blank=True)
    deletion_requested_at = models.DateTimeField(null=True, blank=True)
    deletion_request_reference = models.UUIDField(null=True, blank=True, editable=False)
    deletion_request_note = models.TextField(blank=True)
    admin_notes = models.TextField(blank=True)
    retention_hold = models.BooleanField(
        default=False,
        help_text="Pause deletion for an active dispute or obligation. Record the reason and review date in admin notes.",
    )
    avatar = models.ImageField(upload_to="participant_avatars/", blank=True)
    avatar_status = models.CharField(
        max_length=16, choices=AvatarStatus.choices, default=AvatarStatus.NONE
    )
    avatar_review_path = models.CharField(max_length=255, blank=True, editable=False)
    avatar_moderation_note = models.CharField(max_length=255, blank=True, editable=False)
    avatar_submitted_at = models.DateTimeField(null=True, blank=True)
    primary_streaming_account = models.ForeignKey(
        "StreamingAccount",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="primary_for_participants",
        help_text="The connected Twitch or YouTube channel shown on public rankings.",
    )

    objects = ParticipantManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nickname"]

    class Meta:
        ordering = ("-registered_at",)

    def save(self, *args, **kwargs):
        self.nickname = self.nickname.strip()
        self.email = self.email.strip().casefold()
        self.normalized_nickname = self.nickname.casefold()
        self.normalized_email = self.email.casefold()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nickname


class AccountClosureRecord(models.Model):
    reference = models.UUIDField(primary_key=True, editable=False)
    requested_at = models.DateTimeField()
    processed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-processed_at",)

    def __str__(self):
        return f"Closure {self.reference}"


class RetentionFileDeletion(models.Model):
    """Committed file deletion work, retried outside the account transaction."""

    kind = models.CharField(max_length=16, choices=(("avatar", "Avatar"), ("quarantine", "Quarantine")))
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("kind", "name"), name="unique_retention_file_deletion")]


class Notification(models.Model):
    class Category(models.TextChoices):
        ACCOUNT = "account", "Account"
        SUBMISSION = "submission", "Submission"
        EVENT = "event", "Event"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        Participant, on_delete=models.CASCADE, related_name="notifications"
    )
    category = models.CharField(
        max_length=16, choices=Category.choices, default=Category.ACCOUNT
    )
    title = models.CharField(max_length=120)
    message = models.CharField(max_length=300)
    destination = models.CharField(
        max_length=500, blank=True,
        help_text="Optional local path opened when the notification is selected.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at", "-id")

    def __str__(self):
        return f"{self.recipient}: {self.title}"

    @property
    def is_read(self):
        return self.read_at is not None


class StreamingAccount(models.Model):
    class Provider(models.TextChoices):
        DISCORD = "discord", "Discord"
        TWITCH = "twitch", "Twitch"
        YOUTUBE = "youtube", "YouTube"

    class Status(models.TextChoices):
        CONNECTED = "connected", "Connected"
        RECONNECT_REQUIRED = "reconnect_required", "Reconnect required"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    participant = models.ForeignKey(
        Participant,
        on_delete=models.CASCADE,
        related_name="streaming_accounts",
    )
    provider = models.CharField(max_length=16, choices=Provider.choices)
    provider_identity = models.CharField(
        max_length=255,
        help_text="The provider's immutable account identifier.",
    )
    channel_identity = models.CharField(
        max_length=255,
        help_text="The immutable broadcaster or channel identifier.",
    )
    display_name = models.CharField(max_length=255)
    channel_url = models.URLField(max_length=500)
    granted_scopes = models.JSONField(default=list, blank=True)
    provider_metadata = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=24,
        choices=Status.choices,
        default=Status.CONNECTED,
    )
    connected_at = models.DateTimeField(auto_now_add=True)
    refreshed_at = models.DateTimeField(null=True, blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)
    encrypted_access_token = models.TextField(blank=True, editable=False)
    encrypted_refresh_token = models.TextField(blank=True, editable=False)
    token_validated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "platform integration"
        verbose_name_plural = "platform integrations"
        ordering = ("provider",)
        constraints = (
            models.UniqueConstraint(
                fields=("participant", "provider"),
                name="unique_streaming_provider_per_participant",
            ),
            models.UniqueConstraint(
                fields=("provider", "provider_identity"),
                name="unique_streaming_provider_identity",
            ),
            models.UniqueConstraint(
                fields=("provider", "channel_identity"),
                name="unique_streaming_channel_identity",
            ),
        )

    def __str__(self):
        return f"{self.participant}: {self.get_provider_display()}"


class YouTubeRevocation(models.Model):
    """Encrypted retry outbox, independent of the deleted channel/cache."""
    participant = models.ForeignKey(Participant, null=True, on_delete=models.SET_NULL)
    encrypted_token = models.TextField(editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    next_attempt_at = models.DateTimeField(default=timezone.now, db_index=True)
    attempts = models.PositiveIntegerField(default=0)
    last_status = models.PositiveIntegerField(null=True)


class StreamingMedia(models.Model):
    class Kind(models.TextChoices):
        VIDEO = "video", "Video"
        CLIP = "clip", "Clip"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    account = models.ForeignKey(
        StreamingAccount, on_delete=models.CASCADE, related_name="media"
    )
    kind = models.CharField(max_length=12, choices=Kind.choices)
    provider_media_id = models.CharField(max_length=255)
    parent_media_id = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=500, blank=True)
    canonical_url = models.URLField(max_length=1000)
    thumbnail_url = models.URLField(max_length=1000, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    vod_offset_seconds = models.PositiveIntegerField(null=True, blank=True)
    metadata_snapshot = models.JSONField(default=dict, blank=True)
    refreshed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "cached streaming media"
        verbose_name_plural = "cached streaming media"
        ordering = ("-published_at", "kind", "provider_media_id")
        constraints = (
            models.UniqueConstraint(
                fields=("account", "kind", "provider_media_id"),
                name="unique_streaming_media_per_account",
            ),
        )

    def __str__(self):
        return self.title or self.provider_media_id


class WorkshopMod(models.Model):
    class Ruling(models.TextChoices):
        REQUIRED = "required", "Required"
        ALLOWED = "allowed", "Allowed"
        DISALLOWED = "disallowed", "Disallowed"
        PENDING = "pending", "Pending review"

    class PreviousUnstableRuling(models.TextChoices):
        ALLOWED = "allowed", "Allowed"
        DISALLOWED = "disallowed", "Disallowed"
        NOT_REVIEWED = "not_reviewed", "Not reviewed"
        UNKNOWN = "unknown", "Unknown"

    workshop_id = models.CharField(max_length=20)
    mod_id = models.CharField(max_length=128, blank=True, help_text="Case-sensitive Project Zomboid mod ID.")
    title = models.CharField(max_length=255)
    steam_url = models.URLField(max_length=500)
    preview_url = models.URLField(max_length=1000, blank=True)
    creator_steam_id = models.CharField(max_length=32, blank=True)
    ruling = models.CharField(
        max_length=16,
        choices=Ruling.choices,
        default=Ruling.PENDING,
        db_index=True,
    )
    is_recommended = models.BooleanField(
        default=False,
        help_text="Feature this Allowed mod in the public Recommended section.",
    )
    public_rationale = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        "Participant",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_workshop_mods",
    )
    reviewed_at = models.DateTimeField(blank=True, null=True)
    previous_unstable_ruling = models.CharField(
        max_length=16,
        choices=PreviousUnstableRuling.choices,
        default=PreviousUnstableRuling.NOT_REVIEWED,
    )
    unstable_ruling_notes = models.TextField(blank=True)
    submission_reason = models.TextField(blank=True)
    submitted_by = models.ForeignKey(
        "Participant",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="submitted_workshop_mods",
    )
    steam_checked_at = models.DateTimeField(blank=True, null=True)
    steam_categories = models.JSONField(default=list, blank=True, editable=False)
    declared_mod_ids = models.JSONField(default=list, blank=True, editable=False)
    steam_description = models.CharField(max_length=400, blank=True, editable=False)
    steam_subscribers = models.PositiveBigIntegerField(null=True, editable=False)
    steam_metadata_refreshed_at = models.DateTimeField(null=True, editable=False)
    steam_metadata_attempted_at = models.DateTimeField(null=True, editable=False)
    participant_usage = models.PositiveIntegerField(null=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("title", "workshop_id")
        verbose_name = "Workshop mod"
        verbose_name_plural = "Workshop mods"
        constraints = (
            models.UniqueConstraint(fields=("workshop_id", "mod_id"), name="workshop_mod_pair_unique"),
            models.CheckConstraint(
                condition=models.Q(is_recommended=False) | models.Q(ruling="allowed"),
                name="recommended_workshop_mod_is_allowed",
            ),
        )

    def __str__(self):
        return f"{self.title} ({self.mod_id})" if self.mod_id else self.title


class ExploitRuling(models.Model):
    class Classification(models.TextChoices):
        BANNED = "banned", "Banned exploit"
        AVOID = "avoid", "Avoid if possible"

    title = models.CharField(max_length=160, unique=True)
    slug = models.SlugField(max_length=170, unique=True)
    classification = models.CharField(
        max_length=16,
        choices=Classification.choices,
        db_index=True,
    )
    ruling = models.TextField(
        help_text="The concise public ruling shown first on the Exploits page."
    )
    guidance = models.TextField(
        blank=True,
        help_text="Optional clarification, examples, or boundaries for this ruling.",
    )
    position = models.PositiveSmallIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("position", "title")
        verbose_name = "exploit ruling"
        verbose_name_plural = "exploit rulings"

    def __str__(self):
        return self.title


class ExploitRulingImage(models.Model):
    ruling = models.ForeignKey(
        ExploitRuling,
        on_delete=models.CASCADE,
        related_name="example_images",
    )
    image = models.ForeignKey(
        "branding.ManagedImage",
        on_delete=models.PROTECT,
        related_name="exploit_ruling_examples",
    )
    alternative_text = models.CharField(
        max_length=240,
        help_text="Describe the useful content of the image for visitors who cannot see it.",
    )
    caption = models.CharField(max_length=240, blank=True)
    position = models.PositiveSmallIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ("position", "pk")
        verbose_name = "exploit example image"
        verbose_name_plural = "exploit example images"

    def __str__(self):
        return self.caption or self.image.name


class WorkshopModVote(models.Model):
    class Decision(models.TextChoices):
        ALLOW = "allow", "Allow"
        DISALLOW = "disallow", "Disallow"
        DISCUSS = "discuss", "Discuss"

    workshop_mod = models.ForeignKey(
        WorkshopMod,
        on_delete=models.CASCADE,
        related_name="team_votes",
    )
    voter = models.ForeignKey(
        "Participant",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="workshop_mod_votes",
    )
    voter_name = models.CharField(max_length=150)
    decision = models.CharField(max_length=16, choices=Decision.choices)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("created_at", "pk")
        constraints = (
            models.UniqueConstraint(
                fields=("workshop_mod", "voter"),
                name="one_vote_per_team_member_per_workshop_mod",
            ),
        )

    def __str__(self):
        return f"{self.voter_name}: {self.get_decision_display()}"


class ChallengeMode(models.Model):
    evidence_required = models.BooleanField(default=True, help_text="Require a Twitch or YouTube VOD for submission and manual approval. Automatic approval always requires verified evidence.")
    key = models.CharField(
        max_length=160,
        unique=True,
        help_text="The exact challenge ID exported by Project Zomboid.",
    )
    display_name = models.CharField(max_length=160)
    game_mode_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="The expected Project Zomboid game-mode name, retained for comparison.",
    )
    description = models.TextField(blank=True)
    max_active_runs_per_participant = models.PositiveSmallIntegerField(
        default=1,
        help_text=(
            "Maximum active runs each participant may have in this challenge mode. "
            "Updates to an existing active run do not use another slot."
        ),
    )
    max_pending_deceased_runs_per_participant = models.PositiveSmallIntegerField(
        null=True, blank=True, default=None,
        help_text="Maximum pending deceased runs per participant. Leave blank for unlimited.",
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "display_name", "key")
        verbose_name = "challenge mode"
        verbose_name_plural = "challenge modes"

    def __str__(self):
        return self.display_name


class ChallengeModeAlias(models.Model):
    challenge_mode = models.ForeignKey(
        ChallengeMode, on_delete=models.CASCADE, related_name="aliases"
    )
    key = models.CharField(
        max_length=160,
        unique=True,
        help_text="An exact historical or alternative challenge ID.",
    )

    class Meta:
        ordering = ("key",)
        verbose_name = "challenge mode alias"
        verbose_name_plural = "challenge mode aliases"

    def __str__(self):
        return self.key


class ParticipantChallengeModeLimit(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, related_name="challenge_mode_limits")
    challenge_mode = models.ForeignKey(ChallengeMode, on_delete=models.CASCADE, related_name="participant_limits")
    max_active_runs = models.PositiveSmallIntegerField(null=True, blank=True)
    max_pending_deceased_runs = models.PositiveSmallIntegerField(null=True, blank=True)
    reason = models.TextField()
    expires_at = models.DateTimeField(null=True, blank=True)
    set_by = models.ForeignKey(Participant, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = (models.UniqueConstraint(fields=("participant", "challenge_mode"), name="unique_participant_challenge_mode_limit"),)

    def __str__(self):
        return f"{self.participant} - {self.challenge_mode}"


class ChallengeRun(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending first approval"
        OFFICIAL = "official", "Verified"

    class Lifecycle(models.TextChoices):
        ACTIVE = "active", "Active"
        DECEASED = "deceased", "Deceased"
        ABANDONED = "abandoned", "Abandoned"
        COMPLETED = "completed", "Completed"
        INVALIDATED = "invalidated", "Invalidated"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    participant = models.ForeignKey(
        Participant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="challenge_runs",
    )
    run_id = models.CharField(max_length=160, unique=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    approved_submission = models.ForeignKey(
        "RunSubmission",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    challenge_mode = models.ForeignKey(
        ChallengeMode,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="runs",
    )
    challenge_id = models.CharField(max_length=160, blank=True)
    challenge_game_mode = models.CharField(max_length=255, blank=True)
    starting_challenge_mode = models.ForeignKey(
        ChallengeMode,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="starting_runs",
    )
    starting_challenge_id = models.CharField(max_length=160, blank=True)
    starting_challenge_game_mode = models.CharField(max_length=255, blank=True)
    lifecycle_status = models.CharField(
        max_length=16, choices=Lifecycle.choices, default=Lifecycle.ACTIVE
    )
    reported_lifecycle_status = models.CharField(
        max_length=16, choices=Lifecycle.choices, default=Lifecycle.ACTIVE
    )
    participant_deactivated_at = models.DateTimeField(null=True, blank=True)
    export_format = models.PositiveSmallIntegerField()
    generated_at = models.DateTimeField()
    current_kills = models.PositiveBigIntegerField(default=0)
    event_sequence = models.PositiveBigIntegerField(default=0)
    event_hash = models.CharField(max_length=64)
    character_name = models.CharField(max_length=160, blank=True)
    bootstrapped = models.BooleanField(default=False)
    latest_projection = models.JSONField(default=dict, blank=True)
    latest_events = models.JSONField(default=list, blank=True)
    first_submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at",)

    def __str__(self):
        return self.character_name or self.run_id

    @property
    def in_game_day(self):
        events = self.latest_events or []
        if not events and self.approved_submission_id:
            from .run_exports import InvalidRunExport, decode_run_export

            try:
                events = decode_run_export(self.approved_submission.raw_export).events
            except InvalidRunExport:
                events = []
        world_ages = [
            event.get("world_age_hours")
            for event in events
            if isinstance(event, dict)
            and isinstance(event.get("world_age_hours"), (int, float))
        ]
        return max(1, int(max(world_ages) // 24) + 1) if world_ages else None

    @property
    def approved_submission_count(self):
        return sum(
            submission.status == RunSubmission.Status.APPROVED
            for submission in self.submissions.all()
        )

    @property
    def challenge_mode_display(self):
        if self.challenge_mode_id:
            return self.challenge_mode.display_name
        if self.challenge_id:
            return f"{self.challenge_id} (Unmapped)"
        return "Legacy / Unspecified"


class RunContractState(models.Model):
    run = models.OneToOneField(
        ChallengeRun, on_delete=models.CASCADE, related_name="contract_state"
    )
    projection_schema = models.PositiveSmallIntegerField()


class RunCharacter(models.Model):
    SEX_CHOICES = (("male", "Male"), ("female", "Female"))
    starting_sex = models.CharField(max_length=6, blank=True, choices=SEX_CHOICES)
    current_sex = models.CharField(max_length=6, blank=True, choices=SEX_CHOICES)
    run = models.OneToOneField(
        ChallengeRun, on_delete=models.CASCADE, related_name="character_record"
    )
    starting_forename = models.CharField(max_length=160, blank=True)
    starting_surname = models.CharField(max_length=160, blank=True)
    starting_display_name = models.CharField(max_length=160, blank=True)
    starting_occupation_raw_id = models.CharField(max_length=255, blank=True)
    starting_occupation = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="starting_run_characters",
    )
    current_forename = models.CharField(max_length=160, blank=True)
    current_surname = models.CharField(max_length=160, blank=True)
    current_display_name = models.CharField(max_length=160, blank=True)
    current_occupation_raw_id = models.CharField(max_length=255, blank=True)
    current_occupation = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="current_run_characters",
    )
    selected_traits_partial = models.BooleanField(default=False)
    selected_traits_captured_utc = models.PositiveBigIntegerField(null=True, blank=True)


class RunCharacterTrait(models.Model):
    class Phase(models.TextChoices):
        SELECTED_STARTING = "selected_starting", "Selected starting"
        SPAWNED_STARTING = "spawned_starting", "Spawned starting"
        CURRENT = "current", "Current"

    character = models.ForeignKey(
        RunCharacter, on_delete=models.CASCADE, related_name="traits"
    )
    raw_trait_id = models.CharField(max_length=255)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_character_traits",
    )
    phase = models.CharField(max_length=24, choices=Phase.choices)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("phase", "position", "raw_trait_id")
        constraints = (
            models.UniqueConstraint(
                fields=("character", "phase", "raw_trait_id"),
                name="unique_run_character_trait_phase",
            ),
        )


class RunStartingLocation(models.Model):
    class SelectionMode(models.TextChoices):
        EXPLICIT = "explicit", "Explicit"
        RANDOM = "random", "Random"

    run = models.OneToOneField(
        ChallengeRun, on_delete=models.CASCADE, related_name="starting_location"
    )
    chosen_region_schema = models.PositiveSmallIntegerField(null=True, blank=True)
    selection_mode = models.CharField(
        max_length=16, choices=SelectionMode.choices, blank=True
    )
    resolved_region_raw_id = models.CharField(max_length=255, blank=True)
    resolved_region_catalogue = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="resolved_starting_regions",
    )
    chosen_region_captured_utc = models.PositiveBigIntegerField(null=True, blank=True)
    x = models.IntegerField(null=True, blank=True)
    y = models.IntegerField(null=True, blank=True)
    z = models.IntegerField(null=True, blank=True)
    building_def_id = models.CharField(max_length=160, blank=True)
    captured_utc = models.PositiveBigIntegerField(null=True, blank=True)
    world_age_hours = models.FloatField(null=True, blank=True)
    partial = models.BooleanField(default=False)
    registered_kind = models.CharField(max_length=24, blank=True)
    registered_raw_id = models.CharField(max_length=255, blank=True)
    registry_version = models.PositiveIntegerField(null=True, blank=True)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="observed_run_starting_locations",
    )
    map_location_version = models.ForeignKey(
        "zomboid_catalogue.MapLocationVersion",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_starting_locations",
    )


class RunDeathSummary(models.Model):
    terminal_wounds_captured = models.BooleanField(default=False)
    sleeping_pills_taken = models.PositiveIntegerField(null=True, blank=True)
    intoxication_at_death = models.FloatField(null=True, blank=True)
    last_living_hypothermia_level = models.PositiveSmallIntegerField(null=True, blank=True)
    last_living_thermal_damage_stage = models.FloatField(null=True, blank=True)
    last_living_thermal_utc = models.PositiveBigIntegerField(null=True, blank=True)
    last_living_thermal_world_age_hours = models.FloatField(null=True, blank=True)
    last_living_thermal_age_milliseconds = models.PositiveBigIntegerField(null=True, blank=True)
    thermal_damage_stage_at_death = models.FloatField(null=True, blank=True)
    food_sickness = models.FloatField(null=True, blank=True)
    poison = models.FloatField(null=True, blank=True)
    corpse_sickness_rate = models.FloatField(null=True, blank=True)
    wound_infection_level = models.FloatField(null=True, blank=True)
    run = models.OneToOneField(ChallengeRun, on_delete=models.CASCADE, related_name="death_summary")
    schema = models.PositiveSmallIntegerField()
    capture_context = models.CharField(max_length=24)
    cause = models.CharField(max_length=64)
    certainty = models.CharField(max_length=24)
    last_damage_source = models.CharField(max_length=64, blank=True)
    killed_by_fall = models.BooleanField(null=True)
    death_drag_down = models.BooleanField(null=True)
    infected_at_death = models.BooleanField(null=True)
    x = models.IntegerField(null=True)
    y = models.IntegerField(null=True)
    z = models.IntegerField(null=True)
    building_def_id = models.CharField(max_length=160, blank=True)
    registered_kind = models.CharField(max_length=24, blank=True)
    registered_raw_id = models.CharField(max_length=255, blank=True)
    registry_version = models.PositiveIntegerField(null=True)
    location_captured_utc = models.PositiveBigIntegerField(null=True)
    location_world_age_hours = models.FloatField(null=True)


class RunDeathWound(models.Model):
    summary = models.ForeignKey(RunDeathSummary, on_delete=models.CASCADE, related_name="terminal_wounds")
    injury_type = models.CharField(max_length=24)
    body_part = models.CharField(max_length=32)
    remaining_time = models.FloatField()
    bandaged = models.BooleanField()
    bleeding_time = models.FloatField()
    zombie_association = models.CharField(max_length=24)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("summary", "injury_type", "body_part"),
                                               name="unique_run_death_wound")]


class RunDeathDamage(models.Model):
    food_sickness = models.FloatField(null=True, blank=True)
    poison = models.FloatField(null=True, blank=True)
    corpse_sickness_rate = models.FloatField(null=True, blank=True)
    wound_infection_level = models.FloatField(null=True, blank=True)
    summary = models.ForeignKey(RunDeathSummary, on_delete=models.CASCADE, related_name="recent_damage")
    source = models.CharField(max_length=64)
    amount = models.FloatField()
    age_milliseconds = models.PositiveIntegerField()
    observation_order = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ("observation_order",)
        constraints = [models.UniqueConstraint(fields=("summary", "source"), name="unique_run_death_damage_source")]


class RunLifecycleSummaryFields(models.Model):
    class CurrentState(models.TextChoices):
        COMPLETE = "complete", "Complete"
        INCOMPLETE = "incomplete", "Incomplete"

    first_completed_sequence = models.PositiveBigIntegerField(null=True, blank=True)
    first_completed_utc = models.PositiveBigIntegerField(null=True, blank=True)
    first_completed_world_age_hours = models.FloatField(null=True, blank=True)
    first_completed_elapsed_days = models.FloatField(null=True, blank=True)
    latest_completed_sequence = models.PositiveBigIntegerField(null=True, blank=True)
    latest_completed_utc = models.PositiveBigIntegerField(null=True, blank=True)
    latest_completed_world_age_hours = models.FloatField(null=True, blank=True)
    latest_completed_elapsed_days = models.FloatField(null=True, blank=True)
    latest_regressed_sequence = models.PositiveBigIntegerField(null=True, blank=True)
    latest_regressed_utc = models.PositiveBigIntegerField(null=True, blank=True)
    latest_regressed_world_age_hours = models.FloatField(null=True, blank=True)
    latest_regressed_elapsed_days = models.FloatField(null=True, blank=True)
    completion_count = models.PositiveIntegerField(default=0)
    regression_count = models.PositiveIntegerField(default=0)
    current_state = models.CharField(max_length=16, choices=CurrentState.choices)

    class Meta:
        abstract = True


class RunOutpost(RunLifecycleSummaryFields):
    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="authoritative_outposts"
    )
    raw_outpost_id = models.CharField(max_length=255)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_outpost_records",
    )
    discovered = models.BooleanField(default=False)
    discovered_world_age_hours = models.FloatField(default=0)
    stage = models.CharField(max_length=32)
    complete = models.BooleanField(default=False)
    progress = models.FloatField(default=0)
    passed_requirements = models.PositiveSmallIntegerField(default=0)
    total_requirements = models.PositiveSmallIntegerField(default=0)
    work_started_world_age_hours = models.FloatField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("run", "raw_outpost_id"),
                name="unique_run_authoritative_outpost",
            )
        ]


class RunOutpostDeliverable(RunLifecycleSummaryFields):
    outpost = models.ForeignKey(
        RunOutpost, on_delete=models.CASCADE, related_name="deliverables"
    )
    raw_deliverable_id = models.CharField(max_length=255)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_outpost_deliverable_records",
    )
    available = models.BooleanField(default=False)
    passed = models.BooleanField(default=False)
    current_value = models.FloatField(default=0)
    required_value = models.FloatField(default=0)
    observed_state = models.CharField(max_length=255, blank=True)
    progress = models.FloatField(default=0)
    observed_world_age_hours = models.FloatField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("outpost", "raw_deliverable_id"),
                name="unique_run_outpost_deliverable",
            )
        ]


class RunSkill(models.Model):
    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="authoritative_skills"
    )
    raw_skill_id = models.CharField(max_length=255)
    raw_category_id = models.CharField(max_length=255, blank=True)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_skill_records",
    )
    level = models.PositiveSmallIntegerField(default=0)
    xp = models.FloatField(default=0)

    class Meta:
        ordering = ("raw_category_id", "raw_skill_id")
        constraints = [
            models.UniqueConstraint(
                fields=("run", "raw_skill_id"),
                name="unique_run_authoritative_skill",
            )
        ]


class RunLandmark(models.Model):
    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="authoritative_landmarks"
    )
    raw_location_id = models.CharField(max_length=255)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_landmark_records",
    )
    registry_version = models.PositiveIntegerField(null=True, blank=True)
    partial = models.BooleanField(default=False)
    first_visit_utc = models.PositiveBigIntegerField(null=True, blank=True)
    first_visit_world_age_hours = models.FloatField(null=True, blank=True)
    building_id = models.CharField(max_length=160, blank=True)
    point_id = models.CharField(max_length=160, blank=True)
    discovery_method = models.CharField(max_length=160, blank=True)
    x = models.IntegerField(null=True, blank=True)
    y = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ("raw_location_id",)
        constraints = [
            models.UniqueConstraint(
                fields=("run", "raw_location_id"),
                name="unique_run_authoritative_landmark",
            )
        ]


class RunKillSummary(models.Model):
    run = models.OneToOneField(
        ChallengeRun, on_delete=models.CASCADE, related_name="kill_summary"
    )
    current_kills = models.PositiveBigIntegerField(default=0)
    weapon_partial = models.BooleanField(default=False)
    weapon_baseline_total = models.PositiveBigIntegerField(default=0)
    fire_deaths = models.PositiveBigIntegerField(default=0)
    fire_deaths_partial = models.BooleanField(default=False)
    zombie_kill_types_partial = models.BooleanField(default=False)
    standing = models.PositiveBigIntegerField(default=0)
    on_front = models.PositiveBigIntegerField(default=0)
    on_back = models.PositiveBigIntegerField(default=0)
    fence_assist = models.PositiveBigIntegerField(default=0)
    window_assist = models.PositiveBigIntegerField(default=0)


class RunWeaponKill(models.Model):
    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="weapon_kills"
    )
    raw_source_id = models.CharField(max_length=255)
    catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_weapon_kill_records",
    )
    kills = models.PositiveBigIntegerField(default=0)

    class Meta:
        ordering = ("-kills", "raw_source_id")
        constraints = [
            models.UniqueConstraint(
                fields=("run", "raw_source_id"),
                name="unique_run_weapon_kill_source",
            )
        ]


class OutdoorTemperatureFields(models.Model):
    temperature_minimum = models.FloatField(null=True, blank=True)
    temperature_maximum = models.FloatField(null=True, blank=True)
    temperature_minimum_observation = models.JSONField(default=dict, blank=True)
    temperature_maximum_observation = models.JSONField(default=dict, blank=True)
    temperature_partial = models.BooleanField(default=False)

    class Meta:
        abstract = True


class RunTemperatureSummary(OutdoorTemperatureFields):
    run = models.OneToOneField(
        ChallengeRun, on_delete=models.CASCADE, related_name="temperature_summary"
    )


class RunDailyRecord(OutdoorTemperatureFields):
    class State(models.TextChoices):
        SEALED = "sealed", "Sealed"
        ACTIVE = "active", "Active"

    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="daily_records"
    )
    state = models.CharField(max_length=12, choices=State.choices)
    day_index = models.PositiveIntegerField()
    calendar_year = models.PositiveIntegerField(null=True, blank=True)
    calendar_month = models.PositiveSmallIntegerField(null=True, blank=True)
    calendar_day = models.PositiveSmallIntegerField(null=True, blank=True)
    started_utc = models.PositiveBigIntegerField(null=True, blank=True)
    started_world_age_hours = models.FloatField(null=True, blank=True)
    observed_utc = models.PositiveBigIntegerField(null=True, blank=True)
    observed_world_age_hours = models.FloatField(null=True, blank=True)
    elapsed_world_hours = models.FloatField(null=True, blank=True)
    partial = models.BooleanField(default=False)
    partial_metrics = models.JSONField(default=list, blank=True)
    kill_delta = models.BigIntegerField(default=0)
    weight_delta_kilograms = models.FloatField(default=0)
    weight_kilograms = models.FloatField(null=True, blank=True)
    fire_death_delta = models.BigIntegerField(default=0)
    distance_delta_meters = models.FloatField(default=0)
    distance_on_foot_meters = models.FloatField(null=True, blank=True)
    distance_driver_meters = models.FloatField(null=True, blank=True)
    butter_produced_delta = models.BigIntegerField(default=0)
    calories_consumed_delta = models.FloatField(default=0)
    generator_repair_delta = models.BigIntegerField(default=0)
    generator_condition_restored_delta = models.FloatField(default=0)
    nimble_movement_milliseconds_delta = models.BigIntegerField(default=0)
    active_gameplay_milliseconds_delta = models.BigIntegerField(default=0)

    class Meta:
        ordering = ("day_index", "state")
        constraints = [
            models.UniqueConstraint(
                fields=("run", "state", "day_index"),
                name="unique_run_daily_record_state",
            ),
            models.UniqueConstraint(
                fields=("run",),
                condition=models.Q(state="active"),
                name="unique_active_daily_record_per_run",
            ),
        ]


class RunDailyMetric(models.Model):
    class Kind(models.TextChoices):
        SKILL_XP = "skill_xp", "Skill XP"
        WEAPON_KILL = "weapon_kill", "Weapon kill"
        BROKEN_WEAPON = "broken_weapon", "Broken weapon"
        ANIMAL_SLAUGHTER = "animal_slaughter", "Animal slaughter"
        ANIMAL_TRAP = "animal_trap", "Animal trap"
        ANIMAL_BIRTH = "animal_birth", "Animal birth"
        ANIMAL_PET = "animal_pet", "Animal pet"
        MILK_COLLECTED = "milk_collected", "Milk collected"
        FLUID_CONSUMED = "fluid_consumed", "Fluid consumed"
        ENTERTAINMENT_LITERATURE = "entertainment_literature", "Leisure reading"
        COOKED_FOOD = "cooked_food", "Cooked food collected"
        FARMING_PLANTED = "farming_planted", "Plots sown"
        FARMING_HARVESTED = "farming_harvested", "Harvest actions"
        FARMING_PRODUCE = "farming_produce", "Harvested produce"
        FISH_CAUGHT = "fish_caught", "Fish caught"
        INJURY = "injury", "Injury"
        ZOMBIE_ASSOCIATED_INJURY = (
            "zombie_associated_injury",
            "Zombie-associated injury",
        )

    daily_record = models.ForeignKey(
        RunDailyRecord, on_delete=models.CASCADE, related_name="metrics"
    )
    kind = models.CharField(max_length=32, choices=Kind.choices)
    raw_primary_id = models.CharField(max_length=255)
    raw_secondary_id = models.CharField(max_length=255, blank=True)
    primary_catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="primary_run_daily_metrics",
    )
    secondary_catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="secondary_run_daily_metrics",
    )
    value = models.FloatField()

    class Meta:
        ordering = ("kind", "raw_primary_id", "raw_secondary_id")
        constraints = [
            models.UniqueConstraint(
                fields=(
                    "daily_record",
                    "kind",
                    "raw_primary_id",
                    "raw_secondary_id",
                ),
                name="unique_run_daily_metric_dimension",
            )
        ]
        indexes = [
            models.Index(fields=("kind", "raw_primary_id")),
            models.Index(fields=("kind", "raw_secondary_id")),
        ]


class RunStatisticSummary(models.Model):
    class Kind(models.TextChoices):
        WEIGHT = "weight", "Weight"
        DISTANCE = "distance", "Distance travelled"
        DISTANCE_ON_FOOT = "distance_on_foot", "Distance on foot"
        DISTANCE_DRIVER = "distance_driver", "Distance as driver"
        NIMBLE_STANCE = "nimble_stance", "Nimble stance movement"
        ACTIVE_GAMEPLAY = "active_gameplay", "Active gameplay"
        BROKEN_WEAPONS = "broken_weapons", "Broken weapons"
        ANIMAL_SLAUGHTER = "animal_slaughter", "Animals slaughtered"
        ANIMAL_TRAP = "animal_trap", "Animals trapped"
        ANIMAL_BIRTH = "animal_birth", "Animal births"
        ANIMAL_PET = "animal_pet", "Animals petted"
        MILK_COLLECTED = "milk_collected", "Milk collected"
        FLUID_CONSUMED = "fluid_consumed", "Fluid consumed"
        CALORIES_CONSUMED = "calories_consumed", "Calories consumed"
        BUTTER_PRODUCED = "butter_produced", "Butter produced"
        ENTERTAINMENT_LITERATURE = "entertainment_literature", "Leisure reading"
        COOKED_FOOD = "cooked_food", "Cooked food collected"
        FARMING_PLANTED = "farming_planted", "Plots sown"
        FARMING_HARVESTED = "farming_harvested", "Harvest actions"
        FARMING_PRODUCE = "farming_produce", "Harvested produce"
        FISH_CAUGHT = "fish_caught", "Fish caught"
        INJURIES = "injuries", "Injuries"
        ZOMBIE_ASSOCIATED_INJURIES = (
            "zombie_associated_injuries",
            "Zombie-associated injuries",
        )
        GENERATOR_REPAIRS = "generator_repairs", "Generator repairs"

    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="statistic_summaries"
    )
    kind = models.CharField(max_length=40, choices=Kind.choices)
    value = models.FloatField(default=0)
    secondary_value = models.FloatField(null=True, blank=True)
    unit = models.CharField(max_length=32, blank=True)
    partial = models.BooleanField(default=False)
    raw_reference_id = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ("kind",)
        constraints = [
            models.UniqueConstraint(
                fields=("run", "kind"), name="unique_run_statistic_summary"
            )
        ]
        indexes = [models.Index(fields=("kind", "value"))]


class RunStatisticMetric(models.Model):
    class Dimension(models.TextChoices):
        CROP = "crop", "Crop"
        ITEM = "item", "Item"
        ANIMAL = "animal", "Animal"
        TRAP = "trap", "Trap"
        ANIMAL_TRAP = "animal_trap", "Animal and trap"
        FLUID = "fluid", "Fluid"
        INJURY_TYPE = "injury_type", "Injury type"
        BODY_PART = "body_part", "Body part"
        INJURY_PAIR = "injury_pair", "Injury and body part"

    summary = models.ForeignKey(
        RunStatisticSummary, on_delete=models.CASCADE, related_name="metrics"
    )
    dimension = models.CharField(max_length=24, choices=Dimension.choices)
    raw_primary_id = models.CharField(max_length=255)
    raw_secondary_id = models.CharField(max_length=255, blank=True)
    primary_catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="primary_run_statistic_metrics",
    )
    secondary_catalogue_entry = models.ForeignKey(
        "zomboid_catalogue.CatalogueEntry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="secondary_run_statistic_metrics",
    )
    value = models.FloatField(default=0)

    class Meta:
        ordering = ("dimension", "raw_primary_id", "raw_secondary_id")
        constraints = [
            models.UniqueConstraint(
                fields=(
                    "summary",
                    "dimension",
                    "raw_primary_id",
                    "raw_secondary_id",
                ),
                name="unique_run_statistic_metric_dimension",
            )
        ]
        indexes = [
            models.Index(fields=("dimension", "raw_primary_id")),
            models.Index(fields=("dimension", "raw_secondary_id")),
        ]


class LegacyRun(models.Model):
    class Lifecycle(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        DECEASED = "deceased", "Deceased"

    source_key = models.CharField(max_length=64, unique=True)
    identity_removed = models.BooleanField(default=False, editable=False)
    legacy_participant_name = models.CharField(max_length=160, db_index=True)
    normalized_legacy_name = models.CharField(max_length=160, unique=True, editable=False)
    lifecycle = models.CharField(
        max_length=16, choices=Lifecycle.choices, default=Lifecycle.ACTIVE, db_index=True
    )
    character_name = models.CharField(max_length=160, blank=True)
    claimed_participant = models.ForeignKey(
        Participant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="claimed_legacy_runs",
    )
    current_submission = models.ForeignKey(
        "LegacyRunSubmission", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="current_for_runs",
    )
    best_submission = models.ForeignKey(
        "LegacyRunSubmission", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="best_for_runs",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("legacy_participant_name",)
        verbose_name = "Rat Race 1.0 run"
        verbose_name_plural = "Rat Race 1.0 runs"
        constraints = [models.CheckConstraint(
            condition=models.Q(identity_removed=False) | models.Q(claimed_participant__isnull=True),
            name="removed_legacy_identity_has_no_owner",
        )]

    def __str__(self):
        return self.claimed_participant.nickname if self.claimed_participant_id else self.legacy_participant_name


class LegacyRunSubmission(MinimalEvidenceMixin, models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    class Source(models.TextChoices):
        IMPORT_LEADERBOARD = "import_leaderboard", "Imported Rat Race 1.0 Leaderboard"
        IMPORT_HALL_OF_FAME = "import_hall_of_fame", "Imported Rat Race 1.0 Hall of Fame"
        PARTICIPANT = "participant", "Participant submission"

    run = models.ForeignKey(LegacyRun, on_delete=models.CASCADE, related_name="submissions")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RECEIVED)
    source = models.CharField(max_length=24, choices=Source.choices)
    source_rank = models.PositiveIntegerField(null=True, blank=True, db_index=True)
    character_name = models.CharField(max_length=160, blank=True)
    zombie_kills = models.PositiveBigIntegerField(default=0)
    survival_days = models.DecimalField(max_digits=12, decimal_places=5, default=0)
    outposts_cleared = models.PositiveSmallIntegerField(default=0)
    maxed_skills = models.PositiveSmallIntegerField(default=0)
    challenge_progress = models.DecimalField(max_digits=8, decimal_places=5, default=0)
    survival_time_input = models.CharField(max_length=255, blank=True)
    survival_time_full = models.CharField(max_length=32, blank=True)
    reports_death = models.BooleanField(default=False)
    import_review = models.ForeignKey(
        "LegacyDataImport", null=True, blank=True, on_delete=models.PROTECT,
        related_name="created_submissions",
    )
    submitted_by = models.ForeignKey(
        Participant, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="legacy_run_submissions",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        Participant, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="reviewed_legacy_run_submissions",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)
    evidence_provider = models.CharField(max_length=16, blank=True)
    evidence_media_type = models.CharField(max_length=12, blank=True)
    evidence_media_id = models.CharField(max_length=255, blank=True)
    evidence_url = models.URLField(max_length=1000, blank=True)
    evidence_title = models.CharField(max_length=500, blank=True)
    evidence_start_seconds = models.PositiveIntegerField(null=True, blank=True)
    evidence_end_seconds = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "Rat Race 1.0 run submission"
        verbose_name_plural = "Rat Race 1.0 run submissions"
        ordering = ("-submitted_at",)

    def __str__(self):
        return f"{self.run}: {self.get_source_display()}"


class LegacyDataImport(models.Model):
    class Status(models.TextChoices):
        PREVIEW = "preview", "Awaiting confirmation"
        IMPORTED = "imported", "Imported"
        REJECTED = "rejected", "Rejected"
        FAILED = "failed", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PREVIEW)
    leaderboard_filename = models.CharField(max_length=255)
    hall_of_fame_filename = models.CharField(max_length=255)
    leaderboard_sha256 = models.CharField(max_length=64)
    hall_of_fame_sha256 = models.CharField(max_length=64)
    leaderboard_csv = models.TextField()
    hall_of_fame_csv = models.TextField()
    preview = models.JSONField(default=dict)
    uploaded_by = models.ForeignKey(
        Participant, null=True, on_delete=models.SET_NULL, related_name="legacy_data_imports"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    imported_at = models.DateTimeField(null=True, blank=True)
    redacted_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ("-uploaded_at",)
        verbose_name = "Rat Race 1.0 data import"
        verbose_name_plural = "Rat Race 1.0 data imports"

    def __str__(self):
        return f"Rat Race 1.0 import {self.uploaded_at:%Y-%m-%d %H:%M}"


class LegacyRunClaim(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    run = models.ForeignKey(
        LegacyRun, on_delete=models.CASCADE, related_name="claims"
    )
    participant = models.ForeignKey(
        Participant, on_delete=models.CASCADE, related_name="legacy_run_claims"
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    evidence = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        Participant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_legacy_run_claims",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)

    class Meta:
        verbose_name = "Rat Race 1.0 run claim"
        verbose_name_plural = "Rat Race 1.0 run claims"
        ordering = ("-submitted_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("run", "participant"), name="unique_legacy_run_participant_claim"
            )
        ]

    def __str__(self):
        return f"{self.participant.nickname}: {self.run.legacy_participant_name}"


class RunSubmission(MinimalEvidenceMixin, models.Model):
    class ApprovalMethod(models.TextChoices):
        HUMAN = "human", "Moderator approved"
        AUTOMATIC = "automatic", "Auto-Approved"

    class Status(models.TextChoices):
        RECEIVED = "received", "Pending Approval"
        AWAITING_EVIDENCE = "awaiting_evidence", "Awaiting evidence"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    class PreapprovalState(models.TextChoices):
        GREEN = "green", "All checks passed"
        ORANGE = "orange", "Needs attention"
        RED = "red", "Blocking issue"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    run = models.ForeignKey(
        ChallengeRun, on_delete=models.CASCADE, related_name="submissions"
    )
    baseline_submission = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="successor_submissions",
    )
    submitter = models.ForeignKey(
        Participant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="run_submissions",
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.RECEIVED
    )
    checksum = models.CharField(max_length=64, unique=True)
    raw_export = models.TextField()
    export_format = models.PositiveSmallIntegerField()
    generated_at = models.DateTimeField()
    current_kills = models.PositiveBigIntegerField(default=0)
    event_sequence = models.PositiveBigIntegerField(default=0)
    event_hash = models.CharField(max_length=64)
    projection = models.JSONField(default=dict, blank=True)
    reported_lifecycle_status = models.CharField(
        max_length=16, choices=ChallengeRun.Lifecycle.choices,
        default=ChallengeRun.Lifecycle.ACTIVE,
    )
    challenge_mode = models.ForeignKey(
        ChallengeMode,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="submissions",
    )
    challenge_id = models.CharField(max_length=160, blank=True)
    challenge_game_mode = models.CharField(max_length=255, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        Participant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_run_submissions",
    )
    review_note = models.TextField(blank=True)
    evidence_requested_at = models.DateTimeField(null=True, blank=True)
    evidence_requested_by = models.ForeignKey(
        Participant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="evidence_requested_run_submissions",
    )
    evidence_request_note = models.TextField(blank=True)
    preapproval_state = models.CharField(
        max_length=8,
        choices=PreapprovalState.choices,
        default=PreapprovalState.RED,
        editable=False,
    )
    preapproval_findings = models.JSONField(default=list, blank=True, editable=False)
    preapproval_version = models.PositiveSmallIntegerField(default=1, editable=False)
    preapproval_assessed_at = models.DateTimeField(null=True, editable=False)
    evidence_provider = models.CharField(max_length=16, blank=True)
    evidence_media_type = models.CharField(max_length=12, blank=True)
    evidence_media_id = models.CharField(max_length=255, blank=True)
    evidence_url = models.URLField(max_length=1000, blank=True)
    evidence_title = models.CharField(max_length=500, blank=True)
    evidence_start_seconds = models.PositiveIntegerField(null=True, blank=True)
    evidence_end_seconds = models.PositiveIntegerField(null=True, blank=True)
    evidence_clips = models.JSONField(default=list, blank=True)

    approval_method = models.CharField(max_length=12, blank=True, choices=ApprovalMethod.choices, editable=False)
    approval_policy_version = models.PositiveSmallIntegerField(default=0, editable=False)
    routing_reasons = models.JSONField(default=list, blank=True, editable=False)
    evidence_checked_at = models.DateTimeField(null=True, blank=True, editable=False)
    evidence_check = models.JSONField(default=dict, blank=True, editable=False)

    class Meta:
        ordering = ("-submitted_at",)
        verbose_name_plural = "Submission Reviews"

    @property
    def moderator_status(self):
        if self.status == self.Status.APPROVED and self.approval_method == self.ApprovalMethod.AUTOMATIC:
            return "Auto-Approved"
        if self.status == self.Status.RECEIVED:
            return "Pending Approval"
        return self.get_status_display()

    def __str__(self):
        return f"{self.run}: {self.get_status_display()}"

    @property
    def challenge_mode_display(self):
        if self.challenge_mode_id:
            return self.challenge_mode.display_name
        if self.challenge_id:
            return f"{self.challenge_id} (Unmapped)"
        return "Legacy / Unspecified"

    @classmethod
    def moderation_queue_statuses(cls):
        return (cls.Status.RECEIVED, cls.Status.AWAITING_EVIDENCE)


class SubmissionAudit(RunSubmission):
    class Meta:
        proxy = True
        verbose_name = "Submission Audit"
        verbose_name_plural = "Submission Audits"


class SubmissionAuditEntry(models.Model):
    class Outcome(models.TextChoices):
        SELECTED = "selected", "Selected"
        IN_PROGRESS = "in_progress", "In progress"
        PASSED = "passed", "Passed"
        ACTION_REQUIRED = "action_required", "Action required"

    submission = models.ForeignKey(RunSubmission, on_delete=models.CASCADE, related_name="audit_entries")
    reviewer = models.ForeignKey(Participant, null=True, on_delete=models.SET_NULL)
    outcome = models.CharField(max_length=20, choices=Outcome.choices)
    evidence_intervals = models.TextField(blank=True, help_text="Video links and time intervals actually inspected.")
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-pk")


class RunSubmissionEvidenceRevision(MinimalEvidenceMixin, models.Model):
    class Source(models.TextChoices):
        INITIAL = "initial", "Initial submission"
        PARTICIPANT = "participant", "Participant update"

    submission = models.ForeignKey(
        RunSubmission,
        on_delete=models.CASCADE,
        related_name="evidence_revisions",
    )
    source = models.CharField(max_length=16, choices=Source.choices)
    evidence_provider = models.CharField(max_length=16, blank=True)
    evidence_media_type = models.CharField(max_length=12, blank=True)
    evidence_media_id = models.CharField(max_length=255, blank=True)
    evidence_url = models.URLField(max_length=1000, blank=True)
    evidence_title = models.CharField(max_length=500, blank=True)
    evidence_start_seconds = models.PositiveIntegerField(null=True, blank=True)
    evidence_end_seconds = models.PositiveIntegerField(null=True, blank=True)
    evidence_clips = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at", "pk")

    def __str__(self):
        return f"{self.submission}: {self.get_source_display()}"


class VerifiedRunEventBlock(models.Model):
    checksum = models.CharField(max_length=64, db_index=True)
    first_sequence = models.PositiveBigIntegerField()
    last_sequence = models.PositiveBigIntegerField()
    event_count = models.PositiveIntegerField()
    starting_hash = models.CharField(max_length=64)
    last_hash = models.CharField(max_length=64)
    canonical = models.BinaryField()
    events = models.JSONField(default=list)
    verified_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("first_sequence",)
        constraints = [
            models.UniqueConstraint(
                fields=("checksum", "first_sequence", "starting_hash", "last_hash"),
                name="unique_verified_run_event_block",
            )
        ]


class RunSubmissionEventBlock(models.Model):
    submission = models.ForeignKey(
        RunSubmission, on_delete=models.CASCADE, related_name="event_blocks"
    )
    block = models.ForeignKey(
        VerifiedRunEventBlock,
        on_delete=models.PROTECT,
        related_name="submission_uses",
    )
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ("position",)
        constraints = [
            models.UniqueConstraint(
                fields=("submission", "position"),
                name="unique_run_submission_event_block_position",
            )
        ]


class RunSavedView(models.Model):
    owner = models.ForeignKey(Participant, null=True, on_delete=models.SET_NULL, related_name="run_saved_views")
    name = models.CharField(max_length=80)
    shared = models.BooleanField(default=False)
    filters = models.JSONField(default=dict)
    system_key = models.CharField(max_length=30, unique=True, null=True, blank=True)

    class Meta:
        permissions = [("manage_shared_run_views", "Can manage shared Challenge Runs views")]
        ordering = ("pk",)


class RunViewPreference(models.Model):
    user = models.ForeignKey(Participant, on_delete=models.CASCADE)
    view = models.ForeignKey(RunSavedView, on_delete=models.CASCADE)
    hidden = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)
    filters = models.JSONField(default=dict)

    class Meta:
        ordering = ("position", "pk")
        constraints = [models.UniqueConstraint(fields=("user", "view"), name="unique_user_run_view")]


class RunWorkspacePreference(models.Model):
    user = models.OneToOneField(Participant, on_delete=models.CASCADE)
    last_view = models.ForeignKey(RunSavedView, null=True, blank=True, on_delete=models.SET_NULL)


class ParticipantSavedView(models.Model):
    owner = models.ForeignKey(Participant, null=True, on_delete=models.SET_NULL, related_name="participant_saved_views")
    name = models.CharField(max_length=80)
    shared = models.BooleanField(default=False)
    filters = models.JSONField(default=dict)
    system_key = models.CharField(max_length=30, unique=True, null=True, blank=True)

    class Meta:
        permissions = [("manage_shared_participant_views", "Can manage shared Participant views")]
        ordering = ("pk",)


class ParticipantViewPreference(models.Model):
    user = models.ForeignKey(Participant, on_delete=models.CASCADE)
    view = models.ForeignKey(ParticipantSavedView, on_delete=models.CASCADE)
    hidden = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)
    filters = models.JSONField(default=dict)

    class Meta:
        ordering = ("position", "pk")
        constraints = [models.UniqueConstraint(fields=("user", "view"), name="unique_user_participant_view")]


class ParticipantWorkspacePreference(models.Model):
    user = models.OneToOneField(Participant, on_delete=models.CASCADE)
    last_view = models.ForeignKey(ParticipantSavedView, null=True, blank=True, on_delete=models.SET_NULL)


class WorkshopModSavedView(models.Model):
    owner = models.ForeignKey(Participant, null=True, on_delete=models.SET_NULL, related_name="workshop_mod_saved_views")
    name = models.CharField(max_length=80)
    shared = models.BooleanField(default=False)
    filters = models.JSONField(default=dict)
    system_key = models.CharField(max_length=30, unique=True, null=True, blank=True)

    class Meta:
        permissions = [("manage_shared_workshop_mod_views", "Can manage shared Workshop Mod views")]
        ordering = ("pk",)


class WorkshopModViewPreference(models.Model):
    user = models.ForeignKey(Participant, on_delete=models.CASCADE)
    view = models.ForeignKey(WorkshopModSavedView, on_delete=models.CASCADE)
    hidden = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)
    filters = models.JSONField(default=dict)

    class Meta:
        ordering = ("position", "pk")
        constraints = [models.UniqueConstraint(fields=("user", "view"), name="unique_user_workshop_mod_view")]


class WorkshopModWorkspacePreference(models.Model):
    user = models.OneToOneField(Participant, on_delete=models.CASCADE)
    last_view = models.ForeignKey(WorkshopModSavedView, null=True, blank=True, on_delete=models.SET_NULL)


class LegacySavedView(models.Model):
    owner = models.ForeignKey(Participant, null=True, on_delete=models.SET_NULL, related_name="legacy_saved_views")
    name = models.CharField(max_length=80)
    shared = models.BooleanField(default=False)
    filters = models.JSONField(default=dict)
    system_key = models.CharField(max_length=30, unique=True, null=True, blank=True)

    class Meta:
        permissions = [("manage_shared_legacy_views", "Can manage shared Rat Race 1.0 views")]
        ordering = ("pk",)


class LegacyViewPreference(models.Model):
    user = models.ForeignKey(Participant, on_delete=models.CASCADE)
    view = models.ForeignKey(LegacySavedView, on_delete=models.CASCADE)
    hidden = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)
    filters = models.JSONField(default=dict)

    class Meta:
        ordering = ("position", "pk")
        constraints = [models.UniqueConstraint(fields=("user", "view"), name="unique_user_legacy_view")]


class LegacyWorkspacePreference(models.Model):
    user = models.OneToOneField(Participant, on_delete=models.CASCADE)
    last_view = models.ForeignKey(LegacySavedView, null=True, blank=True, on_delete=models.SET_NULL)

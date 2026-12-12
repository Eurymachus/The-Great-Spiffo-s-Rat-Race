from django.db import models

from pages.models import Page, audience_allowed
from pages.ranking_config import default_ranking_config, validate_ranking_config


class RankingTable(models.Model):
    class Board(models.TextChoices):
        RR2_ACTIVE = "current-leaderboard", "Rat Race 2.0 / Leaderboard"
        RR2_HISTORY = "hall-of-fame", "Rat Race 2.0 / Hall of Fame"
        RR1_ACTIVE = "legacy-leaderboard", "Rat Race 1.0 / Leaderboard"
        RR1_HISTORY = "legacy-hall-of-fame", "Rat Race 1.0 / Hall of Fame"

    board = models.CharField(max_length=32, unique=True, choices=Board.choices)
    audience = models.CharField(max_length=16, choices=Page.Audience.choices, default="everyone")
    required_release = models.CharField(max_length=16, blank=True, default="",
                                        choices=[
                                            ("", "Always available"),
                                            ("rr1_submissions", "Rat Race 1.0"),
                                            ("rr2", "Rat Race 2.0"),
                                            ("rules", "Rules"),
                                        ])
    is_visible = models.BooleanField(default=True)
    ranking_config = models.JSONField(default=default_ranking_config)

    class Meta:
        ordering = ("board",)

    def __str__(self):
        return self.get_board_display()

    def clean(self):
        self.ranking_config = validate_ranking_config(self.ranking_config)

    def is_visible_to(self, user):
        return self.is_visible and audience_allowed(user, self.audience, self.required_release)

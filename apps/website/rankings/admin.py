from django import forms
from django.contrib import admin
from django.http import HttpResponse

from pages.ranking_config import (
    DEFAULT_COLUMNS, LIFECYCLE_CHOICES, ORDERING_CHOICES, SELECTION_CHOICES, validate_ranking_config,
)
from .models import RankingTable


def options(values):
    return [(value, value.replace("_", " ").capitalize()) for value in values]


class RankingForm(forms.ModelForm):
    introduction = forms.CharField(required=False, max_length=500, widget=forms.Textarea(attrs={"rows": 3}))
    selection = forms.ChoiceField(choices=options(sorted(SELECTION_CHOICES)))
    ordering = forms.ChoiceField(choices=options(sorted(ORDERING_CHOICES)))
    limit = forms.IntegerField(label="Maximum rows", min_value=1, max_value=500)
    lifecycles = forms.MultipleChoiceField(required=False, choices=options(sorted(LIFECYCLE_CHOICES)),
                                           widget=forms.CheckboxSelectMultiple)
    columns = forms.MultipleChoiceField(choices=options(DEFAULT_COLUMNS), widget=forms.CheckboxSelectMultiple)
    show_build = forms.BooleanField(required=False)
    show_details = forms.BooleanField(required=False)
    game_builds = forms.CharField(required=False, help_text="Comma-separated game builds. Leave blank for all.")
    challenge_builds = forms.CharField(required=False, help_text="Comma-separated challenge builds. Leave blank for all.")

    class Meta:
        model = RankingTable
        fields = ("is_visible", "audience", "required_release")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        config = validate_ranking_config(self.instance.ranking_config)
        for key in self.declared_fields:
            self.initial[key] = ", ".join(config[key]) if key.endswith("_builds") else config[key]
        if not self.instance.board.startswith("legacy-"):
            self.fields["ordering"].choices = options(sorted(ORDERING_CHOICES - {"source_rank"}))
        else:
            for key in ("lifecycles", "game_builds", "challenge_builds", "show_build", "selection"):
                self.fields.pop(key, None)

    def clean(self):
        data = super().clean()
        config = dict(self.instance.ranking_config)
        for key in self.declared_fields:
            if key in data:
                value = data[key]
                if key.endswith("_builds"):
                    value = [item.strip() for item in value.split(",") if item.strip()]
                if key in ("columns", "lifecycles"):
                    previous = config.get(key, [])
                    value = [v for v in previous if v in value] + [v for v in value if v not in previous]
                config[key] = value
        self.instance.ranking_config = validate_ranking_config(config)
        return data


@admin.register(RankingTable)
class RankingAdmin(admin.ModelAdmin):
    form = RankingForm
    change_list_template = "admin/rankings/rankingtable/change_list.html"

    def render_change_form(self, request, context, **kwargs):
        response = super().render_change_form(request, context, **kwargs)
        if request.headers.get("X-Ranking-Dialog") == "1":
            response.template_name = "admin/rankings/rankingtable/editor.html"
        return response

    def response_change(self, request, obj):
        if request.headers.get("X-Ranking-Dialog") == "1":
            self.message_user(request, f"Saved {obj}.")
            return HttpResponse(status=204)
        return super().response_change(request, obj)

    list_display = ("board", "is_visible", "audience", "required_release")
    readonly_fields = ("board",)
    actions = None

    def get_fieldsets(self, request, obj=None):
        legacy = obj and obj.board.startswith("legacy-")
        return (
            ("Table", {"fields": ("board", "introduction")}),
            ("Results", {"fields": ("ordering", "limit") if legacy else (
                "selection", "ordering", "limit", "lifecycles", "game_builds", "challenge_builds",
            )}),
            ("Display", {"fields": ("columns", "show_details") if legacy else (
                "columns", "show_build", "show_details",
            )}),
            ("Access", {
                "description": "Hiding this tab leaves the other tab available. Site release controls still apply.",
                "fields": ("is_visible", "audience", "required_release"),
            }),
        )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

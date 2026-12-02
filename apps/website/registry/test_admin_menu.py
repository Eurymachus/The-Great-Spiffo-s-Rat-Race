from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import Participant


class AdminMenuTests(TestCase):
    def menu(self, response):
        self.assertEqual(response.status_code, 200)
        return {section["title"]: section for section in response.context["admin_menu"]}

    def test_superuser_menu_order_and_active_section(self):
        owner = Participant.objects.create_superuser("menu-owner@example.test", "Menu owner")
        self.client.force_login(owner)
        path = reverse("admin:operations_referencesource_changelist")
        response = self.client.get(path)
        menu = self.menu(response)
        self.assertEqual(list(menu), [
            "Rat Race 2.0", "Rat Race 1.0", "Community", "Rules and mods",
            "Game data", "Website content", "Settings and operations",
        ])
        self.assertEqual(
            [group["title"] for group in menu["Game data"]["groups"]],
            ["Catalogue", "Map data", "Imports and updates"],
        )
        self.assertEqual(
            [[item["title"] for item in group["items"]] for group in menu["Game data"]["groups"]],
            [
                ["Catalogue entries", "Items", "Animals", "Fluids", "Deliverables", "Skills",
                 "Traits", "Occupations", "Display categories", "Aliases", "Assets"],
                ["Map buildings", "Map versions"],
                ["Project Zomboid reference source", "Catalogue import reviews",
                 "Reference update jobs", "Artwork sync jobs"],
            ],
        )
        for section, expected in {
            "Website content": ["Pages", "Navigation", "Images", "Branding", "Themes", "Code-managed pages"],
            "Settings and operations": [
                "Release controls", "Website settings", "Integrations", "Roles and permissions",
                "Daily leaderboard schedule", "Daily leaderboard jobs", "Run data danger zone",
            ],
        }.items():
            self.assertEqual([item["title"] for item in menu[section]["groups"][0]["items"]], expected)
        self.assertEqual([name for name, section in menu.items() if section["current"]], ["Game data"])
        self.assertContains(response, 'data-menu-section="catalogue" data-menu-current open')
        self.assertContains(response, 'data-menu-dropdown="catalogue" data-menu-current')
        self.assertContains(response, f'href="{path}" aria-current="page"', count=2)

    def test_permissions_hide_empty_groups_and_sections(self):
        staff = Participant.objects.create_user("menu-staff@example.test", "Menu staff", is_staff=True)
        staff.user_permissions.add(Permission.objects.get(
            content_type__app_label="zomboid_catalogue", codename="view_maplocationversion",
        ))
        self.client.force_login(staff)
        path = reverse("admin:zomboid_catalogue_maplocationversion_changelist")
        response = self.client.get(reverse("admin:index"))
        menu = self.menu(response)
        self.assertEqual(list(menu), ["Game data"])
        groups = menu["Game data"]["groups"]
        self.assertEqual([group["title"] for group in groups], ["Map data"])
        self.assertEqual([(item["title"], item["url"]) for item in groups[0]["items"]], [("Map versions", path)])
        self.assertContains(response, 'aria-label="Map data"', count=2)
        self.assertNotContains(response, "Imports and updates")
        self.assertEqual(self.client.get(path).status_code, 200)

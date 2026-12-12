"""Convert the original menu layout in databases and older presentation packages."""


def upgrade_navigation(items, pages):
    roots = items.filter(parent_id=None)
    home = pages.filter(slug="home").first()
    if home and not roots.filter(page=home).exists():
        from django.db.models import F
        roots.update(position=F("position") + 1)
        items.create(label="Home", page=home, position=0)

    groups = roots.filter(page=None, code_page=None, target="")
    rankings = groups.filter(label="Rankings").first()
    if rankings and not items.filter(parent=rankings, target="heading").exists():
        for child in items.filter(parent=rankings):
            if child.page_id and child.page.public_path in ("leaderboard", "halloffame", "hall-of-fame"):
                if not items.filter(parent=child).exists():
                    child.delete()
            elif child.label == "Rat Race 1.0" and not child.page_id and not child.code_page_id:
                for link in items.filter(parent=child, page__public_path__in=("legacyleaderboard", "legacyhalloffame")):
                    if not items.filter(parent=link).exists():
                        link.delete()
                if not items.filter(parent=child).exists():
                    child.delete()
        for position, edition, modes in (
            (0, "2", ("Standard", "CDDA", "Sprinters")),
            (10, "1", ("Standard",)),
        ):
            heading = items.create(parent=rankings, label=f"Rat Race {edition}.0", target="heading", position=position)
            for index, mode in enumerate(modes):
                items.create(parent=heading, label=mode, target=f"rr{edition}/{mode.lower()}", position=index * 10)

    challenge = groups.filter(label="Challenge").first()
    if challenge and not items.filter(parent=challenge, target="heading").exists():
        links = list(items.filter(parent=challenge, page__public_path__in=("rules", "exploits")))
        heading = items.create(parent=challenge, label="Rat Race 2.0", target="heading", position=0)
        for link in links:
            if not items.filter(parent=link).exists():
                items.filter(pk=link.pk).update(parent=heading)
        legacy = items.create(parent=challenge, label="Rat Race 1.0", target="heading", position=10)
        items.create(parent=legacy, label="Discord", target="external", external_url="https://discord.gg/fajxj54RxB")

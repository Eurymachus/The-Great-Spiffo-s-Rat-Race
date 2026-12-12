"""Extract the four original tables from databases and older presentation packages."""

PATHS = {
    "current-leaderboard": ("leaderboard",),
    "hall-of-fame": ("halloffame", "hall-of-fame"),
    "legacy-leaderboard": ("legacyleaderboard",),
    "legacy-hall-of-fame": ("legacyhalloffame",),
}


def merge_audiences(audience, table_audience, is_visible):
    """Keep the intersection of the two former visibility rules."""
    if audience == "everyone":
        return table_audience, is_visible
    if table_audience in ("everyone", audience) or (audience == "staff" and table_audience == "signed_in"):
        return audience, is_visible
    # No visitor can satisfy two mutually exclusive restrictions.
    return audience, False


def migrate_tables(pages, tables, *, single_audience=False):
    for page in pages.filter(slug__in=PATHS):
        sections = list(page.sections.all())
        blocks = list(sections[0].blocks.all()) if len(sections) == 1 else []
        if (page.public_path not in PATHS[page.slug] or len(blocks) != 1
                or blocks[0].block_type != "ranking_table" or page.navigation_items.exists()):
            raise ValueError(f"Review unexpected content or navigation references on {page.slug} before migration.")
        block = blocks[0]
        visible = sections[0].is_visible and block.is_visible
        audience = page.audience
        if single_audience:
            audience, visible = merge_audiences(audience, block.audience, visible)
        tables.create(
            board=page.slug, audience=audience, is_visible=visible,
            **({} if single_audience else {"table_audience": block.audience}),
            required_release=page.required_release,
            ranking_config=block.ranking_config,
        )
        page.delete()

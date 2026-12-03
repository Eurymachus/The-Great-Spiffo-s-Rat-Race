from administration.provider_credentials import get_provider_credentials, ProviderConfigurationError
import json
import re
from html import unescape
from django.utils.html import strip_tags
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


STEAM_WORKSHOP_DETAILS_URL = (
    "https://api.steampowered.com/ISteamRemoteStorage/"
    "GetPublishedFileDetails/v1/"
)
PROJECT_ZOMBOID_APP_ID = 108600
STEAM_WORKSHOP_QUERY_URL = (
    "https://api.steampowered.com/IPublishedFileService/QueryFiles/v1/"
)


class SteamWorkshopError(Exception):
    pass


MOD_ID_PATTERN = re.compile(r"(?=.{1,128}\Z)[A-Za-z0-9_][A-Za-z0-9_.+\-]*(?: [A-Za-z0-9_.+\-]+)*")
WORKSHOP_ID_PATTERN = re.compile(r"[0-9]{6,20}")


def declared_mod_ids(description, workshop_id):
    """Read the final declaration block. Examples in description prose are ignored."""
    text = re.sub(r"(?i)<br\s*/?>|</(?:p|div|li)>|\[br\s*/?\]|\[/(?:p|list|h[1-6])\]", "\n", unescape(description))
    text = strip_tags(text)
    text = re.sub(r"(?i)\[/?(?:b|i|u|s|p|list|h[1-6]|code|quote)(?:=[^\]\n]*)?\]|\[\*\]", "", text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    declarations = []
    while lines:
        match = re.fullmatch(r"(Workshop ID|Mod IDs?|Map Folders?)\s*:\s*(.*)", lines[-1], re.I)
        if not match:
            break
        declarations.append((match[1].casefold(), match[2]))
        lines.pop()
    ids = []
    workshop_ids = []
    for label, value in reversed(declarations):
        if label == "workshop id":
            workshop_ids.append(value)
        elif label.startswith("mod id"):
            ids.extend(part.strip() for part in value.split(","))
    if workshop_ids and set(workshop_ids) != {str(workshop_id)}:
        raise SteamWorkshopError("The Workshop ID in the description footer conflicts with this item. Ask the uploader to correct it and search again.")
    if not ids:
        raise SteamWorkshopError("No Mod ID was found in the Steam description footer. Ask the uploader to add a Mod ID declaration, then search again.")
    if len(ids) > 50 or not all(MOD_ID_PATTERN.fullmatch(value) for value in ids):
        raise SteamWorkshopError("The Steam description footer has invalid Mod ID declarations. Ask the uploader to list the exact IDs and search again.")
    return list(dict.fromkeys(ids))


def fetch_workshop_details(workshop_ids):
    body = urlencode({
        "itemcount": len(workshop_ids),
        **{f"publishedfileids[{index}]": value for index, value in enumerate(workshop_ids)},
    }).encode("ascii")
    request = Request(
        STEAM_WORKSHOP_DETAILS_URL,
        data=body,
        headers={"User-Agent": "TGSRR-Website/1.0"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise SteamWorkshopError(
            "Steam could not validate that Workshop item. Please try again later."
        ) from exc

    response = payload.get("response") if isinstance(payload, dict) else None
    details = response.get("publishedfiledetails") if isinstance(response, dict) else None
    if not isinstance(details, list):
        raise SteamWorkshopError("Steam returned unusable Workshop details. Please try again later.")
    return details


def plain_workshop_description(description):
    text = re.sub(r"(?i)<br\s*/?>|</(?:p|div|li|h[1-6])>", "\n", unescape(description))
    text = strip_tags(text)
    text = re.sub(r"\[/?(?:[a-z][a-z0-9]*|\*)(?:=[^\]\n]*)?\]", " ", text, flags=re.I)
    text = re.split(r"(?im)^\s*(?:Workshop ID|Mod IDs?):", text, maxsplit=1)[0]
    return " ".join(text.split())[:400]


def workshop_catalogue_metadata(item):
    tags = item.get("tags")
    updates = {}
    if isinstance(tags, list):
        categories = {}
        for entry in tags:
            tag = str(entry.get("tag") or "").strip() if isinstance(entry, dict) else ""
            if tag and len(tag) <= 80 and not re.fullmatch(r"(?:build\s*)?b?\d+(?:[.xX]\d*)*", tag, re.I):
                categories.setdefault(tag.casefold(), tag)
        updates["steam_categories"] = sorted(categories.values(), key=str.casefold)
    subscribers = item.get("subscriptions")
    if isinstance(subscribers, int) and not isinstance(subscribers, bool) and 0 <= subscribers < 2**63:
        updates["steam_subscribers"] = subscribers
    if isinstance(item.get("description"), str):
        updates["steam_description"] = plain_workshop_description(item["description"])
    return updates


def fetch_project_zomboid_workshop_item(workshop_id):
    details = fetch_workshop_details([workshop_id])
    item = details[0] if details else {}
    if not isinstance(item, dict) or str(item.get("publishedfileid", "")) != str(workshop_id) or item.get("result") != 1:
        raise SteamWorkshopError("That Steam Workshop item could not be found.")
    if str(item.get("consumer_app_id")) != str(PROJECT_ZOMBOID_APP_ID):
        raise SteamWorkshopError("That Workshop item is not for Project Zomboid.")
    if item.get("file_type", item.get("filetype", 0)) not in (0, "0"):
        raise SteamWorkshopError("Select an individual Project Zomboid mod, rather than a collection.")
    details = {
        "workshop_id": str(workshop_id),
        "title": str(item.get("title") or f"Workshop item {workshop_id}")[:255],
        "steam_url": (
            "https://steamcommunity.com/sharedfiles/filedetails/"
            f"?id={workshop_id}"
        ),
        "preview_url": str(item.get("preview_url") or "")[:1000],
        "creator_steam_id": str(item.get("creator") or "")[:32],
    }
    try:
        details["mod_ids"] = declared_mod_ids(str(item.get("description") or ""), workshop_id)
    except SteamWorkshopError as exc:
        details.update(mod_ids=[], declaration_error=str(exc))
    return details


def search_project_zomboid_workshop_items(search_text, *, limit=8):
    try:
        api_key = get_provider_credentials('steam').client_secret
    except ProviderConfigurationError:
        api_key = ''
    if not api_key:
        raise SteamWorkshopError(
            "Workshop name search is temporarily unavailable. Paste a Workshop ID or URL instead."
        )
    query = urlencode(
        {
            "key": api_key,
            "query_type": "12",
            "page": "1",
            "cursor": "*",
            "numperpage": str(limit),
            "creator_appid": str(PROJECT_ZOMBOID_APP_ID),
            "appid": str(PROJECT_ZOMBOID_APP_ID),
            "search_text": str(search_text),
            "filetype": "0",
            "return_short_description": "true",
            "return_previews": "true",
        }
    )
    request = Request(
        f"{STEAM_WORKSHOP_QUERY_URL}?{query}",
        headers={"User-Agent": "TGSRR-Website/1.0"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=10) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise SteamWorkshopError(
            "Steam could not search the Workshop. Please try again later."
        ) from exc

    results = []
    for item in payload.get("response", {}).get("publishedfiledetails", []):
        workshop_id = str(item.get("publishedfileid") or "")
        if (
            not workshop_id.isdigit()
            or int(item.get("consumer_appid") or 0) != PROJECT_ZOMBOID_APP_ID
        ):
            continue
        results.append(
            {
                "workshop_id": workshop_id,
                "title": str(item.get("title") or f"Workshop item {workshop_id}")[:255],
                "steam_url": (
                    "https://steamcommunity.com/sharedfiles/filedetails/"
                    f"?id={workshop_id}"
                ),
                "preview_url": str(item.get("preview_url") or "")[:1000],
                "creator_steam_id": str(item.get("creator") or "")[:32],
            }
        )
    return results

"""Minimal submitted references, independent of the media picker cache."""
import re
from urllib.parse import parse_qs, urlsplit


def youtube_id(url):
    try:
        parts = urlsplit(url or "")
        if parts.scheme != "https" or parts.username or parts.password or parts.port not in (None, 443):
            return ""
        host = (parts.hostname or "").lower()
        value = ""
        if host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
            if parts.path == "/watch":
                values = parse_qs(parts.query).get("v", [])
                value = values[0] if len(values) == 1 else ""
            elif parts.path.startswith("/live/"):
                value = parts.path[6:].strip("/")
        elif host == "youtu.be":
            value = parts.path.strip("/")
        return value if re.fullmatch(r"[A-Za-z0-9_-]{11}", value) else ""
    except ValueError:
        return ""


def youtube_url_times(url):
    query = parse_qs(urlsplit(url or "").query)
    result = {}
    for field, keys in (("start_seconds", ("t", "start")), ("end_seconds", ("end",))):
        value = next((query[key][0] for key in keys if query.get(key)), "")
        if value.isdigit():
            result[field] = int(value)
        elif re.fullmatch(r"(?=.+)(?:[0-9]+h)?(?:[0-9]+m)?(?:[0-9]+s)?", value):
            result[field] = sum(int(number) * {"h": 3600, "m": 60, "s": 1}[unit]
                                for number, unit in re.findall(r"([0-9]+)([hms])", value))
    return result


def youtube_url(media_id):
    return f"https://www.youtube.com/watch?v={media_id}"


def minimal_clips(clips):
    result = []
    for original in clips:
        item = dict(original)
        media_id = item.get("media_id") if item.get("provider") == "youtube" else ""
        media_id = media_id or youtube_id(item.get("url"))
        if media_id:
            times = youtube_url_times(item.get("url", ""))
            item = {key: item[key] for key in ("kind", "start_seconds", "end_seconds", "notes") if key in item}
            for key, value in times.items():
                item.setdefault(key, value)
            item.update(provider="youtube", media_id=media_id)
        result.append(item)
    return result


def presented_clips(clips):
    return [dict(item, url=youtube_url(item["media_id"]))
            if item.get("provider") == "youtube" and item.get("media_id") else dict(item)
            for item in clips]


class MinimalEvidenceMixin:
    @property
    def resolved_evidence_url(self):
        if self.evidence_provider == "youtube" and self.evidence_media_id:
            return youtube_url(self.evidence_media_id)
        return self.evidence_url

    @property
    def resolved_evidence_clips(self):
        return presented_clips(self.evidence_clips)

    def normalize_evidence(self):
        media_id = self.evidence_media_id if self.evidence_provider == "youtube" else ""
        media_id = media_id or youtube_id(self.evidence_url)
        changed = set()
        if media_id:
            values = dict(evidence_provider="youtube", evidence_media_type="video",
                          evidence_media_id=media_id, evidence_url="", evidence_title="")
            for key, value in youtube_url_times(self.evidence_url).items():
                field = "evidence_" + key
                if getattr(self, field) is None:
                    values[field] = value
            for field, value in values.items():
                if getattr(self, field) != value:
                    setattr(self, field, value)
                    changed.add(field)
        if hasattr(self, "evidence_clips"):
            clips = minimal_clips(self.evidence_clips)
            if clips != self.evidence_clips:
                self.evidence_clips = clips
                changed.add("evidence_clips")
        return changed

    def save(self, *args, **kwargs):
        changed = self.normalize_evidence()
        if kwargs.get("update_fields"):
            kwargs["update_fields"] = set(kwargs["update_fields"]) | changed
        return super().save(*args, **kwargs)

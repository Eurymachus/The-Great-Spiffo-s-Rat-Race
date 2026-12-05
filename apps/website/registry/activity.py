"""Record meaningful browser activity without a request history."""

import logging
from datetime import timedelta

from django.db import DatabaseError
from django.db.models import Q
from django.utils import timezone

from .models import Participant


ACTIVE_WINDOW = timedelta(minutes=5)
UPDATE_INTERVAL = timedelta(minutes=1)
logger = logging.getLogger(__name__)


class ParticipantActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        match = getattr(request, "resolver_match", None)
        if (
            request.method == "GET"
            and match and match.namespace == "registry"
            and request.headers.get("Sec-Fetch-Mode") == "navigate"
            and request.headers.get("Sec-Fetch-Dest") == "document"
            and not any("prefetch" in request.headers.get(name, "").lower() for name in ("Purpose", "Sec-Purpose"))
            and response.status_code == 200
            and not response.streaming
            and response.headers.get("Content-Type", "").startswith("text/html")
            and request.user.is_authenticated
        ):
            now = timezone.now()
            cutoff = now - UPDATE_INTERVAL
            last = request.user.last_page_activity_at
            if last is None or last <= cutoff:
                try:
                    Participant.objects.filter(pk=request.user.pk).filter(
                        Q(last_page_activity_at__isnull=True) | Q(last_page_activity_at__lte=cutoff),
                    ).update(last_page_activity_at=now)
                except DatabaseError:
                    logger.warning("Could not update participant page activity.", exc_info=True)
        return response

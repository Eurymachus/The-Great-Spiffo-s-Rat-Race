"""Authenticated Cloudflare ingress for request-scoped release previews."""

from ipaddress import IPv6Address, ip_address
from secrets import compare_digest

from django.conf import settings
from django.core.exceptions import ValidationError


def public_address(value):
    if not value or "%" in value:
        return None
    try:
        address = ip_address(value)
    except ValueError:
        return None
    if isinstance(address, IPv6Address) and address.ipv4_mapped:
        address = address.ipv4_mapped
    if not address.is_global or address.is_multicast:
        return None
    return str(address)


def normalize_addresses(value):
    addresses = {}
    for number, line in enumerate(value.splitlines(), 1):
        if not line.strip():
            continue
        address = public_address(line.strip())
        if address is None:
            raise ValidationError(f"Line {number} must contain one public IPv4 or IPv6 address.")
        addresses[address] = None
    return "\n".join(addresses)


def trusted_preview_address(request):
    expected = settings.IP_PREVIEW_EDGE_TOKEN
    supplied = request.headers.get("X-RatRace-Preview-Ingress", "")
    if (
        not settings.TRUST_CLOUDFLARE_CONNECTING_IP
        or len(expected) != 64
        or any(char not in "0123456789abcdef" for char in expected)
        or not compare_digest(supplied.encode(), expected.encode())
    ):
        return None
    return public_address(request.headers.get("CF-Connecting-IP", "").strip())

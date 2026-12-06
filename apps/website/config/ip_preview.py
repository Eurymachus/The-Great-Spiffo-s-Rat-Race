"""Authenticated Cloudflare ingress for request-scoped release previews."""

from ipaddress import IPv6Address, IPv6Network, ip_address, ip_network
from secrets import compare_digest

from django.conf import settings
from django.core.exceptions import ValidationError


GLOBAL_IPV6_UNICAST = IPv6Network("2000::/3")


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


def public_preview_network(value):
    if not value.endswith("/64") or "%" in value:
        return None
    try:
        network = ip_network(value, strict=True)
    except ValueError:
        return None
    if not (
        isinstance(network, IPv6Network)
        and network.subnet_of(GLOBAL_IPV6_UNICAST)
        and network.network_address.is_global
        and network.broadcast_address.is_global
    ):
        return None
    return network


def matches_preview_address(address, entries):
    for entry in entries.splitlines():
        if address == entry:
            return True
        if ":" in address and "/" in entry:
            network = public_preview_network(entry)
            if network is not None and IPv6Address(address) in network:
                return True
    return False


def normalize_addresses(value):
    addresses = {}
    for number, line in enumerate(value.splitlines(), 1):
        if not line.strip():
            continue
        entry = line.strip()
        network = public_preview_network(entry)
        address = str(network) if network is not None else public_address(entry)
        if address is None:
            raise ValidationError(
                f"Line {number} must contain a public IPv4 or IPv6 address "
                "or a public IPv6 /64 network with no host bits."
            )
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

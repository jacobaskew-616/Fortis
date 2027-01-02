"""Extract candidate indicators from text without contacting any websites."""

import ipaddress
import re
from urllib.parse import urlsplit


URL_PATTERN = re.compile(r"""(?<![\w@])https?://[^\s<>"']+""", re.IGNORECASE)
DOMAIN_BODY = (
    r"(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+"
    r"[a-zA-Z]{2,63}"
)
DOMAIN_PATTERN = re.compile(r"(?<![\w.@-])" + DOMAIN_BODY + r"(?![\w-]|\.\w)")
IPV4_PATTERN = re.compile(r"(?<![\w.@-])(?:\d{1,3}\.){3}\d{1,3}(?![\w-]|\.\w)")
SHA256_PATTERN = re.compile(r"(?<!\w)[0-9a-fA-F]{64}(?!\w)")


def _clean_url(value):
    value = value.rstrip(".,;!")
    for opening, closing in [("(", ")"), ("[", "]"), ("{", "}")]:
        while value.endswith(closing) and value.count(closing) > value.count(opening):
            value = value[:-1].rstrip(".,;!")
    return value


def _valid_host(host):
    if not host:
        return False
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return len(host) <= 253 and re.fullmatch(DOMAIN_BODY, host) is not None


def _valid_url(value):
    try:
        parsed = urlsplit(value)
        if parsed.port is not None and parsed.port == 0:
            return False
        return _valid_host(parsed.hostname)
    except ValueError:
        return False


def extract_indicators(text):
    """Return candidates in source order, once per type/value on each line.

    URL contents are not separately counted as domains, IPs or hashes.
    Repeated values on different lines retain their separate references.
    """
    results = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        candidates = []
        url_matches = list(URL_PATTERN.finditer(line))

        for match in url_matches:
            value = _clean_url(match.group())
            if _valid_url(value):
                candidates.append((match.start(), "url", value))

        patterns = [
            ("ipv4", IPV4_PATTERN),
            ("domain", DOMAIN_PATTERN),
            ("sha256", SHA256_PATTERN),
        ]
        for kind, pattern in patterns:
            for match in pattern.finditer(line):
                if any(url.start() <= match.start() < url.end() for url in url_matches):
                    continue
                value = match.group()
                if kind == "ipv4":
                    try:
                        ipaddress.IPv4Address(value)
                    except ValueError:
                        continue
                if kind == "domain" and len(value) > 253:
                    continue
                candidates.append((match.start(), kind, value))

        seen = set()
        for position, kind, value in sorted(candidates):
            key = (kind, value if kind == "url" else value.lower())
            if key in seen:
                continue
            seen.add(key)
            results.append({"type": kind, "value": value, "line": line_number})

    return results


def extract_ipv4(text):
    return [item for item in extract_indicators(text) if item["type"] == "ipv4"]


def extract_sha256(text):
    return [item for item in extract_indicators(text) if item["type"] == "sha256"]


def extract_urls(text):
    return [item for item in extract_indicators(text) if item["type"] == "url"]


def extract_domains(text):
    return [item for item in extract_indicators(text) if item["type"] == "domain"]

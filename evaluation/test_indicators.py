import json
from pathlib import Path

import pytest

from core.indicators import (
    extract_domains,
    extract_indicators,
    extract_ipv4,
    extract_sha256,
    extract_urls,
)


def test_complete_incident_note():
    folder = Path(__file__).parent
    text = (folder / "incident-note.txt").read_text(encoding="utf-8")
    answers = json.loads(
        (folder / "incident_expected.json").read_text(encoding="utf-8")
    )
    assert extract_indicators(text) == answers["expected_indicators"]


@pytest.mark.parametrize("text", [
    "999.999.1.1", "198.51.100.42.5", "host198.51.100.42",
    "198.51.100.42.example", "-198.51.100.42",
])
def test_invalid_or_embedded_ipv4(text):
    assert extract_ipv4(text) == []


def test_ipv4_sentence_and_line():
    assert extract_ipv4("Record:\nConnection to 198.51.100.42.") == [
        {"type": "ipv4", "value": "198.51.100.42", "line": 2}
    ]


def test_uppercase_sha256():
    value = "ABCDEF0123456789" * 4
    assert extract_sha256(f"Fingerprint: {value}.") == [
        {"type": "sha256", "value": value, "line": 1}
    ]


@pytest.mark.parametrize("value", [
    "a" * 63, "a" * 65, "g" * 64, "prefix" + "a" * 64,
])
def test_invalid_sha256(value):
    assert extract_sha256(value) == []


@pytest.mark.parametrize("text, value", [
    ("See (https://updates-check.example/download).",
     "https://updates-check.example/download"),
    ("See https://updates-check.example/page_(one).",
     "https://updates-check.example/page_(one)"),
    ("http://198.51.100.42:8080/status",
     "http://198.51.100.42:8080/status"),
])
def test_urls(text, value):
    assert extract_urls(text) == [{"type": "url", "value": value, "line": 1}]


@pytest.mark.parametrize("text", [
    "https://", "https://999.999.1.1/path", "https://-bad.example/path",
    "https://updates-check.example:99999/path",
    "https://updates-check.example:wrong/path",
    "ftp://updates-check.example/file",
])
def test_invalid_or_unsupported_urls(text):
    assert extract_urls(text) == []


def test_domain_punctuation():
    assert extract_domains("Queried (updates-check.example).") == [
        {"type": "domain", "value": "updates-check.example", "line": 1}
    ]


@pytest.mark.parametrize("text", [
    "-bad.example", "bad-.example", "bad..example", "999.999.1.1",
])
def test_invalid_domains(text):
    assert extract_domains(text) == []


@pytest.mark.parametrize("url", [
    "https://cdn-check.example/download",
    "http://198.51.100.42/status",
    "https://cdn-check.example/" + "a" * 64,
])
def test_url_contents_are_not_counted_twice(url):
    assert extract_indicators(url) == [
        {"type": "url", "value": url, "line": 1}
    ]


def test_repeated_values_keep_distinct_lines():
    text = "10.20.4.17 10.20.4.17\n10.20.4.17"
    assert extract_indicators(text) == [
        {"type": "ipv4", "value": "10.20.4.17", "line": 1},
        {"type": "ipv4", "value": "10.20.4.17", "line": 2},
    ]


def test_no_indicators():
    assert extract_indicators("No network evidence is available.") == []
    assert extract_indicators("") == []

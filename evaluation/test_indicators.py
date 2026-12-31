import json
from pathlib import Path

from core.indicators import extract_ipv4


def test_incident_note():
    folder = Path(__file__).parent
    text = (folder / "incident-note.txt").read_text(encoding="utf-8")
    answers = json.loads(
        (folder / "incident_expected.json").read_text(encoding="utf-8")
    )
    expected = [
        item for item in answers["expected_indicators"]
        if item["type"] == "ipv4"
    ]

    assert extract_ipv4(text) == expected


def test_sentence_full_stop():
    assert extract_ipv4("Connection to 198.51.100.42.") == [
        {"type": "ipv4", "value": "198.51.100.42", "line": 1}
    ]


def test_invalid_or_embedded_addresses():
    text = "999.999.1.1 198.51.100.42.5 host198.51.100.42 198.51.100.42.example"
    assert extract_ipv4(text) == []
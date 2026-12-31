import ipaddress
import re


def extract_ipv4(text):
    results = []
    pattern = r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?!\w|\.\w)"

    for line_number, line in enumerate(text.splitlines(), start=1):
        for match in re.finditer(pattern, line):
            value = match.group()

            try:
                ipaddress.IPv4Address(value)
            except ValueError:
                continue

            results.append({
                "type": "ipv4",
                "value": value,
                "line": line_number,
            })

    return results
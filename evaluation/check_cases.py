import json
from pathlib import Path

repo_root = Path(__file__).resolve().parents[1]
cases_path = Path(__file__).with_name("cases.json")
data = json.loads(cases_path.read_text(encoding="utf-8"))

for case in data["cases"]:
    source = repo_root / case["source_file"]
    print(f'{case["id"]}: source exists = {source.is_file()}')
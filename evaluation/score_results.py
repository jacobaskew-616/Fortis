import json
from pathlib import Path

evaluation_dir = Path(__file__).parent

def load_json(filename):
    path = evaluation_dir / filename
    return json.loads(path.read_text(encoding="utf-8"))

cases = {case["id"]: case for case in load_json("cases.json")["cases"]}
results = load_json("baseline_results.json")["results"]

correct_facts = 0
possible_facts = 0
correct_formats = 0

for result in results:
    case_id = result["case_id"]
    expected = cases[case_id]["expected_fields"]
    marked_correct = result["correct_fields"]

    if not set(marked_correct).issubset(expected):
        raise ValueError(f"Unknown field marked correct in {case_id}")

    correct_facts += len(marked_correct)
    possible_facts += len(expected)
    correct_formats += result["format_ok"]

print(f"Required facts: {correct_facts}/{possible_facts}")
print(f"Requested format: {correct_formats}/{len(results)}")
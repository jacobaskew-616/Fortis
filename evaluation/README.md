# Evaluation

The baseline uses the unmodified Fortis application with the Qwen3.5 2B model and General role. Each scored question was asked in a fresh engagement containing only the source file named in `cases.json`.

`cases.json` records the questions and expected values. `baseline_results.json` records a manual review of Fortis’s saved answers. Run `score_results.py` to total that review:

```powershell
.\.venv\Scripts\python.exe .\evaluation\score_results.py
```

The three scored cases returned 9 of 9 required facts but followed 0 of 3 requested answer formats. These totals cover the IAM, policy, and code questions. The firewall and mixed-file observations are supporting evidence and are not included in these totals.

The script does not judge Fortis’s answers automatically. The saved responses and source files must be checked when reviewing or changing a score.
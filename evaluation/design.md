# Proposed SOC enhancement

**User and task:** A first-line SOC analyst reviews an uploaded incident note and prepares a short handover for a senior analyst.

**Observed problem:** In three baseline questions, Fortis returned all required facts but did not follow any of the requested short answer formats. Some additional claims were inaccurate or unrelated.

**Improvement:** Extract candidate IP addresses, domains, URLs and SHA-256 hashes from an uploaded text note. Show each candidate with its source line. Provide a concise handover that separates evidence, unknowns and suggested checks.

**Limits:** An extracted value is a candidate indicator, not a malware verdict. The feature will not contact external services or inspect a live network.

**Evaluation:** Use an original fictional incident note with a reviewed list of expected indicators. Measure extraction precision and recall. Repeat the existing short-answer questions to check whether the handover work affects ordinary chat.
# Analyst draft verification

The first unrestricted Qwen draft for student-b asserted a recent reset. The input explicitly says Recent reset in sample: False. Disposition: reject. The raw generated text is preserved in unconstrained-draft.json.

In the released Windows path, Qwen selects a permitted interpretation derived from the alert context. The program checks exact membership and appends the interpretation to the recorded evidence. The verified rerun in live-draft.json preserves the failure count and time range, treats T1110 as a possibility, and recommends checking sign-in history. Human review is still required. The selection constraint reduces expressiveness and cannot fix an incorrect upstream rule or fabricated input.

## Device report verification
The updated local model selects four report sections within the evidence-specific grammar. Code preserves observed evidence, labels the report source and reserves a final section for the analyst. The dataset sample in live-draft.json is reproducible with the bundled model. The device checks use controlled socket-table inputs for ranking, snapshot selection and reviewed export. The KDD comparison does not measure live rule precision or recall. No actual device addresses or captured socket tables are included in the submission.


## Scope and review controls
Checks use synthetic accounts and historic benchmark records. Device rules use controlled socket-table fixtures for verification. Network monitoring is optional and reads the local Windows TCP table. Short-lived connections can fall between samples. Generic flow alerts lack enough context to identify malware beaconing or prove a distributed attack. An analyst must confirm evidence before exporting an incident report. A missed detection, false alarm, or inaccurate interpretation remains possible.

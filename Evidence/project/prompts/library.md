# Prompt library and reproducibility

## Incident drafting
The exact system instruction is analyst.txt. analyst.py packages the selected alert with analyst guidance, wraps it in the Qwen chat format and constrains decoding to four allowed assessment and verification combinations per evidence type. The app independently copies the evidence into the draft. The candidate mapping originates from the detection rule. For a generic traffic anomaly the assistant abstains. Model: Qwen2.5 0.5B Instruct Q4_K_M, pinned GGUF revision and checksum in setup_llm.py. llama.cpp b5046; temperature 0; seed 42; context 1024; maximum 256 generated tokens; four CPU threads.

## Research and NotebookLM study prompt
Use NIST SP 800-94, the UCI KDD Cup 1999 data record, and MITRE ATT&CK T1110, T1046 and T1498. Explain which evidence supports each technique, and distinguish a suspicion from a confirmed incident. What innocent behavior might explain repeated login failures? Cite each source and identify what this historical benchmark cannot demonstrate.

## Draft verification prompt
Compare the draft to each observed field. Flag invented identity, reset, timestamps, success, or compromise. Verify that the ATT&CK technique is tentative and that the suggested next step is an analyst check. See results/unconstrained-draft.json for an actual failed example and results/live-draft.json for the corrected workflow.

## Research provenance
Codex (GPT-6.2 Astra) and primary-source web research produced research.md. NotebookLM produced the separate study note in notebooklm-notes.md. That file records the question submitted and links the notebook.

# CyberSentinel research report

A university security team needs to prioritize noisy alerts and explain why an event deserves investigation. This prototype tests whether connection classifiers and contextual sign-in rules can provide reviewable evidence.

# Source-grounded study notes

**Problem.** A campus analyst needs to prioritize investigations across authentication and network events. Repeated failed logins establish a pattern; a password reset changes the context. A single connection score lacks account identity or follow-up evidence. The analyst checks surrounding activity and contacts the account owner before escalation.

**Detection design.** NIST describes network-based and host-based intrusion detection as complementary sources. The prototype combines connection measurements with application authentication events. It surfaces evidence and uses a separate human review step. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final)

**Threat vocabulary.** Port scans probe services and can warrant investigation for network service discovery [T1046](https://attack.mitre.org/techniques/T1046/). Repeated sign-in failures can fit [brute force, T1110](https://attack.mitre.org/techniques/T1110/). Distributed denial of service can overwhelm availability from multiple systems [T1498](https://attack.mitre.org/techniques/T1498/). Malware beaconing involves recurring check-ins. Scheduled software can also contact a server periodically. Establishing either distribution or periodicity needs cross-event context. The bundled network features do not establish those facts.

**Model selection.** Logistic regression gives a linear baseline, a random forest can capture feature interactions, and Isolation Forest scores departures from the normal training population. Compare false alarms and missed threats on the same records. [scikit-learn anomaly detection](https://scikit-learn.org/stable/modules/outlier_detection.html)

**Evidence limits.** KDD is a historical simulated benchmark. Holding out portsweep probes generalization within this particular collection. Sampling changes class balance and precision. Operational performance and analyst time saved require a prospective study. [UCI dataset and license](https://doi.org/10.24432/C51C7N)

**Software and AI sources.** Python standard library (python.org), pandas (pandas.pydata.org), NumPy (numpy.org), joblib (joblib.readthedocs.io), scikit-learn (scikit-learn.org), Streamlit (docs.streamlit.io), llama.cpp (https://github.com/ggml-org/llama.cpp/releases/tag/b5046), Qwen2.5 0.5B Instruct GGUF (https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF). OpenAI Codex assisted with the implementation, test design, offline draft wording, notes, deck and report. The measurements in results/ come from local execution.


## Findings
The random forest caught 428 of 440 malicious held-out flows with two false alarms. The application preserves observations before asking the language model to draft an interpretation. Time saved by analysts remains unmeasured.

# CyberSentinel

Investigate two fictional accounts with eight failed sign-ins each. One recently reset its password. Compare their priority, inspect the timestamps and export a reviewed incident summary. A second feed scores KDD connections with three trained detectors.

## Run on Windows
Double-click **Run CyberSentinel.cmd**. First launch on a new machine needs internet for Python, dependencies, and the 491 MB Qwen model. Later launches use the local installation. The terminal prints the local browser address. Press Ctrl+C to stop.

With your own Python 3.12, run these commands from the project root instead:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

## Run the sample dashboard on macOS or Linux

From the checkout folder with Python 3.12 installed:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

The sample dashboard, replay, model comparison and Word export use the bundled data. On macOS and Linux the TCP collector uses psutil and the access your operating system grants. For optional local AI, install a native llama.cpp b5046 llama-cli on PATH and run .venv/bin/python setup_llm.py to fetch the pinned weights. The offline draft works without that setup.

## One-minute live demo
1. Filter to Authentication. Open student-b, then student-a. Both have eight failures. Only student-a has a reset within ten minutes. The reset lowers review priority and still warrants checking.
2. Read the evidence. Edit the incident draft, confirm review, and download the Word report.
3. Select Network. Records show which detectors voted. The UI scores three test flows per family at startup. Open Model evaluation for measured results across the full holdout.
4. Click **Generate with local AI** on Windows x64 with AVX2. Qwen2.5 0.5B Instruct runs on the CPU using llama.cpp. The launcher downloads the verified 491 MB model once into the ignored local runtime. The model chooses among evidence-specific assessment and verification options under a grammar constraint, and the application includes the observed evidence verbatim. Other platforms can use the offline draft. To prepare the model manually, run python setup_llm.py.

## Simulated live replay

Open **Live replay**, choose a source, and click **Start replay**. The dashboard processes one saved record per second and updates the visible alerts. With **Sign-in events**, watch the first alert appear when the fifth failure for an account arrives. Switch to **Network connections** and start a separate replay to score samples as they arrive. **Reset replay** clears the selected source.

## Architecture
```mermaid
flowchart TD
    dataset[Bundled KDD traffic] --> split[Fixed training and test splits]
    split --> train[Fit three detectors]
    train --> models[Compressed models]
    models --> score[Score test flows]
    logs[Synthetic sign-in logs] --> parse[Validate and group by account]
    parse --> rule[Two-minute failure window and reset context]
    score --> queue[Severity-ranked dashboard]
    rule --> queue
    queue --> summary[Offline draft or local Qwen model]
    summary --> review[Analyst edits and verifies]
    review --> export[Download incident report]
```

## Reproduce the submission
From the repo root, use the Python interpreter that runs the dashboard. With the double-click launcher this is `.runtime\tools\python.exe`.

```text
python train.py
python verify.py
```

Training writes models/detectors.joblib and results/metrics.json. Verification writes results/scenarios.json with numbered-by-order expected and observed outcomes. Optional: python prepare.py reconstructs the bundled data from a checksum-verified public download. A local gzip path can also be passed. Model loading uses the bundled artifact; only load trusted joblib files.

## Live device monitoring

Pull the update and restart the launcher. Keep the existing ignored .runtime folder. Windows reuses its existing packages and weights. In the sidebar switch on **Real-time device mode**, then **Monitor this device**. Stop the monitor with the same toggle. Sampling takes place on the computer running Streamlit.

Every five seconds the dashboard reads a TCP snapshot using Windows netstat or psutil on macOS and Linux. The monitor groups connections by PID and counts remote addresses, ports and pending connections. Eight SYN_SENT sockets or twelve remote ports trigger Medium priority. Twenty pending sockets, or both Medium conditions, trigger High. Select a finding to freeze the evidence for a detailed report. Review the process in Task Manager and compare later observations before escalating. A quiet sample may have no findings. These rules lack labeled live validation and can miss activity between polls.

**Report workflow.** Filter the sample queue by source and priority, or select a ranked device finding. Generate with local AI, review the evidence and assessment, edit the disposition, acknowledge review, then download the Word report. The seven sections cover overview, observations, interpretation, alternatives, verification, escalation and disposition. Structured sections preserve evidence; the model uses constrained decoding for its assessment. Local device samples stay in session memory unless the analyst downloads a report. The repository evidence files use sample data.


## Assessment documents

- [Project assessment evidence](Evidence/Assessment%20evidence.docx) contains the standalone assessment, labeled sample records, model results, architecture diagram and demonstration guide.
- [Marking scheme](Evidence/Marking%20scheme.docx) reproduces the assignment table.
- [Project directory guide](Evidence/Project%20directory%20guide.docx) explains each project file, folder and code path.

For the read-only assessment API, run `python evidence_api.py` and open `http://127.0.0.1:8765/models` or `http://127.0.0.1:8765/scenarios`.

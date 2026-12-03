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

## One-minute live demo
1. Filter to Authentication. Open student-b, then student-a. Both have eight failures. Only student-a has a reset within ten minutes. The reset lowers review priority and still warrants checking.
2. Read the evidence. Edit the incident draft, confirm review, and download the Markdown report.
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

## Submission map
| Deliverable | Location |
|---|---|
| Original assignment | Project_06_CyberSentinel.docx |
| Project guide, research, coverage, evaluation and limitations | docs/CyberSentinel.docx |
| Slides and presenter walkthrough | docs/CyberSentinel.pptx and the live-demo steps above |
| Dataset, provenance, log samples | data/ |
| Data preparation, training, trained models | prepare.py, train.py, models/ |
| Log parsing, inference, analyst and dashboard | pipeline.py, analyst.py, app.py |
| Prompt library, research sources and study question | prompts/ |
| Scenarios, answer key, comparison | verify.py, results/ |
| Architecture diagram | diagram above |

The project keeps the exact reduced dataset, model weights for all three detectors, and measured results in Git. The Windows launcher recreates the local Python environment and large inference weights from pinned downloads. They stay in the ignored .runtime folder on this machine. No credentials are required for the bundled demo.


## Monitor the current Windows device
Pull the update and restart the launcher. Keep the existing ignored .runtime folder. This release adds no runtime packages or weights. In the sidebar switch on **Real-time device mode**, then **Monitor this device**. Stop the monitor with the same toggle. Sampling takes place on the computer running Streamlit.

Every five seconds Windows netstat supplies a TCP snapshot. The monitor groups connections by PID and counts remote addresses, ports and pending connections. Eight SYN_SENT sockets or twelve remote ports trigger Medium priority. Twenty pending sockets, or both Medium conditions, trigger High. Select a finding to freeze the evidence for a detailed report. Review the process in Task Manager and compare later observations before escalating. A quiet sample may have no findings. These rules lack labeled live validation and can miss activity between polls.

**Report workflow.** Filter the sample queue by source and priority, or select a ranked device finding. Generate with local AI, review the evidence and assessment, edit the disposition, acknowledge review, then download Markdown. The seven sections cover overview, observations, interpretation, alternatives, verification, escalation and disposition. Structured sections preserve evidence; the model uses constrained decoding for its assessment. Local device samples stay in session memory unless the analyst downloads a report. The repository evidence files use sample data.

For the purpose of every project file, see docs/file-guide.json, the Word reference, or the slide appendix.

Watch the recorded dashboard walkthrough in [docs/CyberSentinel-demo.mp4](docs/CyberSentinel-demo.mp4).

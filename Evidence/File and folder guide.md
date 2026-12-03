# CyberSentinel file and folder guide

[Back to START HERE](START%20HERE.html) · [Run the demo](START%20HERE.html#run-the-demo) · [Browse the assessment evidence](START%20HERE.html#assessment-evidence)

This guide explains what each folder and file in the submitted `project` snapshot is for, when to open it, and how the pieces fit together. It describes the files actually included under `Evidence/project`; machine-specific runtime folders are intentionally not part of that snapshot.

## First: run and explore the project

1. Open the [main project README](project/README.html) for setup and mode details.
2. In a full repository checkout, run `Run CyberSentinel.cmd` from the repository root. In this evidence-only copy, run `project/Run CyberSentinel.cmd` instead.
3. Use the dashboard to try saved sign-in replay, model evaluation, reviewed AI reports, and optional Windows device monitoring.
4. Use the [recorded demo](project/docs/CyberSentinel-demo.mp4) if you want to see the intended walkthrough before running it.

Each device creates its own `.runtime` environment locally on first launch. It contains installed packages, the local inference engine and model weights, and is ignored by Git. It should not be copied between machines. The snapshot includes the app, data, and trained detectors; the launcher prepares the machine-specific runtime.

## Folder map

| Folder | Purpose | Start here |
|---|---|---|
| `project/` | Runnable submission snapshot: launchers, dashboard, analysis code, dependencies, and the original assignment brief. | [README](project/README.html) |
| `project/data/` | Authentication event sample and labeled network-flow dataset, with source and licensing notes. | [Data source and preparation notes](project/data/SOURCE.html) |
| `project/docs/` | Architecture image, report, presentation, demo recording, and source used to rebuild submission documents. | [Slides](project/docs/CyberSentinel.pptx) · [Report](project/docs/CyberSentinel.docx) |
| `project/models/` | Fitted model bundle that the dashboard loads. | [Model evaluation results](project/results/metrics.json) |
| `project/prompts/` | Research notes, prompt design, and NotebookLM research notes. | [Prompt library](project/prompts/library.html) |
| `project/results/` | Test outcomes, model metrics, and sample generated reports including a rejected draft and review notes. | [Test answer key](Test%20answer%20key.html) · [Draft review](project/results/draft-review.html) |

## Files in `project/`

| File | What it does | When you need it |
|---|---|---|
| `Run CyberSentinel.cmd` | Windows entry point that launches the project setup and dashboard. | Start the app on Windows. |
| `start.ps1` | Reuses the current device's `.runtime`, checks the dependency marker, and starts the app. | Understand or troubleshoot startup. |
| `setup_llm.py` | Installs/verifies the local CPU inference engine and quantized Qwen weights. | First-time local AI setup. |
| `requirements.txt` | Pins Python dependencies used for dashboard and training. | Inspect dependencies or setup. |
| `app.py` | Dashboard views for review, evaluation, saved-event replay, and optional live device monitoring. | Main UI behavior. |
| `pipeline.py` | Validates authentication events and scores the network benchmark flows. | Detection and scoring logic. |
| `device.py` | Reads Windows TCP connection metadata and ranks review findings by process. | Device monitor behavior and its limits. |
| `analyst.py` | Builds constrained prompts and calls the local language model for report drafts. | AI-generated narrative flow. |
| `reports.py` | Formats evidence, assessment, verification, escalation, and analyst disposition into reports. | Report structure and export. |
| `prepare.py` | Downloads/verifies source data and builds the compact labeled sample. | Rebuild the dataset. |
| `train.py` | Fits three detectors and calculates their held-out performance. | Rebuild models and metrics. |
| `verify.py` | Runs the documented model, log, interface, review, and device-rule checks. | Reproduce verification results. |
| `README.md` / `README.html` | Project setup, modes, demo flow, limitations, and submission guidance in Markdown and browser-friendly HTML. | Orient yourself before running the project. |
| `Project_06_CyberSentinel.docx` | Original assignment brief and requirements. | Check the project against the supplied brief. |

## Files in `project/data/`

| File | What it contains | Why it is included |
|---|---|---|
| `traffic.csv` | Compact labeled network-connection records with fixed train/test partitions. | Input for model training and evaluation. |
| `auth.jsonl` | Synthetic timestamped login failures, successes, and password-reset events. | Repeatable demonstration of sign-in alert triage. |
| `SOURCE.md` / `SOURCE.html` | Source authorship, license, selected fields, transformations, and caveats. | Dataset provenance and responsible use. |

## Files in `project/models/`

| File | What it contains | Why it is included |
|---|---|---|
| `detectors.joblib` | Compressed fitted estimators loaded by the dashboard. | Lets a user run the demo without retraining first. |

## Files in `project/prompts/`

| File | What it contains | Why it is included |
|---|---|---|
| `analyst.txt` | System instructions used for each AI-assisted report draft. | Shows how the model is constrained. |
| `library.md` / `library.html` | Research questions, configuration, and verification prompts. | Documents the prompt-development process. |
| `research.md` / `research.html` | Research notes grounded in primary sources about detection, threat behavior, and limitations. | Supports the problem definition and design choices. |
| `notebooklm-notes.md` / `notebooklm-notes.html` | Notes and citations from the NotebookLM research workflow, including reviewer correction. | Shows how NotebookLM was used as a research aid. |

## Files in `project/results/`

| File | What it contains | How to use it |
|---|---|---|
| `metrics.json` | Confusion counts and precision/recall for held-out data. | Compare the three trained detectors. |
| `scenarios.json` | Expected and observed outputs for the executed checks. | Match test scenarios to the [answer key](Test%20answer%20key.html). |
| `live-draft.json` | Example output from the constrained local model. | Inspect the AI report example. |
| `unconstrained-draft.json` | Preserved output from an earlier unconstrained draft that made an unsupported claim. | Compare why review and evidence grounding matter. |
| `draft-review.md` / `draft-review.html` | Documents the error, correction, and remaining limitations. | Understand the responsible-AI review step. |

## Files in `project/docs/`

| File | What it is for |
|---|---|
| `architecture.png` | Diagram of the data processing and detection paths. |
| `CyberSentinel.docx` | Full project report with architecture, findings, controls, and operating instructions. |
| `CyberSentinel.pptx` | Presentation for explaining the project and delivering the live walkthrough. |
| `CyberSentinel-demo.mp4` | Recorded demonstration of replay, local AI drafting, reviewed export, model comparison, and device monitoring. |
| `build_submission.py` | Script for regenerating the report, diagram, and presentation from project materials. |
| `file-guide.json` | Machine-readable file descriptions used when building the report/presentation. This page is the human-readable companion. |

## Evidence files alongside `project/`

| File | Purpose |
|---|---|
| `START HERE.html` | Browser-friendly landing page that links the demo and assessment evidence. |
| `README.md` / `README.html` | Evidence index with demo instructions and links organized by marking area. |
| `assessment.sqlite` | Small evidence database containing submitted evaluation and scenario records. It is optional; the dashboard runs without it. |
| `evidence_api.py` | Optional read-only local API for inspecting the evidence database. |
| `evidence.css` | Shared styles for the browser-friendly evidence pages. |
| `Research report.md` / `.html` | Human-readable problem definition and research evidence. |
| `Sign-in observations.md` / `.html` | Timeline used to compare the synthetic authentication cases. |
| `Example incident.md` / `.html` | Example reviewed incident report. |
| `Test answer key.md` / `.html` | Test cases with expected and observed answers. |
| `Verification and limitations.md` / `.html` | Verification approach, caveats, and safe-use limitations. |

## What the project demonstrates—and what it does not

The saved traffic data and authentication events are sample data, not a feed from a real organization. The live device mode reads local Windows TCP connection metadata and applies simple review rules; it is not a full packet-capture system, endpoint detection product, or proof of compromise. The local LLM drafts explanations; a human must verify claims against evidence and record a disposition. For a repeatable presentation, use saved replay and the recorded walkthrough.

[Back to START HERE](START%20HERE.html) · [Assessment evidence index](START%20HERE.html#assessment-evidence)


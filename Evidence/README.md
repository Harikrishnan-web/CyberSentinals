# CyberSentinel demo and evidence guide

Two student accounts each have eight failed sign-ins. Which one should a campus analyst review first? Start with that question, then use the files below to show how the dashboard reaches its decision.

[Run the demo](#run-the-demo) · [Trace the data](#trace-the-data) · [Find the files](#find-the-files) · [Assessment evidence](#assessment-evidence)

## Run the demo

On your own PC, go up one folder from **Evidence** to **CyberSentinals**. Double-click **Run CyberSentinel.cmd** beside the existing **.runtime** folder. Keep the terminal open and open the URL it prints. If you received only the Evidence folder, the same launcher is inside **project**. Allow time for first-time setup on that copy.

| In the dashboard | What to show and say |
|---|---|
| **Live replay → Sign-in events → Start replay** | Start with an empty feed. Watch the fifth failure for one account trigger a review. Explain that these are saved events arriving one per second. |
| **Alert review → Authentication** | Compare **student-b** and **student-a**. Both have eight failures. Only student-a has a recent password reset in the sample, so student-b is reviewed first. A failed sign-in alone cannot tell us who entered the password. |
| **student-b → Generate with local AI** | Compare the draft with the displayed timestamps and count. Read the alternative explanation, enter your disposition, confirm review, then download the report. [Read the saved example](Example%20incident.html). |
| **Model evaluation** | Show how the three detectors performed on the same 765 held-out flows. The random forest caught 428 of 440 malicious flows and raised two false alarms. These figures belong to the historical dataset. |
| **Real-time device mode → Monitor this device** | Show the current Windows TCP counts. If a finding appears, select it to freeze the evidence before drafting. A quiet device can show zero findings. Turn monitoring off when finished. |

For a presentation, open the [slide deck](project/docs/CyberSentinel.pptx), switch to the dashboard for the steps above, and keep the [recorded walkthrough](project/docs/CyberSentinel-demo.mp4) handy. The replay gives a repeatable example even when the device monitor has no findings.

## Trace the data

| Question from the audience | File to open | What to look for |
|---|---|---|
| Why did the sign-in alerts get different priorities? | [Authentication observations](Sign-in%20observations.html) | Read the reset and failures in time order. Compare the two accounts before looking at the analyst draft. |
| What did the network models learn from? | [Traffic data provenance](project/data/SOURCE.html) and [labeled CSV](project/data/traffic.csv) | Each row describes a connection. The family is the known answer. The split column records whether the row was used for training or testing. |
| How do we know the dashboard worked? | [Test answer key](Test%20answer%20key.html) | Pick a scenario, predict its result and compare it with the observed value. |
| Why does a person review the AI draft? | [Draft verification](project/results/draft-review.html) | The unrestricted model claimed a reset for student-b. Check that claim against the original events and the corrected example. |

## Find the files

For a file-by-file explanation of the submission snapshot and the evidence folder, open the [File and folder guide](File%20and%20folder%20guide.html). A Markdown copy is available as [File and folder guide.md](File%20and%20folder%20guide.md).


Inside **Evidence**, open **START HERE.html** for this guide. The **project** subfolder is a submission snapshot. Make future code changes in the main repository and refresh the snapshot before resubmitting.

| Inside the snapshot | What you use it for |
|---|---|
| **project/** | Launcher, dashboard and Python code for detection, training, monitoring and report generation. |
| **project/data/** and **project/models/** | Inputs for the demo and the three saved detectors. The launcher loads the bundled models automatically. |
| **project/prompts/** and **project/results/** | Research sources, NotebookLM notes, model settings, measured scores and examples of AI output. |
| **project/docs/** | Word guide, architecture diagram, slides, recorded demo and file-by-file reference. |
| **Evidence/assessment.sqlite** and **Evidence/evidence_api.py** | Optional examiner tools for querying submitted model scores and scenario results. The dashboard runs independently of this evidence database. |

## Assessment evidence

Use these links when an assessor asks to inspect a particular deliverable. The marks are the weights assigned in the [original brief](project/Project_06_CyberSentinel.docx).

## Problem definition and research (10 marks)

- [Research report](Research%20report.md)
- [NotebookLM notes and citations](project/prompts/notebooklm-notes.md)

## Data and knowledge base preparation (10 marks)

- [Labeled dataset](project/data/traffic.csv)
- [Synthetic system logs](project/data/auth.jsonl)
- [Provenance, transformations and license](project/data/SOURCE.md)
- [Rebuild dataset](project/prepare.py)

## Technical implementation and integration (25 marks)

- [Windows prototype launcher](project/Run%20CyberSentinel.cmd)
- [Dashboard](project/app.py)
- [Log pipeline](project/pipeline.py)
- [Device monitor](project/device.py)
- [Read-only evidence API](evidence_api.py)
- [SQLite evidence database](assessment.sqlite)

## AI component quality (15 marks)

- [Prompt library](project/prompts/library.md)
- [Analyst system prompt](project/prompts/analyst.txt)
- [Local LLM assistant](project/analyst.py)
- [Trained models](project/models/detectors.joblib)
- [Training and configuration](project/train.py)
- [Measured comparison](project/results/metrics.json)
- [Generated report example](project/results/live-draft.json)

## Testing and evaluation (15 marks)

- [Test scenarios with expected and observed answers](Test%20answer%20key.md)
- [Machine-readable results](project/results/scenarios.json)
- [Executable checks](project/verify.py)

## Architecture and documentation (10 marks)

- [Architecture diagram](project/docs/architecture.png)
- [Project README](project/README.md)
- [Full project report](project/docs/CyberSentinel.docx)
- [File reference](project/docs/file-guide.json)

## Presentation and live demo (10 marks)

- [Presentation](project/docs/CyberSentinel.pptx)
- [Recorded demo](project/docs/CyberSentinel-demo.mp4)
- [Live demo steps](project/README.md)

## Responsible AI, verification and limitations (5 marks)

- [Verification and limitations report](Verification%20and%20limitations.md)
- [Rejected LLM draft](project/results/unconstrained-draft.json)
- [Reviewed generation workflow](project/results/draft-review.md)


To inspect the evidence API, run Python 3 with **evidence_api.py** from the Evidence folder. Visit **http://127.0.0.1:8765/models** or **/scenarios**.


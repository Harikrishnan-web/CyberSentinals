# CyberSentinel assessment evidence

Open this index on GitHub, or open START HERE.html after extracting the folder on Windows. The eight areas below account for all 100 available marks. Marks are rubric weights.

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

For the live demonstration, open the project subfolder in File Explorer and double-click Run CyberSentinel.cmd. A fresh Windows installation needs internet for the first setup. For the separate assessment API, run Python 3 with evidence_api.py from the Evidence folder and open http://127.0.0.1:8765/models or /scenarios. The database serves a snapshot of submitted evaluation evidence. The dashboard uses its bundled models and data files directly.

[Original assignment](project/Project_06_CyberSentinel.docx)

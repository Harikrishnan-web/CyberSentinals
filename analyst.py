import json
import os
import shutil
from prepare import ROOT
from reports import GUIDANCE, detailed

PROMPT = (ROOT / "prompts/analyst.txt").read_text(encoding="utf8")
NOTES = {
    "device": "The process has an unusual connection pattern. A single TCP snapshot cannot establish intent or a specific ATT&CK technique.",
    "reset": "The recorded password reset makes stale credentials plausible. Repeated failures also fit possible brute force (T1110). Confirm the reset with the account owner and check subsequent sign-ins.",
    "failures": "Repeated failures warrant review for possible brute force (T1110). A mistyped or cached password could produce similar events. Check the account's sign-in history before escalating.",
    "network": "The connection received one or more detector flags. Unusual legitimate traffic can also trigger them. Review surrounding flows and the service baseline. Evidence is insufficient for a specific ATT&CK technique."
}

def offline(alert):
    return detailed(alert, NOTES[alert["context"]])

def generate(alert):
    """Generate a reviewed interpretation with the pinned Windows CPU model."""
    import subprocess
    engine = str(ROOT/".runtime/llm/llama-cli.exe") if os.name == "nt" else shutil.which("llama-cli")
    weights = ROOT/".runtime/llm/qwen.gguf"
    if not (engine and os.path.isfile(engine) and weights.is_file()):
        raise FileNotFoundError("Run setup_llm.py for model setup. On macOS or Linux, also install llama-cli b5046 on PATH.")
    prompt = "<|im_start|>system\n"+PROMPT+"<|im_end|>\n<|im_start|>user\n"+json.dumps({**alert, "analyst_guidance": NOTES[alert["context"]]})+"<|im_end|>\n<|im_start|>assistant\n"
    alternatives = {
        "device": "TCP metadata warrants process-level review. Verify the executable and compare successive samples before assigning a technique.",
        "reset": "Possible brute force (T1110). A recent password reset also fits stale credentials. Verify the reset and review later sign-ins.",
        "failures": "Possible brute force (T1110). Cached credentials could explain these failures. Verify the sign-in history with the account owner.",
        "network": "The flagged connection needs context. An unusual legitimate transfer is possible. Check nearby flows before assigning a technique."
    }
    alternative, verify, escalate = GUIDANCE[alert["context"]]
    # The CPU model selects a complete, grounded assessment and review plan.
    allowed = tuple(
        f"## Assessment\n{assessment}\n\n## Alternative explanation\n{alternative}"
        f"\n\n## Verification plan\n{check}\n\n## Escalation criteria\n{escalate}"
        for assessment in (NOTES[alert["context"]], alternatives[alert["context"]])
        for check in (verify, verify + " Document the time and source of the corroborating observation.")
    )
    grammar = "root ::= " + " | ".join(json.dumps(option) for option in allowed)
    result = subprocess.run([str(engine), "-m", str(weights), "--grammar", grammar, "--no-conversation", "--no-display-prompt",
        "--simple-io", "-t", "4", "-c", "1024", "-n", "256", "--temp", "0",
        "-s", "42", "-p", prompt], stdin=subprocess.DEVNULL, capture_output=True, encoding="utf8",
        errors="replace", timeout=120, check=True)
    answer = result.stdout.replace("[end of text]", "").strip()
    if not answer:
        raise ValueError("The model returned an empty draft")
    if answer not in allowed:
        raise ValueError("Draft failed the evidence-specific wording check")
    return detailed(alert, answer, generated=True), "Qwen2.5 0.5B Instruct Q4_K_M / llama.cpp b5046"

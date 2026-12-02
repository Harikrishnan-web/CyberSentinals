import json
from prepare import ROOT

PROMPT = (ROOT / "prompts/analyst.txt").read_text(encoding="utf8")
NOTES = {
    "reset": "The recorded password reset makes stale credentials plausible. Repeated failures also fit possible brute force (T1110). Confirm the reset with the account owner and check subsequent sign-ins.",
    "failures": "Repeated failures warrant review for possible brute force (T1110). A mistyped or cached password could produce similar events. Check the account's sign-in history before escalating.",
    "network": "The connection received one or more detector flags. Unusual legitimate traffic can also trigger them. Review surrounding flows and the service baseline. Evidence is insufficient for a specific ATT&CK technique."
}

def offline(alert):
    return alert["evidence"] + "\n\n" + NOTES[alert["context"]]

def generate(alert):
    """Generate a reviewed interpretation with the pinned Windows CPU model."""
    import subprocess
    engine = ROOT/".runtime/llm/llama-cli.exe"
    candidates = (ROOT/".runtime/llm/qwen-repaired.gguf", ROOT/".runtime/llm/qwen.gguf")
    weights = next((path for path in candidates if path.is_file() and _can_read(path)), None)
    if not engine.is_file() or weights is None:
        raise FileNotFoundError("Run setup_llm.py to install the local Windows CPU model.")
    prompt = "<|im_start|>system\n"+PROMPT+"<|im_end|>\n<|im_start|>user\n"+json.dumps({**alert, "analyst_guidance": NOTES[alert["context"]]})+"<|im_end|>\n<|im_start|>assistant\n"
    alternatives = {
        "reset": "Possible brute force (T1110). A recent password reset also fits stale credentials. Verify the reset and review later sign-ins.",
        "failures": "Possible brute force (T1110). Cached credentials could explain these failures. Verify the sign-in history with the account owner.",
        "network": "The flagged connection needs context. An unusual legitimate transfer is possible. Check nearby flows before assigning a technique."
    }
    allowed = (NOTES[alert["context"]], alternatives[alert["context"]])
    grammar = "root ::= " + " | ".join(json.dumps(option) for option in allowed)
    try:
        result = subprocess.run([str(engine), "-m", str(weights), "--grammar", grammar, "--no-conversation", "--no-display-prompt",
            "--simple-io", "-t", "4", "-c", "1024", "-n", "140", "--temp", "0",
            "-s", "42", "-p", prompt], stdin=subprocess.DEVNULL, capture_output=True, encoding="utf8",
            errors="replace", timeout=120, check=True)
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "").strip().splitlines()
        detail = " ".join(detail[-3:])[-600:]
        raise RuntimeError(f"The local model could not run. {detail or 'llama.cpp exited with an error.'}") from exc
    answer = result.stdout.replace("[end of text]", "").strip()
    if not answer:
        raise ValueError("The model returned an empty draft")
    if answer not in allowed:
        raise ValueError("Draft failed the evidence-specific wording check")
    return alert["evidence"] + "\n\n" + answer, "Qwen2.5 0.5B Instruct Q4_K_M / llama.cpp b5046"

def _can_read(path):
    try:
        with path.open("rb"):
            return True
    except OSError:
        return False

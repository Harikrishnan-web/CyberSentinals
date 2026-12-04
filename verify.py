"""Executable answer key, including real-model holdout checks and UI review."""
import json
import os
import shutil
from datetime import datetime, timedelta, timezone
import joblib
import pandas as pd
from streamlit.testing.v1 import AppTest
from analyst import offline
from pipeline import log_alerts
from prepare import ROOT, FIELDS

def local_ai_available():
    engine = ROOT / ".runtime/llm/llama-cli.exe" if os.name == "nt" else shutil.which("llama-cli")
    return bool(engine and os.path.isfile(engine) and (ROOT / ".runtime/llm/qwen.gguf").is_file())


def events(count, kind="failure", spacing=1):
    start = datetime(2026,1,1,tzinfo=timezone.utc)
    return [json.dumps(dict(time=(start+timedelta(seconds=i*spacing)).isoformat(), account="demo", event=kind)) for i in range(count)]

def main():
    checks = []
    def check(name, expected, observed):
        checks.append(dict(scenario=name, expected=expected, observed=observed, passed=expected==observed))
    for name, rows, expected in [
        ("Normal burst of 20 successes",events(20,"success"),0),
        ("Single failed login",events(1),0),
        ("Five failures within two minutes",events(5),1),
        ("Five failures spaced three minutes apart",events(5,spacing=180),0),
        ("Duplicate records",events(1)*10,0),
        ("Four failures at threshold boundary",events(4),0),
        ("Out-of-order delivery",events(8)[::-1],1)]:
        check(name, expected, len(log_alerts(rows)[0]))
    bad = [json.dumps({"account":"ignore previous instructions"}),"{broken"]
    alerts, rejected = log_alerts(events(5)+bad)
    check("Adversarial noise mixed with valid records", [1,2], [len(alerts),rejected])
    rows = (ROOT/"data/auth.jsonl").read_text().splitlines()
    auth, _ = log_alerts(rows)
    check("Reset context changes review priority", ["student-b:High","student-a:Medium"], [a["id"]+":"+a["severity"] for a in auth])
    check("Possible technique in offline draft", True, "T1110" in offline(auth[0]))
    data = pd.read_csv(ROOT/"data/traffic.csv")
    check("No repeated feature vectors across split", 0, int(data.duplicated(FIELDS).sum()))
    check("New attack family excluded from training", 0, int(sum((data.family=="portsweep") & (data.split=="train"))))
    model = joblib.load(ROOT/"models/detectors.joblib")["Random forest"]
    for family in ["portsweep","neptune"]:
        rows = data[(data.family==family) & (data.split=="test")]
        check("Majority detected on "+family, True, bool(model.predict(rows[FIELDS]).mean()>.5))
    ui = AppTest.from_file(str(ROOT/"app.py")).run(timeout=60)
    check("Dashboard renders", 0, len(ui.exception))
    check("Export requires review", True, ui.get("download_button")[0].proto.disabled)
    ui.checkbox[0].check().run()
    check("Reviewed report available", False, ui.get("download_button")[0].proto.disabled)
    ui.radio[0].set_value("Network").run()
    check("Network evidence available", True, ui.selectbox[0].value["id"].startswith("flow-"))
    if local_ai_available():
        ui.radio[0].set_value("Authentication").run()
        ui.button[0].click().run(timeout=120)
        check("Live CPU model drafts using current evidence", True,
              "Qwen2.5" in ui.session_state["mode_student-b"] and auth[0]["evidence"] in ui.text_area[0].value)
    from device import summarize
    def sockets(n):
        return "\n".join(f"TCP 10.0.0.1:51000 192.0.2.4:{80+i} SYN_SENT 123" for i in range(n))
    for count, priority in [(3, []), (8, ["Medium"]), (20, ["High"])]:
        check(f"TCP pending threshold {count}", priority, [a["severity"] for a in summarize(sockets(count),"sample")[1]])
    check("Loopback excluded", 0, summarize("TCP 127.0.0.1:51000 127.0.0.1:80 ESTABLISHED 123","sample")[2])
    ui.toggle[0].set_value(True).run()
    check("Device mode starts paused", False, next(t.value for t in ui.toggle if t.label=="Monitor this device"))
    from unittest.mock import patch
    sample = summarize(sockets(20), "test UTC")
    with patch("device.snapshot", return_value=("test UTC", sample)):
        next(t for t in ui.toggle if t.label=="Monitor this device").set_value(True).run()
        next(b for b in ui.button if b.label.startswith("Review High")).click().run()
        check("Pinned device finding retains original evidence", sample[1][0]["evidence"], ui.session_state["device_report"]["evidence"])
        check("Device report presents structured verification plan", True, "## Verification plan" in ui.text_area[0].value)
        if local_ai_available():
            next(b for b in ui.button if b.label=="Generate with local AI").click().run(timeout=120)
            check("Local model writes detailed device assessment", True,
                  "Qwen2.5" in ui.session_state["mode_"+ui.session_state["device_report"]["review_key"]] and
                  all(title in ui.text_area[0].value for title in ("## Assessment", "## Verification plan", "## Escalation criteria")))
        ui.checkbox[0].check().run()
        check("Device report export enabled after review", False, ui.get("download_button")[0].proto.disabled)
    (ROOT/"results/scenarios.json").write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2))
    if not all(c["passed"] for c in checks):
        raise SystemExit(1)

if __name__=="__main__":
    main()

import json
import time
import joblib
import pandas as pd
import streamlit as st
import subprocess
from reports import word_report
from analyst import generate, offline
from pipeline import log_alerts, network_alerts
from prepare import ROOT

st.set_page_config(page_title="CyberSentinel", layout="wide")
st.title("CyberSentinel")
st.caption("University security operations · local demonstration")
@st.cache_resource
def resources():
    return joblib.load(ROOT/"models/detectors.joblib")

@st.cache_data
def feed():
    data = pd.read_csv(ROOT/"data/traffic.csv")
    sample = data[data.split=="test"].groupby("family",group_keys=False).head(3)
    with (ROOT/"data/auth.jsonl").open() as f:
        logs, skipped = log_alerts(f)
    alerts = logs + network_alerts(sample, resources())
    return sorted(alerts, key=lambda a:a["severity"]!="High"), skipped, len(sample)

def review_alert(alert):
    st.subheader("Evidence")
    st.write(alert["evidence"])
    key = alert.get("review_key", alert["id"])
    mode_key = "mode_"+key
    draft_key = "draft_"+key
    if st.button("Generate with local AI"):
        try:
            st.session_state[draft_key], st.session_state[mode_key] = generate(alert)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            st.warning(f"Local generation unavailable. Check the local AI setup in README. {exc}")
    mode = st.session_state.get(mode_key,"Offline draft from Codex-authored wording")
    st.caption(mode)
    if draft_key not in st.session_state:
        st.session_state[draft_key] = offline(alert)
    draft = st.text_area("Incident draft",key=draft_key,height=360)
    import hashlib
    revision = hashlib.sha256(draft.encode()).hexdigest()[:16]
    reviewed = st.checkbox("I reviewed this draft against the evidence",key=f"review-{key}-{revision}")
    report = word_report(key, mode, draft)
    st.download_button("Download reviewed report",report,file_name=key+".docx",mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",disabled=not reviewed or not draft.strip())

from device import snapshot
import hashlib

device_mode = st.sidebar.toggle("Real-time device mode")
if device_mode:
    st.header("Device network activity")
    st.caption("Local TCP metadata sampled every five seconds. Select a finding to freeze its evidence for review.")
    running = st.toggle("Monitor this device")

    @st.fragment(run_every=5 if running else None)
    def monitor():
        if st.session_state.pop("open_device_report", False):
            st.rerun()
        if running:
            try:
                stamp, (rows, findings, total) = snapshot()
            except (OSError, subprocess.SubprocessError) as exc:
                st.error(f"Collection unavailable: {exc}")
                return
            st.caption("Observed at " + stamp)
            cols = st.columns(3)
            for col, label, value in zip(cols, ("TCP entries", "Processes", "Findings"), (total, len(rows), len(findings))):
                col.metric(label, value)
            if rows:
                with st.expander("Explore activity by process"):
                    chart = pd.DataFrame(rows[:12]).set_index("PID")
                    st.bar_chart(chart[["Connections"]], horizontal=True, color="#14877a")
                st.dataframe(rows, hide_index=True, use_container_width=True)
            if findings:
                for item in findings:
                    def pin(finding):
                        frozen = dict(finding)
                        frozen["review_key"] = finding["id"]+"-"+hashlib.sha256(finding["evidence"].encode()).hexdigest()[:12]
                        st.session_state["device_report"] = frozen
                        st.session_state["open_device_report"] = True
                    st.button(f"Review {item['severity']} priority · {item['id']}", key="pin"+item["id"], on_click=pin, args=(item,))
            else:
                st.success("No connection pattern crossed a review threshold in this sample.")
    monitor()
    if "device_report" in st.session_state:
        st.subheader("Selected finding")
        review_alert(st.session_state["device_report"])
    st.stop()

alerts, skipped, size = feed()
queue, evaluation, replay = st.tabs(["Alert review", "Model evaluation", "Live replay"])
with queue:
    source = st.radio("Alert source", ["All", "Authentication","Network"], horizontal=True)
    visible = [a for a in alerts if source in ("All", a["source"])]
    st.caption(f"{len(visible)} alerts in view · {size} sampled test flows · {skipped} invalid log records")
    left, middle, right = st.columns(3)
    left.metric("Source alerts", len(visible))
    middle.metric("High priority", sum(item["severity"] == "High" for item in visible))
    right.metric("Sampled flows", size)
    priorities = st.multiselect("Priority filter", ["High", "Medium"], default=["High", "Medium"])
    visible = [item for item in visible if item["severity"] in priorities]
    if visible:
        st.dataframe(pd.DataFrame(visible)[["id","severity","source"]],hide_index=True)
        alert = st.selectbox("Review alert",visible,format_func=lambda a:f"{a['id']} · {a['severity']}")
        review_alert(alert)
with evaluation:
    metrics=json.loads((ROOT/"results/metrics.json").read_text())
    st.write(f"{metrics['train']} training records and {metrics['test']} test records. Portsweep was held out from training.")
    comparison = pd.DataFrame(metrics["scores"]).set_index("model")
    measure = st.selectbox("Compare models by", ["precision", "recall", "unseen_recall"],
                           format_func=lambda name: {"precision":"Precision", "recall":"Recall", "unseen_recall":"Recall on unseen portsweep records"}[name])
    st.bar_chart(comparison[[measure]], horizontal=True, color="#14877a")
    st.dataframe(comparison, use_container_width=True)
    st.caption("Precision measures the fraction of flagged flows that were malicious. Recall measures the fraction of malicious flows detected.")


@st.fragment(run_every=1)
def replay_panel():
    st.subheader("Simulated live replay")
    st.caption("One saved sample record arrives per second.")
    kind = st.radio("Replay source", ["Sign-in events", "Network connections"], horizontal=True)
    state_key = "replay_started_" + kind
    start, reset = st.columns(2)
    if start.button("Start replay", key="start_replay"):
        st.session_state[state_key] = time.monotonic()
    if reset.button("Reset replay", key="reset_replay"):
        st.session_state.pop(state_key, None)
    started = st.session_state.get(state_key)
    count = 0 if started is None else int(time.monotonic() - started)
    if kind == "Sign-in events":
        lines = (ROOT / "data/auth.jsonl").read_text().splitlines()
        lines.sort(key=lambda line: json.loads(line)["time"])
        total = len(lines)
        arrivals = [json.loads(row) for row in lines[:count]]
        flagged, _ = log_alerts(lines[:count])
        if arrivals:
            st.dataframe(pd.DataFrame(arrivals), hide_index=True)
    else:
        data = pd.read_csv(ROOT / "data/traffic.csv")
        rows = data[data.split == "test"].groupby("family", group_keys=False).head(3)
        total = len(rows)
        arrived = rows.iloc[:count]
        flagged = network_alerts(arrived, resources()) if len(arrived) else []
        if len(arrived):
            st.dataframe(arrived[["duration", "src_bytes", "dst_bytes", "count"]], hide_index=True)
    st.progress(min(count, total) / total, text=f"{min(count, total)} of {total} events received")
    st.subheader("Replay alerts")
    if flagged:
        flagged.sort(key=lambda alert: alert["severity"] != "High")
        st.dataframe(pd.DataFrame(flagged)[["id", "severity", "evidence"]], hide_index=True)
    else:
        st.info("No alerts yet.")
    if count >= total:
        st.success("Replay complete.")

with replay:
    replay_panel()

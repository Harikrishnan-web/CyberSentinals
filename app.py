import json
import os
import time
import joblib
import pandas as pd
import streamlit as st
import subprocess
from reports import GUIDANCE, word_report
from analyst import generate, offline
from pipeline import log_alerts, network_alerts
from prepare import ROOT

st.set_page_config(page_title="CyberSentinel", layout="wide")
st.markdown("""
<style>
[data-testid="stMainBlockContainer"] {max-width:92rem;padding-top:3.6rem}
.cs-banner {position:relative;overflow:hidden;background:#142935;color:#f5fbfb;
border:1px solid #35515a;border-radius:16px;padding:1.65rem 2rem;margin-bottom:.65rem}
.cs-banner::after {content:"";position:absolute;inset:0 0 0 56%;pointer-events:none;
background:repeating-radial-gradient(circle at 89% 115%,transparent 0 19px,#6adbc63d 20px 21px,transparent 22px 40px),
linear-gradient(108deg,transparent,#245255);mask-image:linear-gradient(90deg,transparent,#000 40%)}
.cs-banner h1 {position:relative;z-index:1;color:#f5fbfb;letter-spacing:-.045em;padding:0;font-size:clamp(2rem,4vw,3rem)}
.cs-banner p {position:relative;z-index:1;margin:.3rem 0 0;color:#b9d7d7}
[data-testid="stMetric"] {border:1px solid #688b903e;border-top:3px solid #459c91;
border-radius:10px;padding:.8rem 1rem;background:linear-gradient(125deg,#5eb8aa15,transparent)}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums;letter-spacing:-.035em}
div[role="tablist"] {gap:.35rem;flex-wrap:wrap;height:auto}
button[role="tab"] {padding:.35rem 1rem;border-radius:8px 8px 0 0}
button[role="tab"][aria-selected="true"] {background:#55bfa41c;font-weight:650}
[data-testid="stSidebar"] {border-right:1px solid #688b903e}
@media (prefers-reduced-motion:no-preference) {
.cs-banner::after {animation:cs-arrive .85s ease-out both}
@keyframes cs-arrive {from {transform:translateX(22px);opacity:0} to {transform:none;opacity:1}}
}
@media(max-width:640px){.cs-banner{padding:1.15rem}.cs-banner::after{left:72%}}

.cs-sidekick {display:flex;align-items:center;gap:1rem;margin:.45rem 0 .9rem}
.cs-sidekick strong {display:block;font-size:1.15rem}
.cs-face {display:inline-flex;align-items:center;justify-content:space-evenly;width:54px;height:39px;
flex:none;position:relative;background:#163746;border:4px solid #74e4c9;border-radius:15px;
box-shadow:3px 3px 0 #091923}
.cs-face::before {content:"";position:absolute;height:9px;width:4px;background:#ffca6b;top:-12px;left:21px}
.cs-face i {display:block;width:7px;height:10px;border-radius:4px;background:#a3f8e6}
.st-key-ai_draft button {background:#9cf1d9;color:#102e33;border:2px solid #102e33;border-radius:12px;
box-shadow:3px 4px 0 #479b88;font-weight:700;padding:.45rem 1rem}
.st-key-ai_draft button:hover {background:#c3ffeb;color:#102e33;transform:translateY(-1px)}
.st-key-ai_draft button:active {transform:translate(2px,2px);box-shadow:1px 2px 0 #479b88}
.st-key-ai_draft button:focus-visible {outline:3px solid #ffc65d;outline-offset:4px}
@media (prefers-reduced-motion:no-preference) {
.cs-face {animation:cs-nod 1.1s ease-in-out 2}
.cs-face i {animation:cs-blink 3s ease-in-out 1}
.cs-sidekick:hover .cs-face {transform:rotate(-5deg)}
@keyframes cs-nod {50% {transform:translateY(-4px) rotate(-3deg)}}
@keyframes cs-blink {0%,40%,50%,100% {transform:scaleY(1)} 45% {transform:scaleY(.15)}}
}
.st-key-security_chat_corner {position:fixed;right:1.2rem;bottom:1.2rem;width:auto!important;z-index:990}
.st-key-security_chat_corner button {border-radius:24px;box-shadow:0 4px 16px #07142144}
[data-testid="stMainBlockContainer"] {padding-bottom:6rem}
</style><div class="cs-banner"><h1>CyberSentinel</h1><p>Security activity and incident review</p></div>
""", unsafe_allow_html=True)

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

def alert_sidekick(alert, key):
    st.markdown(
        '<div class="cs-sidekick"><span class="cs-face" aria-hidden="true"><i></i><i></i></span>'
        '<div><strong>Scout</strong>Ask about the selected finding</div></div>',
        unsafe_allow_html=True,
    )
    question = st.pills("Ask Scout", ["Why this priority?", "What else could explain it?", "What should I check?"],
                        key="scout_" + key, label_visibility="collapsed")
    if not question:
        return
    alternative, verify, _ = GUIDANCE[alert["context"]]
    if question == "Why this priority?":
        rules = {
            "failures": "Five distinct failures in two minutes trigger review. This account had no recent reset in the sample.",
            "reset": "This account crossed the failure threshold. A recent reset lowers the review priority.",
            "network": "Three detector votes produce High priority. One or two produce Medium.",
            "device": "Eight pending connections or twelve remote ports trigger Medium. Twenty pending connections or both Medium conditions trigger High.",
        }
        st.info(f"{alert['severity']} priority. {rules[alert['context']]} Observed: {alert['evidence']}")
    else:
        st.info(alternative if question == "What else could explain it?" else verify)


def review_alert(alert):
    st.subheader("Evidence")
    st.write(alert["evidence"])
    key = alert.get("review_key", alert["id"])
    mode_key = "mode_"+key
    draft_key = "draft_"+key
    alert_sidekick(alert, key)
    if st.button("Generate with local AI", key="ai_draft", icon=":material/smart_toy:"):
        try:
            with st.spinner("Preparing the incident draft…"):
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

def sign_in_priority(count):
    if count >= 3:
        return "High"
    if count == 2:
        return "Medium"
    return "Low" if count else "Clear"


if os.environ.get("CYBERSENTINEL_DEMO"):
    launch = json.loads(os.environ["CYBERSENTINEL_DEMO"])
    failures = launch["failures"]
    with st.container(border=True):
        st.subheader("Account sign-in")
        st.write("Signed in as · harikrishnan200665@gmail.com")
        cols = st.columns(3)
        cols[0].metric("Failed attempts", failures)
        cols[1].metric("Review priority", sign_in_priority(failures))
        cols[2].metric("Final sign-in", "Accepted")
        with st.expander("See sign-in history and severity rules"):
            st.caption("This launch only · latest 20 attempts · UTC. One failure is Low, two are Medium, and three or more are High. A successful retry keeps the earlier failures visible.")
            st.dataframe([{"Time (UTC)": e["time"], "Result": "Accepted" if e["accepted"] else "Failed",
                           "Failures so far": e["failures"], "Priority": sign_in_priority(e["failures"])}
                          for e in launch["recent"]], hide_index=True)


SECURITY_TOPICS = [
    ("Phishing", ("phishing", "suspicious link", "clicked a link", "scam", "suspicious email"),
     "Phishing uses a convincing message to trick you into sharing information or opening something harmful.",
     "Open the service through a known address. If you entered a password, change it from a trusted device, revoke other sessions, and report the message to your IT team."),
    ("Ransomware", ("ransomware", "encrypted my files", "ransom note"),
     "Ransomware can encrypt files and interrupt access to systems.",
     "Disconnect the affected device from the network, leave evidence intact, and contact your incident-response team from another device."),
    ("Malware", ("malware", "virus", "trojan", "infected", "spyware"),
     "Malware is software that performs unwanted actions, such as stealing data or changing files.",
     "If you see unexpected changes, disconnect the device from the network and record what you observed. Ask IT to inspect it using trusted security tools."),
    ("Multi-factor authentication", ("mfa", "2fa", "multi factor", "multi-factor", "authenticator"),
     "Multi-factor authentication requires another kind of proof in addition to a password. A security key or passkey can help protect against phishing.",
     "Enable the strongest option your service supports, store recovery codes safely, and deny approval requests you did not initiate."),
    ("Password safety", ("password", "credential", "account stolen", "account hacked"),
     "A unique password limits the damage when another service loses its credentials.",
     "Use a password manager, change exposed passwords from a trusted device, review recent sign-ins, and sign out unfamiliar sessions."),
    ("Sign-in alerts", ("failed login", "failed sign", "brute force", "student-a", "student-b"),
     "Repeated failures may indicate password guessing or an application retrying an old password. CyberSentinel checks the account, time window and reset history.",
     "Compare the original events, confirm any reset with the account owner, and inspect later successful sign-ins before escalating."),
    ("Network activity", ("tcp", "port scan", "connection", "network activity", "process id"),
     "A TCP connection links two endpoints. CyberSentinel groups remote connections by process and flags certain patterns of pending connections or remote ports.",
     "Select a finding to freeze its counts. Identify the process, check its expected role, and compare a later sample."),
    ("Firewalls", ("firewall",),
     "A firewall applies rules to decide which network traffic may pass.",
     "Keep the device firewall enabled and review who needs a service before opening an inbound port."),
    ("Backups", ("backup", "back up", "restore"),
     "A backup gives you a separate copy of data for recovery after deletion, damage or an incident.",
     "Keep a versioned copy isolated from everyday write access and periodically restore a sample file to check that recovery works."),
    ("Alert severity", ("severity", "priority", "false positive", "false alarm"),
     "Priority tells an analyst which finding to review first. A false positive is legitimate activity that was flagged.",
     "Check the underlying observations, look for a plausible ordinary explanation, and document corroborating evidence."),
]


def submit_security_question():
    question = st.session_state.security_question.strip()
    if not question:
        return
    words = " ".join(question.casefold().split())
    topic = max(SECURITY_TOPICS, key=lambda entry: sum(len(term) for term in entry[1] if term in words))
    if any(term in words for term in topic[1]):
        answer = topic[2] + " " + topic[3]
        st.session_state.security_topic = topic[0]
    elif st.session_state.get("security_topic") and any(term in words for term in ("next", "what should", "example", "what do i do", "more")):
        previous = next(entry for entry in SECURITY_TOPICS if entry[0] == st.session_state.security_topic)
        answer = previous[0] + " — " + previous[3]
    else:
        answer = "I can help with " + ", ".join(entry[0].lower() for entry in SECURITY_TOPICS) + ". Try asking “What should I do after a phishing email?”"
    history = st.session_state.setdefault("security_chat_history", [])
    history.append((question, answer))
    del history[:-12]


def security_chat():
    with st.container(key="security_chat_corner"):
        with st.popover("Security chat", icon=":material/chat_bubble:"):
            st.subheader("Ask Scout")
            st.caption("Local cybersecurity help · built-in answers")
            history = st.session_state.get("security_chat_history", [])
            with st.container(height=235):
                if not history:
                    st.write("What would you like to know? Try “What is MFA?” or “Why are my connections flagged?”")
                for question, answer in history:
                    with st.chat_message("user"):
                        st.text(question)
                    with st.chat_message("assistant"):
                        st.write(answer)
            with st.form("security_chat_form", clear_on_submit=True):
                st.text_input("Your question", key="security_question", max_chars=400)
                st.form_submit_button("Send", on_click=submit_security_question)
            if history and st.button("Clear conversation", key="clear_security_chat"):
                st.session_state.pop("security_chat_history", None)
                st.session_state.pop("security_topic", None)
                st.rerun()


security_chat()


device_mode = st.sidebar.toggle("Real-time device mode")
if device_mode:
    st.header("Device network activity")
    st.caption("Local TCP metadata sampled every five seconds. Select a finding to freeze its evidence for review.")
    running = st.toggle("Monitor this device")

    if not running:
        st.info("Monitoring is paused. Turn it on to see which processes on this computer are connecting to remote addresses.")
        st.session_state.pop("tcp_history", None)
    with st.expander("How to read the live activity"):
        st.write("A process is a running program or service. Its PID is the number you can look up in your system process monitor. A pending connection is still waiting for a reply.")
        st.write("Medium: at least 8 pending connections or 12 different remote ports for one process. High: at least 20 pending connections, or both Medium conditions together. Busy browsers and updates can also cross these thresholds.")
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
            history = st.session_state.setdefault("tcp_history", [])
            if not history or history[-1]["Sample (UTC)"] != stamp:
                history.append({"Sample (UTC)": stamp, "Remote connections": total})
                del history[:-24]
            if len(history) > 1:
                st.line_chart(pd.DataFrame(history).set_index("Sample (UTC)"), color="#14877a", height=150)
            st.caption("Connection count over the latest 24 samples. A rising count means more open connections; check the findings below for a specific process.")
            if rows:
                with st.expander("Explore activity by process"):
                    chart = pd.DataFrame(rows[:12]).set_index("PID")
                    st.bar_chart(chart[["Connections"]], horizontal=True, color="#14877a")
                st.dataframe(pd.DataFrame(rows).rename(columns={"PID": "Process ID", "Peers": "Remote addresses",
                    "Ports": "Different remote ports", "Pending": "Waiting for reply"}), hide_index=True, use_container_width=True)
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

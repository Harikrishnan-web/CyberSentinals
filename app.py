import json
import joblib
import pandas as pd
import streamlit as st
import subprocess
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

alerts, skipped, size = feed()
queue, evaluation = st.tabs(["Alert review", "Model evaluation"])
with queue:
    source = st.radio("Alert source", ["All", "Authentication","Network"], horizontal=True)
    visible = [a for a in alerts if source in ("All", a["source"])]
    st.caption(f"{len(visible)} alerts in view · {size} sampled test flows · {skipped} invalid log records")
    if visible:
        st.dataframe(pd.DataFrame(visible)[["id","severity","source"]],hide_index=True)
        alert = st.selectbox("Review alert",visible,format_func=lambda a:f"{a['id']} · {a['severity']}")
        st.subheader("Evidence")
        st.write(alert["evidence"])
        key = alert["id"]
        mode_key = "mode_"+key
        draft_key = "draft_"+key
        if st.button("Generate with local AI"):
            st.session_state.pop(f"generation_error_{key}", None)
            st.session_state.pop(f"generation_success_{key}", None)
            try:
                st.session_state[draft_key], st.session_state[mode_key] = generate(alert)
                st.session_state[f"generation_success_{key}"] = True
            except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
                st.session_state[f"generation_error_{key}"] = str(exc)
        if st.session_state.get(f"generation_success_{key}"):
            st.success("Local AI generated a draft with Qwen.")
        if st.session_state.get(f"generation_error_{key}"):
            st.error(f"Local AI could not generate a draft: {st.session_state[f'generation_error_{key}']}")
        mode = st.session_state.get(mode_key,"Offline draft from Codex-authored wording")
        st.caption(mode)
        if draft_key not in st.session_state:
            st.session_state[draft_key] = offline(alert)
        draft = st.text_area("Incident draft",key=draft_key,height=150)
        import hashlib
        revision = hashlib.sha256(draft.encode()).hexdigest()[:16]
        reviewed = st.checkbox("I reviewed this draft against the evidence",key=f"review-{key}-{revision}")
        report = f"# Incident review: {key}\n\nSeverity: {alert['severity']}\n\nEvidence: {alert['evidence']}\n\nDraft source: {mode}\n\nAnalyst-reviewed summary:\n{draft}\n"
        st.download_button("Download reviewed report",report,file_name=key+".md",disabled=not reviewed or not draft.strip())
with evaluation:
    metrics=json.loads((ROOT/"results/metrics.json").read_text())
    st.write(f"{metrics['train']} training records and {metrics['test']} test records. Portsweep was held out from training.")
    st.dataframe(pd.DataFrame(metrics["scores"]),hide_index=True)
    st.caption("Precision measures the fraction of flagged flows that were malicious. Recall measures the fraction of malicious flows detected.")

"""Local defensive event triage. All input records are inert data."""
import json
import re
from collections import defaultdict, deque
from datetime import datetime, timedelta

def log_alerts(lines):
    events = []
    rejected = 0
    for line in lines:
        try:
            item = json.loads(line)
            time = datetime.fromisoformat(item["time"])
            account = item["account"]
            kind = item["event"]
            if time.utcoffset() is None or not re.fullmatch(r"[a-z0-9-]{1,40}", account) or kind not in ("failure", "success", "reset"):
                raise ValueError()
            events.append((time, account, kind))
        except (AttributeError, KeyError, TypeError, ValueError):
            rejected += 1
    failures = defaultdict(deque)
    resets = {}
    alerts = {}
    for when, account, kind in sorted(set(events)):
        if kind == "reset":
            resets[account] = when
        if kind != "failure":
            continue
        window = failures[account]
        while window and when-window[0] > timedelta(minutes=2):
            window.popleft()
        window.append(when)
        if len(window) >= 5:
            reset = account in resets and when-resets[account] <= timedelta(minutes=10)
            alerts[account] = dict(id=account, severity="Medium" if reset else "High", source="Authentication",
                evidence=f"{len(window)} distinct failure timestamps for {account} between {window[0].isoformat()} and {when.isoformat()}. Recent reset in sample: {reset}.",
                candidate="T1110", context="reset" if reset else "failures")
    return sorted(alerts.values(), key=lambda a:(a["severity"] != "High", a["id"])), rejected

def network_alerts(frame, models):
    from prepare import FIELDS
    decisions = {}
    for name, model in models.items():
        values = model.predict(frame[FIELDS])
        decisions[name] = values == -1 if name == "Isolation Forest" else values.astype(bool)
    alerts = []
    for pos, (index, row) in enumerate(frame.iterrows()):
        votes = [name for name, predictions in decisions.items() if predictions[pos]]
        if votes:
            alerts.append(dict(id=f"flow-{index}", severity="High" if len(votes)==3 else "Medium", source="Network",
                evidence=f"Record {index}. Source bytes {row.src_bytes:g}, destination bytes {row.dst_bytes:g}, recent connections {row['count']:g}. Flagged by {', '.join(votes)}.",
                candidate="Undetermined", context="network"))
    return alerts

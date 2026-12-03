GUIDANCE = {
    "reset": ("A recent reset can leave applications retrying saved credentials.", "Confirm the reset with the owner and compare later successful logins with the usual device.", "Escalate if the owner disputes the reset or an unfamiliar successful session follows."),
    "failures": ("Repeated failures can reflect guessing, typing errors or an unattended client.", "Check whether the owner recognizes the activity and inspect later authentication outcomes.", "Escalate if independent records show unfamiliar successful access or a broader pattern."),
    "network": ("Model votes describe resemblance to historical benchmark traffic.", "Compare this flow with others for the same service and review which detectors voted.", "Request more telemetry if repeat observations or service impact support the suspicion."),
    "device": ("Retries, browser activity and service discovery can produce busy socket tables.", "Look up the PID in Task Manager while it exists. Check its executable, owner and expected role, then compare a second snapshot.", "Escalate if the process is unexpected and repeated samples or endpoint logs corroborate the pattern.")
}

def detailed(alert, interpretation, generated=False):
    alternative, verify, escalation = GUIDANCE[alert["context"]]
    assessment = interpretation if generated else "\n\n".join([
        "## Assessment\n"+interpretation, "## Alternative explanation\n"+alternative,
        "## Verification plan\n"+verify, "## Escalation criteria\n"+escalation])
    return "\n\n".join([f"## Incident overview\n{alert['source']} observation {alert['id']} has {alert['severity'].lower()} review priority.",
        "## Observed evidence\n"+alert["evidence"], assessment,
        "## Analyst disposition\nRecord corroborating evidence, the review decision and follow-up owner before exporting."])

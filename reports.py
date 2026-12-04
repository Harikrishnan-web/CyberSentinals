import io
import re
from zipfile import ZIP_DEFLATED, ZipFile
from xml.sax.saxutils import escape


GUIDANCE = {
    "reset": ("A recent reset can leave applications retrying saved credentials.", "Confirm the reset with the owner and compare later successful logins with the usual device.", "Escalate if the owner disputes the reset or an unfamiliar successful session follows."),
    "failures": ("Repeated failures can reflect guessing, typing errors or an unattended client.", "Check whether the owner recognizes the activity and inspect later authentication outcomes.", "Escalate if independent records show unfamiliar successful access or a broader pattern."),
    "network": ("Model votes describe resemblance to historical benchmark traffic.", "Compare this flow with others for the same service and review which detectors voted.", "Request more telemetry if repeat observations or service impact support the suspicion."),
    "device": ("Retries, browser activity and service discovery can produce busy socket tables.", "Look up the PID in the system process monitor while it exists. Check its executable, owner and expected role, then compare a second snapshot.", "Escalate if the process is unexpected and repeated samples or endpoint logs corroborate the pattern.")
}

def detailed(alert, interpretation, generated=False):
    alternative, verify, escalation = GUIDANCE[alert["context"]]
    assessment = interpretation if generated else "\n\n".join([
        "## Assessment\n"+interpretation, "## Alternative explanation\n"+alternative,
        "## Verification plan\n"+verify, "## Escalation criteria\n"+escalation])
    return "\n\n".join([f"## Incident overview\n{alert['source']} observation {alert['id']} has {alert['severity'].lower()} review priority.",
        "## Observed evidence\n"+alert["evidence"], assessment,
        "## Analyst disposition\nRecord corroborating evidence, the review decision and follow-up owner before exporting."])


def word_report(key, source, draft):
    """Package the edited incident as a native Word document using the standard library."""
    namespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

    def paragraph(value, size=24, bold=False):
        value = re.sub(r"[^\x09\x0a\x0d\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", "", value)
        weight = "<w:b/>" if bold else ""
        return (f'<w:p><w:pPr><w:spacing w:after="100"/></w:pPr><w:r><w:rPr>'
                f'{weight}<w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve">'
                f'{escape(value)}</w:t></w:r></w:p>')

    paragraphs = [paragraph(f"Incident review — {key}", 36, True), paragraph(f"Draft source: {source}")]
    for line in draft.splitlines():
        if line.startswith("## "):
            paragraphs.append(paragraph(line[3:], 28, True))
        elif line.strip():
            paragraphs.append(paragraph(line))
    document = (f'<w:document xmlns:w="{namespace}"><w:body>' + "".join(paragraphs)
                + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" '
                  'w:bottom="1440" w:left="1440" w:right="1440"/></w:sectPr></w:body></w:document>')
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as package:
        package.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        package.writestr("_rels/.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        package.writestr("word/document.xml", document.encode("utf-8"))
    return buffer.getvalue()


"""Rebuild the Word guide and class presentation from measured project results.
Optional authoring dependencies: python-docx, python-pptx and Pillow.
"""
from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches as SlideInches, Pt as SlidePt
from pptx.dml.color import RGBColor as SlideColor
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
metrics = json.loads((ROOT/"results/metrics.json").read_text())
checks = json.loads((ROOT/"results/scenarios.json").read_text())
scores = metrics["scores"]
passed = sum(c["passed"] for c in checks)

FILES = json.loads((HERE/"file-guide.json").read_text())

def diagram():
    im = Image.new("RGB", (1100, 250), "#ffffff")
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("arial.ttf",24)
    except OSError:
        font = ImageFont.load_default(size=22)
    def box(x,y,w,text):
        d.rounded_rectangle((x,y,x+w,y+60),radius=8,fill="#e8f2f3",outline="#487178",width=2)
        d.text((x+w/2,y+30),text,anchor="mm",font=font,fill="#15363b")
    def line(points):
        d.line(points,fill="#487178",width=3)
        x,y=points[-1]
        d.polygon([(x,y),(x-10,y-6),(x-10,y+6)],fill="#487178")
    box(5,20,170,"Traffic rows")
    box(5,150,170,"Sign-in logs")
    box(213,20,205,"Three detectors")
    box(213,150,205,"Window rule")
    box(480,85,145,"Alert feed")
    box(665,85,175,"AI draft")
    box(880,85,210,"Review / export")
    line([(175,50),(213,50)])
    line([(175,180),(213,180)])
    line([(418,50),(450,50),(450,115),(480,115)])
    line([(418,180),(450,180),(450,115),(480,115)])
    line([(625,115),(665,115)])
    line([(840,115),(880,115)])
    im.save(HERE/"architecture.png")

def guide():
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
    for name,size in [("Normal",12),("Title",19),("Heading 1",16),("Heading 2",14)]:
        st=doc.styles[name]
        st.font.name="Times New Roman"
        st.font.size=Pt(size)
        st.font.color.rgb=RGBColor(0,0,0)
        fonts=st.element.get_or_add_rPr().rFonts
        for key in ["asciiTheme","hAnsiTheme","eastAsiaTheme","cstheme"]:
            fonts.attrib.pop(qn("w:"+key),None)
        for border in st.element.xpath("./w:pPr/w:pBdr/w:bottom"):
            border.set(qn("w:val"),"nil")
    doc.styles["Normal"].paragraph_format.space_after=Pt(6)
    sec.footer.paragraphs[0].text="CyberSentinel   /   University security operations demonstration"
    p=doc.add_paragraph
    h=doc.add_heading
    h("CyberSentinel project guide",0)
    p("Two fictional student accounts each record eight failed sign-ins. One account recently reset its password. CyberSentinel ranks the other account first and gives the analyst the evidence needed to question that ranking.")
    h("Run the demonstration",1)
    p("On a Windows x64 computer with AVX2, open Run CyberSentinel.cmd in the repository. On first use it installs a local Python environment and the CPU language model. Open the local address printed by Streamlit. The two data files and all three detection models ship with the project.")
    p("Select Authentication. Compare student-b with student-a, then click Generate with local AI. Read the evidence and edit the draft. Confirm your review to enable the report download. Switch to Network to see model votes and open Model evaluation for the full test results.")
    h("How an event becomes an incident draft",1)
    doc.add_picture(str(HERE/"architecture.png"),width=Inches(6.35))
    p("The two inputs describe different observations. A network row contains connection measurements. An authentication event records a timestamp, account and action. Their alerts meet in a single priority queue. Device mode adds a separate TCP metadata input. It groups connections by PID and ranks findings using socket counts. The program takes no action on accounts or network devices.")
    h("Why an analyst reviews each alert",2)
    p("A failed sign-in can reflect a stale credential, a typo or hostile activity. The analyst checks timing and context, verifies a claimed reset and reviews subsequent sign-ins. A technique label is a hypothesis. A human owns the incident decision.")
    doc.add_page_break()
    h("Research and detection design",1)
    p("NIST SP 800-94 describes network and host detection as complementary sources. The campus scenario uses two analogous perspectives. MITRE ATT&CK describes repeated credential guessing as brute force (T1110), service enumeration as network service discovery (T1046), and traffic that exhausts network availability as network denial of service (T1498).")
    p("Port scanning can leave records across services. Distributed denial of service requires evidence across sources. Malware beaconing may appear as periodic check-ins, but scheduled updates can look similar. The prototype assigns T1110 tentatively to repeated failures and leaves generic flow anomalies unmapped. It does not establish distribution, periodicity or malware identity from a single flow.")
    h("Data preparation and training",2)
    p("The KDD Cup 1999 benchmark contains simulated traffic. prepare.py downloads a checksum-verified archive, selects nine numeric features and retains capped samples from seven labels. It removes duplicate vectors and vectors shared between families. Seed 42 controls sampling. Raw family and split labels stay out of the feature matrix.")
    p(f"The split contains {metrics['train']:,} training rows and {metrics['test']:,} test rows. All {metrics['unseen']} portsweep records enter the test set. Logistic regression standardizes features using training data. Random forest learns nonlinear splits from labels. Isolation Forest learns a normal reference population with a 5% contamination setting.")
    h("Log rules and severity",2)
    p("The parser validates account, timestamp and event type, sorts events, and merges exact duplicates. Five distinct failed sign-in times for one account in two minutes trigger review. A recorded reset within ten minutes lowers the priority. The queue retains the last qualifying window for each account. For network rows, all three detectors voting raises priority to High.")
    doc.add_page_break()
    h("Evaluation and verification",1)
    p("All detectors saw the same held-out connections. Precision measures how many flagged records were malicious. Recall measures how many malicious records the detector caught. The final column isolates portsweep, the family withheld from training.")
    table=doc.add_table(rows=0,cols=4)
    table.style="Light Shading Accent 1"
    for row in [["Detector","Precision","Recall","Portsweep recall"]]+[[v["model"],f"{v['precision']:.1%}",f"{v['recall']:.1%}",f"{v['unseen_recall']:.1%}"] for v in scores]:
        for cell,value in zip(table.add_row().cells,row):
            cell.text=value
    p("The random forest caught 428 of 440 malicious connections and flagged 2 of 325 normal connections. The anomaly detector missed 76 malicious rows. These measurements apply to this selected historical sample. Modern traffic, different class balance and time-based splits could change the ranking.")
    h("What the tests established",2)
    p(f"{passed} of {len(checks)} recorded scenarios passed. The executable answer key covers normal bursts, threshold boundaries, ordering, duplicates, adversarial noise, held-out attack types and the review gate. results/scenarios.json records each expectation and observation. Real-world response times and accuracy remain unmeasured.")
    h("Language model verification",2)
    p("An unrestricted Qwen draft invented a recent reset for student-b. The evidence explicitly records no reset in the sample. The released CPU path restricts decoding to reviewed interpretations for the alert type and inserts observed evidence verbatim. The reviewer can edit the text. Both the failed draft and the corrected model output are preserved in results/.")
    p("The grammar limits nuance. The rules supply the candidate technique and the model selects wording. Missing telemetry can mislead both. The prototype uses a local inference process, contains no live scanner, and requires the analyst to approve each export.")
    doc.add_page_break()
    h("Project coverage and reproduction",1)
    p("The repository implements feature engineering, supervised classification, anomaly detection, log parsing, LLM prompting, threat-framework mapping, model evaluation and responsible AI review. Tools include Python, scikit-learn, Streamlit, llama.cpp and OpenAI Codex.")
    p("For a repeat run, start the Windows launcher once, then use .runtime/tools/python.exe with train.py and verify.py from the project root. The first command regenerates the compressed detectors and metrics. The second runs the scenarios and saves actual outcomes. setup_llm.py records the inference runtime and model revision, checksums and download locations.")
    p("The README maps every submission artifact. data/SOURCE.md identifies the dataset and transformations. prompts/ contains the incident prompt, study notes and verification questions. docs/ contains the architecture diagram and slides. requirements.txt and train.py record the software and model settings.")
    h("Research sources and attribution",2)
    p("Stolfo, Fan, Lee, Prodromidis and Chan. KDD Cup 1999 Data. UCI Machine Learning Repository, 1999. doi.org/10.24432/C51C7N. Reduced derivative under CC BY 4.0.")
    p("Scarfone and Mell. Guide to Intrusion Detection and Prevention Systems. NIST SP 800-94, 2007. csrc.nist.gov/pubs/sp/800/94/final. MITRE ATT&CK technique pages T1110, T1046 and T1498 are linked in prompts/research.md.")
    p("Software documentation and model credits appear in prompts/research.md. Codex assisted with code, drafts, research synthesis and presentation. NotebookLM generated a cited study note from MITRE, NIST and UCI. The local summary, question, source mapping and verification note are in prompts/notebooklm-notes.md.")
    doc.add_page_break()
    h("Monitoring a Windows device",1)
    p("Use the sidebar to switch to Real-time device mode and enable Monitor this device. Every five seconds the dashboard reads the host TCP table and groups remote sockets by process ID. The display includes counts and sample time. Loopback and listening endpoints are excluded. Collection stops when the monitor is disabled.")
    p("Eight pending connections or twelve distinct remote ports trigger Medium priority. Twenty pending connections, or both Medium conditions together, trigger High. These are classroom triage rules. Retries, updates and ordinary applications can cross them. The live feed has no labeled ground truth. Benchmark precision and recall apply only to the saved KDD test split.")
    p("Select a finding to freeze the observed evidence, generate a local draft, edit the disposition and confirm review before downloading. Compare the observation with the process role and subsequent samples. Short-lived connections between polls can be missed. TCP snapshots omit packet content, UDP and process identity beyond PID. The monitor observes the machine running Streamlit.")
    h("Why the notebook is included",2)
    p("NotebookLM used the MITRE, NIST and UCI sources to generate study notes. The reviewer corrected the implication that failed authentication establishes hostile intent. The saved note, citations and review correction are in prompts/notebooklm-notes.md. Notebook access is independent of dashboard operation.")
    doc.add_page_break()
    h("Repository file reference",1)
    for section, entries in FILES.items():
        h(section,2)
        for filename, description in entries.items():
            line=p()
            line.add_run(filename+"  ").bold=True
            line.add_run(description)
    doc.save(HERE/"CyberSentinel.docx")

def slides():
    deck=Presentation()
    deck.slide_width=SlideInches(13.333)
    deck.slide_height=SlideInches(7.5)
    def slide(title,lines,notes,cover=False):
        s=deck.slides.add_slide(deck.slide_layouts[6])
        bg=s.background.fill
        bg.solid()
        bg.fore_color.rgb=SlideColor.from_string("14383D" if cover else "F4F7F5")
        def text(x,y,w,h,value,size,bold=False):
            shape=s.shapes.add_textbox(SlideInches(x),SlideInches(y),SlideInches(w),SlideInches(h))
            para=shape.text_frame.paragraphs[0]
            para.text=value
            para.font.name="Arial"
            para.font.size=SlidePt(size)
            para.font.bold=bold
            para.font.color.rgb=SlideColor.from_string("FFFFFF" if cover else "173A3D")
            shape.text_frame.word_wrap=True
        text(.8,.85,11.8,1.05,title,42 if cover else 36,True)
        for i,line in enumerate(lines):
            text(.88,2.25+i*1.1,11.55,1.06,line,23)
        s.notes_slide.notes_text_frame.text=notes
        return s
    slide("CyberSentinel",["Two accounts. Eight failed sign-ins each.","Which one should the campus analyst review first?"],"Introduce the synthetic case. Ask for an initial vote before revealing the reset.",True)
    slide("One reset changes the review order",["Student B   /   Eight failures. No reset in the sample. Review first.","Student A   /   Eight failures after a recorded reset. Check for stale credentials.","Both cases need verification before any response."],"Use the Authentication filter. Check timestamps and the reset indicator.")
    s=slide("Two data sources feed one queue",[],"The log rule groups by account. The network models share nine input features. The human controls export.")
    s.shapes.add_picture(str(HERE/"architecture.png"),SlideInches(.8),SlideInches(2.35),width=SlideInches(11.7))
    slide("Random forest caught 428 of 440 threats",[f"{r['model']}    {r['precision']:.1%} precision     {r['recall']:.1%} recall" for r in scores],"765 KDD test records. Random forest raised two false alarms. Its recall on the withheld portsweep family was 93.6%. The sample is historical and deliberately rebalanced.")
    slide("An invented reset changed the draft design",["The unrestricted model claimed student B had recently reset a password.","The released model chooses an evidence-specific interpretation. The app inserts the observed events.","The analyst checks the mapping and approves the export."],"Show results/unconstrained-draft.json against results/live-draft.json. Explain why a narrow drafting role suits this demonstration.")
    slide("Live incident review",["Open student B and generate a local draft.","Compare the evidence with student A, then review and export a report.","Open Model evaluation to show the held-out results."],"Run the Windows launcher in advance. If the local generator is unavailable, disclose use of the offline wording. Research links, limitations and the scenario answer key are included with the guide.")
    slide("Switch between samples and this device",["Alert review uses bundled evidence and trained detectors.","Live replay reveals saved records at one-second intervals.","Real-time device mode reads the Windows host TCP table every five seconds."],"Enable monitoring only on the device you intend to review. Loopback entries are excluded.")
    slide("Rank connection patterns by process",["Medium: eight pending connections or twelve remote ports.","High: twenty pending connections, or both Medium conditions.","A busy process can be legitimate. Freeze the evidence and check its role."],"These are triage thresholds. The KDD benchmark scores do not measure their real-world accuracy.")
    slide("Write a report from frozen evidence",["Select a finding to preserve the timestamp and counts.","Generate the local assessment and review its suggested checks.","Record the disposition, confirm review and export the report."],"Evidence and report structure come from code. Qwen generates within a reviewed grammar. No account or device response is automated.")
    slide("NotebookLM grounded the research",["MITRE supplies the threat vocabulary. NIST describes detection systems.","UCI documents the historical intrusion benchmark and its license.","Reviewers corrected the assumption that failed sign-ins establish an attack."],"The notebook link, actual question, source mapping and verification note are in prompts/notebooklm-notes.md.")
    slide("Upgrade an existing installation",["Pull the project changes, stop the previous server and relaunch.","Each device keeps its own Python runtime and local model.","The monitor uses the Windows netstat utility and adds no Python dependency."],"Devices need Windows x64 and AVX2 for the bundled Qwen path. Offline report wording remains available.")
    for section, entries in FILES.items():
        slide(section,[f"{filename}   {description}" for filename,description in entries.items()], "Repository reference. "+ " ".join(entries.values()))
    deck.save(HERE/"CyberSentinel.pptx")

if __name__=="__main__":
    diagram()
    guide()
    slides()

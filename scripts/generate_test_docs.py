"""Generate sample .docx test documents for EventOps AI upload testing.

Produces two categories:
  - Format Templates: define expected output structure for the LLM to follow
  - Reference Content: domain material for the LLM to draw on

Run from project root:
    python scripts/generate_test_docs.py
"""

import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_input_docs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def heading(doc, text, level=1):
    doc.add_heading(text, level=level)


def para(doc, text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    return p


def bullet(doc, text):
    doc.add_paragraph(text, style="List Bullet")


def table_row(table, cells):
    row = table.add_row()
    for i, val in enumerate(cells):
        row.cells[i].text = val


# ─── Format Templates ─────────────────────────────────────────────────────────

def make_cybersecurity_curriculum_template():
    doc = Document()
    doc.add_heading("Cybersecurity Workshop — Curriculum Template", 0)
    para(doc, "Use this template as the standard format for all cybersecurity workshop deliverables.")

    heading(doc, "Module Page Structure", 1)
    para(doc, "Each module page must include the following sections in this order:", bold=True)
    for section in [
        "Module Title and Number",
        "Time Slot and Duration",
        "Learning Objectives (3–5 bullet points)",
        "Prerequisites / Prior Knowledge Required",
        "Content Outline (with sub-headings per topic)",
        "Hands-On Exercise Description",
        "Tool Reference (tool name, purpose, basic command syntax)",
        "Instructor Notes",
        "Assessment / Check for Understanding",
    ]:
        bullet(doc, section)

    heading(doc, "Module Types", 1)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for cell, val in zip(tbl.rows[0].cells, ["Type", "Typical Duration", "Hands-On Ratio"]):
        cell.text = val
    for row in [
        ("Theory / Lecture", "45–90 min", "10–20%"),
        ("Hands-On Lab", "60–120 min", "70–90%"),
        ("CTF / Challenge", "60–90 min", "100%"),
        ("Setup / Environment", "20–30 min", "80%"),
        ("Wrap-Up / Debrief", "20–30 min", "30%"),
        ("Break", "15 min", "N/A"),
    ]:
        table_row(tbl, row)

    heading(doc, "Overview Page Structure", 1)
    para(doc, "The overview page must include:", bold=True)
    for item in [
        "Workshop title, date, duration, and venue",
        "Target audience and skill level",
        "Full schedule table (time | module | duration | type)",
        "List of all learning outcomes",
        "Technical prerequisites and tool requirements",
        "Venue and infrastructure notes",
    ]:
        bullet(doc, item)

    heading(doc, "Setup Guide Structure", 1)
    para(doc, "The setup guide must be written for participants to complete before the event:", bold=True)
    for item in [
        "Step-by-step installation instructions per tool",
        "Verification commands to confirm successful setup",
        "Offline / VM fallback instructions where applicable",
        "Contact information for pre-event support",
    ]:
        bullet(doc, item)

    path = os.path.join(OUTPUT_DIR, "template_cybersecurity_curriculum_format.docx")
    doc.save(path)
    print(f"  Saved: {path}")


def make_module_format_template():
    doc = Document()
    doc.add_heading("Standard Module Format Template", 0)
    para(doc, "This document defines the required naming conventions, heading hierarchy, and field formats for all generated workshop modules.")

    heading(doc, "File Naming Convention", 1)
    para(doc, "module_NN_short_title.md")
    para(doc, "Where NN is a zero-padded number (01, 02, …). Short title uses underscores, all lowercase, max 40 characters.")

    heading(doc, "Required Front-Matter Fields", 1)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for cell, val in zip(tbl.rows[0].cells, ["Field", "Format", "Example"]):
        cell.text = val
    for row in [
        ("Module Number", "Integer", "3"),
        ("Title", "Title Case string", "Hands-On Penetration Testing"),
        ("Time Slot", "HH:MM – HH:MM", "11:00 – 13:00"),
        ("Duration", "Integer minutes", "120"),
        ("Type", "Enum (see Module Types)", "hands_on"),
        ("Hands-On Ratio", "Percentage", "80%"),
    ]:
        table_row(tbl, row)

    heading(doc, "Heading Hierarchy", 1)
    for item in [
        "H1 — Module title",
        "H2 — Top-level sections (Learning Objectives, Content Outline, etc.)",
        "H3 — Sub-topics within Content Outline",
        "H4 — Tool or command reference items",
    ]:
        bullet(doc, item)

    heading(doc, "Tone and Style", 1)
    for item in [
        "Use active voice for learning objectives: 'Students will configure…' not 'Students will be shown…'",
        "Hands-on instructions use numbered steps, not bullets",
        "Code and commands in inline code blocks",
        "No marketing language — factual, instructor-facing tone",
    ]:
        bullet(doc, item)

    path = os.path.join(OUTPUT_DIR, "template_module_format_standard.docx")
    doc.save(path)
    print(f"  Saved: {path}")


# ─── Reference Content ────────────────────────────────────────────────────────

def make_penetration_testing_notes():
    doc = Document()
    doc.add_heading("Penetration Testing Fundamentals — Reference Notes", 0)
    para(doc, "Internal reference material for workshop content development. Covers core pentest concepts, tool usage, and lab design patterns.")

    heading(doc, "Phase 1: Reconnaissance", 1)
    para(doc, "Passive Reconnaissance")
    for item in [
        "OSINT gathering: WHOIS, DNS records, LinkedIn, Shodan",
        "Goal: build a target profile without touching the network",
        "Tools: theHarvester, Maltego, Google dorking",
    ]:
        bullet(doc, item)
    para(doc, "Active Reconnaissance")
    for item in [
        "Network scanning to enumerate live hosts and open ports",
        "Primary tool: Nmap",
        "Key Nmap flags: -sV (service version), -O (OS detection), -A (aggressive), -p- (all ports)",
        "Example: nmap -sV -O 192.168.1.0/24",
    ]:
        bullet(doc, item)

    heading(doc, "Phase 2: Scanning and Enumeration", 1)
    for item in [
        "Banner grabbing to identify service versions",
        "Vulnerability scanning with OpenVAS or Nessus",
        "Web app enumeration: Nikto, dirb, gobuster",
        "SMB enumeration: enum4linux, smbclient",
    ]:
        bullet(doc, item)

    heading(doc, "Phase 3: Exploitation", 1)
    para(doc, "Metasploit Framework")
    for item in [
        "msfconsole — main interface",
        "search <term> — find modules",
        "use <module> — select a module",
        "show options — display required parameters",
        "set RHOSTS <target> — set target",
        "run / exploit — execute",
    ]:
        bullet(doc, item)

    para(doc, "Web Application Attacks (Burp Suite)")
    for item in [
        "Intercept and modify HTTP requests via proxy",
        "Scanner tab: automated vulnerability detection",
        "Repeater: manual request replay and manipulation",
        "Intruder: automated payload fuzzing (brute force, SQLi, XSS)",
        "Common findings: IDOR, SQLi, XSS, CSRF, broken auth",
    ]:
        bullet(doc, item)

    heading(doc, "CTF Lab Design Patterns", 1)
    for item in [
        "Flag format: CTF{descriptive_flag_name} — store flags in /root/flag.txt or web page source",
        "Difficulty tiers: Tier 1 (recon only), Tier 2 (single exploit), Tier 3 (chained exploits)",
        "Each challenge should map to a specific learning objective from the module",
        "Provide hints system: 3 hints per challenge, each costs points",
        "Recommended platform for self-hosted CTF: CTFd (runs in Docker)",
        "Ensure all VMs are snapshottable — reset between participant attempts",
    ]:
        bullet(doc, item)

    heading(doc, "Recommended Lab Topology", 1)
    for item in [
        "Isolated VLAN per cohort — no internet routing required",
        "Attacker VM: Kali Linux 2023+ (pre-installed tools)",
        "Target VMs: Metasploitable2, DVWA, custom CTF boxes",
        "Shared network range: 192.168.100.0/24",
        "Instructor machine on separate management VLAN with full access",
    ]:
        bullet(doc, item)

    heading(doc, "Timing Benchmarks (28 participants)", 1)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for cell, val in zip(tbl.rows[0].cells, ["Activity", "Recommended Duration", "Notes"]):
        cell.text = val
    for row in [
        ("Threat modeling theory", "75–90 min", "Include STRIDE framework walkthrough"),
        ("Nmap lab", "45–60 min", "Participants scan provided subnet"),
        ("Burp Suite intro + DVWA lab", "60–90 min", "DVWA on low security setting"),
        ("Metasploit guided exercise", "45–60 min", "Use Metasploitable2 as target"),
        ("CTF session", "75–90 min", "3–5 challenges, team or individual"),
        ("Debrief / flags review", "20–30 min", "Walk through each challenge solution"),
    ]:
        table_row(tbl, row)

    path = os.path.join(OUTPUT_DIR, "content_penetration_testing_reference.docx")
    doc.save(path)
    print(f"  Saved: {path}")


def make_ml_workshop_notes():
    doc = Document()
    doc.add_heading("Machine Learning Workshop — Reference Notes", 0)
    para(doc, "Reference material for ML workshop content. Covers environment setup, core concepts, and hands-on exercise patterns for beginner-to-intermediate audiences.")

    heading(doc, "Environment Setup (Participant Pre-Work)", 1)
    for item in [
        "Python 3.10+ required — recommend Anaconda distribution",
        "Core packages: numpy, pandas, scikit-learn, matplotlib, seaborn, jupyter",
        "Install: pip install numpy pandas scikit-learn matplotlib seaborn jupyter",
        "GPU not required for introductory content — CPU sufficient",
        "Verify: python -c \"import sklearn; print(sklearn.__version__)\"",
    ]:
        bullet(doc, item)

    heading(doc, "Module: Data Preprocessing", 1)
    para(doc, "Key concepts to cover:")
    for item in [
        "Loading data with pandas: pd.read_csv(), df.head(), df.info(), df.describe()",
        "Handling missing values: df.isnull().sum(), fillna(), dropna()",
        "Feature scaling: StandardScaler, MinMaxScaler — when and why",
        "Encoding categoricals: LabelEncoder, pd.get_dummies()",
        "Train/test split: train_test_split(X, y, test_size=0.2, random_state=42)",
    ]:
        bullet(doc, item)

    heading(doc, "Module: Classification with scikit-learn", 1)
    para(doc, "Recommended progression:")
    for item in [
        "Logistic Regression — interpretable baseline",
        "Decision Tree — visual, intuitive for beginners",
        "Random Forest — ensemble, introduce hyperparameters",
        "Evaluation: accuracy_score, classification_report, confusion_matrix",
        "Cross-validation: cross_val_score(model, X, y, cv=5)",
    ]:
        bullet(doc, item)

    heading(doc, "Hands-On Exercise Patterns", 1)
    for item in [
        "Use well-known datasets: Iris, Titanic, Breast Cancer (all in sklearn.datasets)",
        "Provide skeleton notebooks — participants fill in the blanks",
        "Each exercise should produce a visible output (plot or printed metric)",
        "Include a 'stretch goal' for faster participants",
        "End each lab with a short reflection: 'What would improve this model?'",
    ]:
        bullet(doc, item)

    heading(doc, "Timing Benchmarks", 1)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for cell, val in zip(tbl.rows[0].cells, ["Module", "Duration", "Notes"]):
        cell.text = val
    for row in [
        ("Environment setup + intro", "30–45 min", "Do as pre-work if possible"),
        ("Data preprocessing lab", "60–75 min", "Use Titanic dataset"),
        ("Classification theory", "30–45 min", "Keep slides minimal"),
        ("Classification hands-on", "75–90 min", "Iris + Breast Cancer"),
        ("Neural networks intro", "45–60 min", "Conceptual only, no coding"),
        ("Wrap-up + Q&A", "20–30 min", ""),
    ]:
        table_row(tbl, row)

    path = os.path.join(OUTPUT_DIR, "content_ml_workshop_reference.docx")
    doc.save(path)
    print(f"  Saved: {path}")


def make_web_dev_bootcamp_notes():
    doc = Document()
    doc.add_heading("Web Development Bootcamp — Reference Notes", 0)
    para(doc, "Reference material for full-stack web development workshop planning. Covers stack choices, module sequencing, and hands-on project structure.")

    heading(doc, "Recommended Stack for Beginners", 1)
    for item in [
        "Frontend: HTML5, CSS3, vanilla JavaScript (ES6+)",
        "Backend: Node.js + Express (minimal boilerplate)",
        "Database: SQLite for local, PostgreSQL for production exercises",
        "Tools: VS Code, Chrome DevTools, Postman",
        "No framework (React/Vue) in introductory sessions — add complexity progressively",
    ]:
        bullet(doc, item)

    heading(doc, "Module: HTML & CSS Fundamentals", 1)
    for item in [
        "Semantic HTML: header, nav, main, section, article, footer",
        "CSS box model — the most common source of beginner confusion",
        "Flexbox layout — sufficient for most workshop exercises",
        "Responsive design: media queries, mobile-first approach",
        "Exercise: build a personal profile card from scratch",
    ]:
        bullet(doc, item)

    heading(doc, "Module: JavaScript Essentials", 1)
    for item in [
        "Variables (const/let), types, functions, arrow functions",
        "DOM manipulation: querySelector, addEventListener, innerHTML",
        "Fetch API for HTTP requests — replaces XMLHttpRequest",
        "Promises and async/await — essential for modern JS",
        "Exercise: live search filter on a list of items",
    ]:
        bullet(doc, item)

    heading(doc, "Module: REST API with Express", 1)
    for item in [
        "HTTP methods: GET, POST, PUT, DELETE",
        "Route parameters and query strings",
        "Middleware: express.json(), cors()",
        "Basic CRUD with in-memory store before introducing a DB",
        "Exercise: build a todo list API, test with Postman",
    ]:
        bullet(doc, item)

    heading(doc, "Timing Benchmarks", 1)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for cell, val in zip(tbl.rows[0].cells, ["Module", "Duration", "Notes"]):
        cell.text = val
    for row in [
        ("HTML & CSS lab", "90 min", "Profile card project"),
        ("JavaScript essentials", "90–120 min", "Split theory + exercise"),
        ("DOM manipulation lab", "60 min", "Live filter exercise"),
        ("Express API lab", "90 min", "Todo API with Postman"),
        ("Integration project", "60–90 min", "Connect frontend to API"),
        ("Code review / debrief", "30 min", ""),
    ]:
        table_row(tbl, row)

    path = os.path.join(OUTPUT_DIR, "content_web_dev_bootcamp_reference.docx")
    doc.save(path)
    print(f"  Saved: {path}")


def make_corporate_training_room_template():
    doc = Document()
    doc.add_heading("Corporate Training Room — Event Logistics Template", 0)
    para(doc, "Use this template when planning workshops held in a corporate training room. Fill in the bracketed fields for each event.")

    heading(doc, "Venue Checklist", 1)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for cell, val in zip(tbl.rows[0].cells, ["Item", "Status", "Notes"]):
        cell.text = val
    for item in [
        "Room booking confirmed",
        "Capacity verified against attendee count",
        "IT confirmed network/VLAN setup",
        "Power outlets per seat checked",
        "Projector / display tested",
        "Whiteboard / markers available",
        "Catering order placed",
        "Dietary requirements collected",
        "Parking / access instructions sent",
        "Emergency exit locations noted",
    ]:
        table_row(tbl, [item, "[ ] Yes  [ ] No", ""])

    heading(doc, "Pre-Event Communications Schedule", 1)
    tbl2 = doc.add_table(rows=1, cols=3)
    tbl2.style = "Table Grid"
    for cell, val in zip(tbl2.rows[0].cells, ["When", "Communication", "Owner"]):
        cell.text = val
    for row in [
        ("4 weeks before", "Save-the-date + workshop overview", "Organiser"),
        ("2 weeks before", "Setup guide + pre-work instructions", "Organiser"),
        ("1 week before", "Logistics reminder (location, parking, timing)", "Organiser"),
        ("1 day before", "Final reminder + emergency contact", "Organiser"),
        ("Day of", "Welcome message with room number / floor", "Organiser"),
    ]:
        table_row(tbl2, row)

    heading(doc, "Day-Of Run Sheet Template", 1)
    tbl3 = doc.add_table(rows=1, cols=4)
    tbl3.style = "Table Grid"
    for cell, val in zip(tbl3.rows[0].cells, ["Time", "Activity", "Owner", "Notes"]):
        cell.text = val
    for row in [
        ("[Start - 30min]", "Room setup, tech check", "Organiser + IT", ""),
        ("[Start - 15min]", "Participant arrival / registration", "Organiser", ""),
        ("[Start]", "Welcome and intro", "Instructor", ""),
        ("[Module 1 start]", "[Module 1 title]", "Instructor", ""),
        ("[Break time]", "Coffee break (15 min)", "All", ""),
        ("[Lunch time]", "Lunch break (60 min)", "All", ""),
        ("[End - 30min]", "Wrap-up and debrief", "Instructor", ""),
        ("[End]", "Feedback forms + close", "Organiser", ""),
    ]:
        table_row(tbl3, row)

    path = os.path.join(OUTPUT_DIR, "template_corporate_training_room_logistics.docx")
    doc.save(path)
    print(f"  Saved: {path}")


# ─── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"Generating test documents in: {OUTPUT_DIR}\n")

    print("Format Templates:")
    make_cybersecurity_curriculum_template()
    make_module_format_template()
    make_corporate_training_room_template()

    print("\nReference Content:")
    make_penetration_testing_notes()
    make_ml_workshop_notes()
    make_web_dev_bootcamp_notes()

    print(f"\nDone — {len(os.listdir(OUTPUT_DIR))} files in {OUTPUT_DIR}")

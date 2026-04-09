"""Generate test input documents for Event 04 — Design Thinking & UX Research.

This event is specifically designed to test uploaded document processing.
The markdown inputs are intentionally sparse (Step 1 and Step 3 contain
almost no useful information). All workshop details — audience, timing,
venue, tools, learning outcomes, and exercises — are embedded exclusively
in the uploaded files. If the document ingestion pipeline is working, the
system should produce a complete, accurate plan. If not, the output will
be vague and incomplete.

Run from project root:
    python scripts/generate_test_event_04.py
"""

import os
from docx import Document
from fpdf import FPDF

BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_input_docs")
EVENT = "event_04_design_thinking_ux"

for sub in ("markdown", "templates", "content"):
    os.makedirs(os.path.join(BASE, EVENT, sub), exist_ok=True)


# ─── Helpers (same as generate_test_input_docs.py) ────────────────────────────

def write_md(filename, text):
    path = os.path.join(BASE, EVENT, "markdown", filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"  {path}")


def make_docx(subfolder, filename, title, sections):
    path = os.path.join(BASE, EVENT, subfolder, filename)
    doc = Document()
    doc.add_heading(title, 0)
    for heading_text, level, items in sections:
        if heading_text:
            doc.add_heading(heading_text, level)
        for item in items:
            if isinstance(item, str):
                doc.add_paragraph(item)
            elif item[0] == "bullet":
                doc.add_paragraph(item[1], style="List Bullet")
            elif item[0] == "table":
                headers, rows = item[-2], item[-1]
                tbl = doc.add_table(rows=1, cols=len(headers))
                tbl.style = "Table Grid"
                for cell, h in zip(tbl.rows[0].cells, headers):
                    cell.text = h
                for row in rows:
                    r = tbl.add_row()
                    for cell, val in zip(r.cells, row):
                        cell.text = val
    doc.save(path)
    print(f"  {path}")


def _safe(text):
    return (
        text
        .replace("\u2014", "--")
        .replace("\u2013", "-")
        .replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2026", "...")
        .replace("\u00a0", " ")
        .encode("latin-1", errors="replace").decode("latin-1")
    )


class PDF(FPDF):
    def __init__(self, title):
        super().__init__()
        self._doc_title = _safe(title)

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, self._doc_title, align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

    def h1(self, text):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(30, 30, 30)
        self.ln(4)
        self.multi_cell(0, 8, _safe(text), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def h2(self, text):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(50, 50, 50)
        self.ln(3)
        self.multi_cell(0, 7, _safe(text), new_x="LMARGIN", new_y="NEXT")

    def body(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 6, _safe(text), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.set_x(self.l_margin + 4)
        self.multi_cell(0, 6, f"-  {_safe(text)}", new_x="LMARGIN", new_y="NEXT")

    def table(self, headers, rows):
        self.ln(2)
        col_w = self.epw / len(headers)
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(220, 220, 220)
        for h in headers:
            self.cell(col_w, 7, _safe(h), border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 9)
        for row in rows:
            for val in row:
                self.cell(col_w, 6, _safe(str(val)), border=1)
            self.ln()
        self.ln(2)


def make_pdf(subfolder, filename, title, sections):
    path = os.path.join(BASE, EVENT, subfolder, filename)
    pdf = PDF(title)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(0, 10, _safe(title), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    for heading_text, level, items in sections:
        if heading_text:
            if level == 1:
                pdf.h1(heading_text)
            else:
                pdf.h2(heading_text)
        for item in items:
            if isinstance(item, str):
                pdf.body(item)
            elif item[0] == "bullet":
                pdf.bullet(item[1])
            elif item[0] == "table":
                headers, rows = item[-2], item[-1]
                pdf.table(headers, rows)
    pdf.output(path)
    print(f"  {path}")


# ══════════════════════════════════════════════════════════════════════════════
# MARKDOWN INPUTS — intentionally sparse
# All planning details are in the uploaded files, not here.
# ══════════════════════════════════════════════════════════════════════════════

write_md("01_workshop_description.md", """
# Workshop Description — Paste into Step 1

I am planning a Design Thinking and UX Research workshop. All details regarding the audience, venue, timing, tools, and learning objectives are contained in the uploaded brief and reference documents.
""")

write_md("02_clarification_answers.md", """
# Clarification Answers — Paste into Step 3

Please refer to the uploaded workshop brief document for all scheduling, venue, and audience details. Everything needed to plan this event is in the uploaded files.
""")


# ══════════════════════════════════════════════════════════════════════════════
# CONTENT — Workshop Brief PDF
# This is the primary document the system must extract planning data from.
# Contains audience, date, timing, venue, outcomes, tools — everything.
# ══════════════════════════════════════════════════════════════════════════════

make_pdf("content", "content_workshop_brief.pdf",
    "Design Thinking and UX Research Workshop -- Official Planning Brief",
    [
        ("Event Overview", 1, [
            "This document is the authoritative planning brief for the workshop. All scheduling, logistics, and content decisions should be based on the information below.",
            ("table", None, None,
             ["Field", "Detail"],
             [
                 ("Workshop Title", "Design Thinking and UX Research Fundamentals"),
                 ("Date", "November 14th"),
                 ("Start Time", "9:00 AM"),
                 ("End Time", "5:00 PM"),
                 ("Total Duration", "8 hours including breaks"),
                 ("Instructional Hours", "6 hours of content"),
                 ("Lunch Break", "12:30 PM to 1:30 PM (1 hour)"),
                 ("Coffee Breaks", "10:45 AM and 3:15 PM (15 minutes each)"),
             ]),
        ]),
        ("Audience Profile", 1, [
            "Attendee count: 12 participants.",
            "Role: Product Managers from a B2B SaaS company. All 12 participants are mid-level, 2-5 years of product experience.",
            "Background: Participants make product decisions daily but have no formal UX or design training. They are comfortable with data and spreadsheets but have never run a user interview or built a prototype.",
            "Goal: Participants should leave able to independently run a discovery sprint -- conducting user interviews, synthesising findings, and producing a low-fidelity prototype -- within their existing product workflow.",
            "Mixed learning styles: some participants prefer structured frameworks, others prefer hands-on activities. Include both.",
        ]),
        ("Venue and Infrastructure", 1, [
            ("table", None, None,
             ["Item", "Detail"],
             [
                 ("Venue Type", "Open-plan co-working event space"),
                 ("Room Capacity", "20 people"),
                 ("Wi-Fi", "Shared building Wi-Fi, approximately 30 Mbps"),
                 ("Power Outlets", "1 per 2 seats -- power strips will be provided"),
                 ("Whiteboards", "2 large whiteboards available"),
                 ("Sticky Notes and Markers", "Provided by venue"),
                 ("Printing", "No on-site printer -- all materials must be pre-printed"),
                 ("Laptops", "Participants bring their own MacBooks or Windows laptops"),
                 ("External Tools", "Miro (online whiteboard) -- all participants have company accounts"),
                 ("Internet Required", "Yes -- Miro requires internet access for collaborative exercises"),
             ]),
        ]),
        ("Learning Outcomes", 1, [
            "By the end of this workshop, participants will be able to:",
            ("bullet", "Explain the five stages of the Design Thinking process and when to apply each"),
            ("bullet", "Write a research plan and conduct a structured user interview"),
            ("bullet", "Use affinity mapping to synthesise qualitative research findings into insight clusters"),
            ("bullet", "Write a clear How Might We (HMW) problem statement from synthesised research"),
            ("bullet", "Build and test a low-fidelity paper or Miro prototype with a real user"),
            ("bullet", "Integrate at least one Design Thinking technique into their next product sprint"),
        ]),
        ("Proposed Schedule", 1, [
            ("table", None, None,
             ["Time", "Module", "Duration", "Type"],
             [
                 ("9:00 - 9:30", "Welcome, introductions and mindset framing", "30 min", "discussion"),
                 ("9:30 - 10:45", "Stage 1 and 2: Empathise and Define -- user interview techniques and affinity mapping", "75 min", "hands_on"),
                 ("10:45 - 11:00", "Coffee break", "15 min", "break"),
                 ("11:00 - 12:30", "Live user interview practice (pairs) and HMW synthesis", "90 min", "hands_on"),
                 ("12:30 - 13:30", "Lunch break", "60 min", "lunch"),
                 ("13:30 - 14:45", "Stage 3 and 4: Ideation (Crazy 8s) and paper prototyping", "75 min", "hands_on"),
                 ("14:45 - 15:15", "Stage 5: Prototype testing in triads", "30 min", "hands_on"),
                 ("15:15 - 15:30", "Coffee break", "15 min", "break"),
                 ("15:30 - 16:30", "Miro digital board: consolidate team findings and prototype", "60 min", "hands_on"),
                 ("16:30 - 17:00", "Retrospective and commitment: one DT technique to use next sprint", "30 min", "wrap_up"),
             ]),
        ]),
        ("Pre-Event Requirements", 1, [
            ("bullet", "All participants must create a Miro account before the event (company accounts provisioned by IT)"),
            ("bullet", "Facilitator to pre-build a shared Miro board with templates for affinity map, HMW, and prototype canvas"),
            ("bullet", "Pre-print: one user interview guide per participant (2 pages each), one HMW worksheet per participant"),
            ("bullet", "Arrange for one external volunteer per 4 participants to act as interview subject during the live practice session"),
            ("bullet", "Sticky notes (3 colours), markers, and A3 paper confirmed with venue coordinator"),
        ]),
    ]
)


# ══════════════════════════════════════════════════════════════════════════════
# CONTENT — Reference Material DOCX
# Domain knowledge for the LLM to draw on when generating module content.
# ══════════════════════════════════════════════════════════════════════════════

make_docx("content", "content_design_thinking_methods.docx",
    "Design Thinking Methods -- Facilitator Reference",
    [
        ("The Five Stages", 1, [
            "Design Thinking is a non-linear, iterative process. Teams frequently move back and forth between stages based on what they learn.",
            ("table", None, None,
             ["Stage", "Goal", "Key Output"],
             [
                 ("1. Empathise", "Understand the user's experience, needs, and pain points without judgement", "Interview notes, observation logs"),
                 ("2. Define", "Synthesise research into a clear, actionable problem statement", "Point of View (POV) or HMW statement"),
                 ("3. Ideate", "Generate a wide range of possible solutions without filtering", "Prioritised idea shortlist"),
                 ("4. Prototype", "Build a quick, cheap representation of one or more ideas", "Low-fidelity paper or digital prototype"),
                 ("5. Test", "Get feedback from real users on the prototype", "Test observations, iteration backlog"),
             ]),
        ]),
        ("User Interview Techniques", 1, [
            ("bullet", "Use open-ended questions: 'Tell me about a time when...' not 'Do you ever...'"),
            ("bullet", "The 5 Whys: follow up any answer with 'Why?' up to five times to uncover root motivation"),
            ("bullet", "Avoid leading questions: 'How frustrating is it when X happens?' vs 'What happens when X occurs?'"),
            ("bullet", "Silence is a tool -- wait 5 seconds after an answer before asking the next question"),
            ("bullet", "Take verbatim notes or record with consent -- exact words matter for synthesis"),
            ("bullet", "Aim for 3-5 interviews minimum before drawing conclusions"),
            "Interview guide structure: warm-up (context), core questions (behaviour and experience), follow-up probes, closing (anything to add?).",
        ]),
        ("Affinity Mapping", 1, [
            "Affinity mapping is used to organise qualitative data (interview quotes, observations) into meaningful clusters.",
            ("bullet", "Step 1: Write one observation or quote per sticky note -- one idea per note"),
            ("bullet", "Step 2: Place all notes on the board without organising"),
            ("bullet", "Step 3: Silently move similar notes together into clusters"),
            ("bullet", "Step 4: Name each cluster with an insight statement (not a category label)"),
            ("bullet", "Step 5: Identify the 2-3 clusters with the most notes -- these are likely the strongest themes"),
            "Facilitator tip: Cluster names should be full sentences describing a user truth, e.g. 'Users distrust the system when they cannot see what changed' not just 'Trust'.",
        ]),
        ("How Might We (HMW) Statements", 1, [
            "HMW statements reframe research insights as design opportunities. They are specific enough to be actionable but open enough to allow creative solutions.",
            ("bullet", "Formula: How Might We [verb] [user] [outcome]?"),
            ("bullet", "Too broad: 'How might we improve the product?' -- no constraint"),
            ("bullet", "Too narrow: 'How might we add a notification?' -- already a solution"),
            ("bullet", "Just right: 'How might we help field engineers log issues without interrupting their workflow?'"),
            ("bullet", "Generate one HMW per insight cluster, then vote on the most promising one to take into ideation"),
        ]),
        ("Ideation: Crazy 8s Exercise", 1, [
            "Crazy 8s is a rapid ideation technique that forces participants to generate 8 distinct ideas in 8 minutes.",
            ("bullet", "Each participant folds an A4 sheet into 8 panels"),
            ("bullet", "Set a timer: 1 minute per panel, draw or sketch one idea per panel"),
            ("bullet", "No words-only panels -- must include a visual representation"),
            ("bullet", "No evaluation during the exercise -- quantity over quality"),
            ("bullet", "After 8 minutes: each person shares their top 2 ideas with the group"),
            ("bullet", "Dot voting: each participant places 3 sticky dots on their favourite ideas across all sheets"),
            "Top voted ideas move to prototyping. Facilitator tip: the best ideas often come in panels 5-8 when the obvious solutions are exhausted.",
        ]),
        ("Prototyping and Testing", 1, [
            ("bullet", "Paper prototype: sketch UI screens or physical product on paper, held up or laid flat for testing"),
            ("bullet", "Miro prototype: use frames and basic shapes to simulate a digital flow -- no design skill required"),
            ("bullet", "The prototype should be just detailed enough to get a reaction -- 30-60 minutes to build"),
            ("bullet", "Testing in triads: one facilitator, one participant (user), one observer taking notes"),
            ("bullet", "Give the user a task: 'Imagine you need to X. Show me how you would do that.'"),
            ("bullet", "Do not explain the prototype -- watch where users get confused without intervention"),
            ("bullet", "After 3 tests: regroup and identify the top 3 moments of confusion or delight"),
        ]),
        ("Timing Benchmarks for 12 Participants", 1, [
            ("table", None, None,
             ["Activity", "Duration", "Group Size", "Notes"],
             [
                 ("Intro to Design Thinking", "20-30 min", "Full group", "Keep slides minimal -- 5 max"),
                 ("User interview demo", "15 min", "Full group", "Facilitator interviews one volunteer live"),
                 ("Interview practice (pairs)", "30 min", "Pairs", "Each person interviews, then swaps"),
                 ("Affinity mapping", "30-45 min", "Groups of 4", "Physical sticky notes on wall or table"),
                 ("HMW writing and voting", "20 min", "Groups of 4", "Dot voting to select one HMW each"),
                 ("Crazy 8s ideation", "15 min", "Individual then share", "Strict timer required"),
                 ("Paper/Miro prototyping", "30-45 min", "Groups of 4", "One prototype per group"),
                 ("Prototype testing", "30 min", "Triads", "Rotate so 2-3 users test each prototype"),
                 ("Debrief and retrospective", "30 min", "Full group", "Commitment cards: one technique to use"),
             ]),
        ]),
    ]
)


# ══════════════════════════════════════════════════════════════════════════════
# TEMPLATE — Output Format DOCX
# Defines the structure the LLM should follow when generating deliverables.
# ══════════════════════════════════════════════════════════════════════════════

make_docx("templates", "template_design_thinking_output_format.docx",
    "Design Thinking Workshop -- Output Format Template",
    [
        ("Module Page Structure", 1, [
            "All generated module pages must follow this structure exactly:",
            ("bullet", "Module title, time slot, and duration"),
            ("bullet", "Stage of Design Thinking process this module covers (e.g. Empathise, Define)"),
            ("bullet", "Facilitator Objective -- one sentence: what the facilitator is trying to achieve"),
            ("bullet", "Participant Outcome -- one sentence starting with 'By the end of this module, participants will...'"),
            ("bullet", "Activity Description -- numbered steps with time per step in brackets"),
            ("bullet", "Materials Required -- physical and digital materials listed separately"),
            ("bullet", "Facilitator Tips -- 2-3 specific tips for this activity (timing risks, common mistakes)"),
            ("bullet", "Transition Note -- one sentence on how to bridge to the next module"),
        ]),
        ("Activity Formatting", 1, [
            ("bullet", "Individual, pair, and group activities must be clearly labelled"),
            ("bullet", "Time allocations shown in brackets: [10 min]"),
            ("bullet", "Any Miro steps must include the board section name the activity takes place in"),
            ("bullet", "Physical material quantities stated per person and per group"),
        ]),
        ("Overview Page Requirements", 1, [
            ("table", None, None,
             ["Section", "Content Required"],
             [
                 ("Header", "Title, date, venue, facilitator name"),
                 ("Audience Summary", "Role, count, background, goal"),
                 ("Schedule Table", "Time | Module | Duration | Format (Solo/Pairs/Group/Full)"),
                 ("Pre-Event Checklist", "Materials, Miro setup, volunteer coordination, printing"),
                 ("Learning Outcomes", "Numbered list of 5-6 outcomes"),
                 ("Venue Notes", "Wi-Fi, power, materials, layout recommendation"),
             ]),
        ]),
        ("Setup Guide Structure", 1, [
            "The setup guide targets the facilitator, not participants.",
            ("bullet", "Section 1: Room setup diagram description (table arrangement, whiteboard placement)"),
            ("bullet", "Section 2: Miro board setup steps with template names"),
            ("bullet", "Section 3: Pre-printed materials checklist with quantities"),
            ("bullet", "Section 4: Volunteer briefing notes (for interview practice subjects)"),
            ("bullet", "Section 5: Day-of timeline for facilitator (arrive time, setup sequence)"),
        ]),
    ]
)

print(f"\nDone. Files in: {os.path.join(BASE, EVENT)}")

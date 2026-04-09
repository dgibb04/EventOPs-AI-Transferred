"""Generate structured test input documents for EventOps AI.

Three workshop domains, each with:
  - markdown/   : front-end input text (workshop description + clarification answers)
  - templates/  : .docx format templates (upload as Format Template)
  - content/    : .docx and .pdf reference content (upload as Reference Content)

Run from project root:
    python scripts/generate_test_input_docs.py
"""

import os
from docx import Document
from fpdf import FPDF

BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_input_docs")

EVENTS = [
    "event_01_data_science_analytics",
    "event_02_cloud_devops",
    "event_03_agile_project_management",
]

for event in EVENTS:
    for sub in ("markdown", "templates", "content"):
        os.makedirs(os.path.join(BASE, event, sub), exist_ok=True)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def write_md(event, subfolder, filename, text):
    path = os.path.join(BASE, event, subfolder, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"  {path}")


def docx_path(event, subfolder, filename):
    return os.path.join(BASE, event, subfolder, filename)


def pdf_path(event, subfolder, filename):
    return os.path.join(BASE, event, subfolder, filename)


def make_docx(path, title, sections):
    """sections: list of (heading_text, level, [paragraphs | ('bullet', text) | ('table', headers, rows)])"""
    doc = Document()
    doc.add_heading(title, 0)
    for section in sections:
        heading_text, level, items = section
        if heading_text:
            doc.add_heading(heading_text, level)
        for item in items:
            if isinstance(item, str):
                doc.add_paragraph(item)
            elif item[0] == "bullet":
                doc.add_paragraph(item[1], style="List Bullet")
            elif item[0] == "table":
                _, _, headers, rows = item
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
    """Replace non-latin-1 characters with ASCII equivalents for fpdf2 Helvetica."""
    return (
        text
        .replace("\u2014", "--")   # em dash
        .replace("\u2013", "-")    # en dash
        .replace("\u2019", "'")    # right single quote
        .replace("\u2018", "'")    # left single quote
        .replace("\u201c", '"')    # left double quote
        .replace("\u201d", '"')    # right double quote
        .replace("\u2026", "...")  # ellipsis
        .replace("\u00a0", " ")    # non-breaking space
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
        col_w = (self.epw) / len(headers)
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(220, 220, 220)
        for h in headers:
            self.cell(col_w, 7, _safe(h), border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 9)
        self.set_fill_color(255, 255, 255)
        for row in rows:
            for val in row:
                self.cell(col_w, 6, _safe(str(val)), border=1)
            self.ln()
        self.ln(2)


def make_pdf(path, title, sections):
    """sections: list of (heading, level, [str | ('bullet', txt) | ('table', hdrs, rows)])"""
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
                _, _, headers, rows = item
                pdf.table(headers, rows)

    pdf.output(path)
    print(f"  {path}")


# ══════════════════════════════════════════════════════════════════════════════
# EVENT 01 — DATA SCIENCE & ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════

EVENT1 = EVENTS[0]

# ── Markdown inputs ──

write_md(EVENT1, "markdown", "01_workshop_description.md", """
# Workshop Description — Paste into Step 1

I'm planning a one-day Data Science and Analytics workshop for 20 business analysts at a financial services company. We have a corporate training room booked for 7 hours. Participants use Excel daily and have basic SQL knowledge but have never used Python or any data science tooling. I want to cover an introduction to Python for data analysis, working with pandas and real datasets, data visualisation with matplotlib and seaborn, and a short intro to building a simple predictive model with scikit-learn. The room has reliable Wi-Fi and all participants will bring their own laptops. We want deliverables that participants can take home and reference afterwards.
""")

write_md(EVENT1, "markdown", "02_clarification_answers.md", """
# Clarification Answers — Paste into Step 3

The event date is June 12th, running 9am to 5pm with a 1 hour lunch break and two 15 minute coffee breaks, so effectively 5.5 hours of instructional content.

The breakdown should be roughly: 1 hour Python fundamentals, 1.5 hours pandas and data wrangling, 1.5 hours visualisation hands-on, 1 hour scikit-learn intro, 30 minutes wrap-up and Q&A.

Participants will use Anaconda — IT has agreed to pre-install it on all machines before the event. Jupyter Notebook will be the primary environment. No internet access is needed during labs since we'll use bundled datasets.

The training room holds 25 and has 30 power outlets, fast Wi-Fi (200 Mbps dedicated), a projector, and a whiteboard. No firewall restrictions on Python package installs.

Company is arranging catering. No dietary concerns flagged yet. We want each participant to leave with a working Jupyter notebook they completed during the day.
""")

# ── Format template (docx) ──

make_docx(
    docx_path(EVENT1, "templates", "template_data_science_workshop_format.docx"),
    "Data Science Workshop — Output Format Template",
    [
        ("Module Page Requirements", 1, [
            "Each generated module page must follow this exact structure:",
            ("bullet", "Module title, number, time slot, and duration at the top"),
            ("bullet", "Learning objectives as a numbered list (not bullets)"),
            ("bullet", "Concepts section: each concept as an H3 with 2–4 sentence explanation"),
            ("bullet", "Code Examples section: all code in fenced code blocks with language tag (```python)"),
            ("bullet", "Hands-On Exercise: numbered steps, expected output described, dataset named"),
            ("bullet", "Common Mistakes: short table of mistake vs fix"),
            ("bullet", "Takeaways: 3–5 bullet points participants can reference later"),
        ]),
        ("Code Style Requirements", 1, [
            "All Python code must follow these conventions:",
            ("bullet", "PEP8 compliant — 4-space indentation, snake_case variables"),
            ("bullet", "Every code block includes a comment explaining what it does"),
            ("bullet", "Import statements shown at the top of each code section"),
            ("bullet", "Print statements included to show expected output"),
        ]),
        ("Setup Guide Requirements", 1, [
            ("bullet", "Operating system specific instructions: Windows, macOS, Linux"),
            ("bullet", "Verification step after each installation"),
            ("bullet", "Estimated time per step in brackets"),
            ("bullet", "Screenshot descriptions where applicable"),
        ]),
        ("Overview Page Requirements", 1, [
            ("table", None,
             ["Field", "Format"],
             [
                 ("Workshop Title", "Plain text, title case"),
                 ("Date & Time", "Day Month Year, HH:MM – HH:MM"),
                 ("Venue", "Room name, building, floor"),
                 ("Prerequisites", "Bullet list"),
                 ("What to Bring", "Bullet list"),
                 ("Schedule", "Table: Time | Module | Duration | Type"),
             ]),
        ]),
    ]
)

# ── Reference content (docx) ──

make_docx(
    docx_path(EVENT1, "content", "content_pandas_data_wrangling_guide.docx"),
    "Pandas Data Wrangling — Reference Guide",
    [
        ("Loading and Inspecting Data", 1, [
            "Core operations every analyst needs in the first 10 minutes with a new dataset.",
            ("bullet", "pd.read_csv('file.csv') — load CSV; add index_col=0 if first column is an ID"),
            ("bullet", "df.shape — returns (rows, columns) tuple"),
            ("bullet", "df.head(10) — first 10 rows; df.tail() for last"),
            ("bullet", "df.info() — column names, dtypes, non-null counts"),
            ("bullet", "df.describe() — summary statistics for numeric columns"),
            ("bullet", "df.dtypes — column type breakdown"),
        ]),
        ("Selecting and Filtering", 1, [
            ("bullet", "df['column'] — select a single column (returns Series)"),
            ("bullet", "df[['col1', 'col2']] — select multiple columns (returns DataFrame)"),
            ("bullet", "df[df['age'] > 30] — filter rows by condition"),
            ("bullet", "df.loc[row_label, col_label] — label-based selection"),
            ("bullet", "df.iloc[0:5, 0:3] — position-based selection"),
            ("bullet", "df.query('age > 30 and city == \"London\"') — SQL-style filtering"),
        ]),
        ("Handling Missing Data", 1, [
            ("bullet", "df.isnull().sum() — count nulls per column"),
            ("bullet", "df.dropna() — remove rows with any null"),
            ("bullet", "df.dropna(subset=['salary']) — remove rows null in specific column"),
            ("bullet", "df.fillna(0) — replace nulls with a value"),
            ("bullet", "df['col'].fillna(df['col'].mean()) — fill with column mean"),
        ]),
        ("Grouping and Aggregation", 1, [
            ("bullet", "df.groupby('department')['salary'].mean() — mean salary per department"),
            ("bullet", "df.groupby('city').agg({'sales': 'sum', 'orders': 'count'}) — multiple aggregations"),
            ("bullet", "df.pivot_table(values='revenue', index='region', columns='quarter', aggfunc='sum')"),
            ("bullet", "df.value_counts() — frequency count for a column"),
        ]),
        ("Recommended Datasets for Exercises", 1, [
            ("table", None,
             ["Dataset", "Source", "Good For"],
             [
                 ("Titanic", "seaborn.load_dataset('titanic')", "Missing data, groupby"),
                 ("Tips", "seaborn.load_dataset('tips')", "Aggregation, filtering"),
                 ("Iris", "sklearn.datasets.load_iris()", "Intro to ML"),
                 ("Diamonds", "seaborn.load_dataset('diamonds')", "Large dataset, correlations"),
             ]),
        ]),
    ]
)

# ── Reference content (pdf) ──

make_pdf(
    pdf_path(EVENT1, "content", "content_data_visualisation_reference.pdf"),
    "Data Visualisation with Matplotlib and Seaborn",
    [
        ("When to Use Which Chart Type", 1, [
            ("table",
             None,
             ["Chart Type", "Use When", "Library"],
             [
                 ("Line chart", "Showing trends over time", "matplotlib / seaborn"),
                 ("Bar chart", "Comparing categories", "matplotlib / seaborn"),
                 ("Histogram", "Distribution of a numeric variable", "matplotlib / seaborn"),
                 ("Scatter plot", "Relationship between two numeric vars", "matplotlib / seaborn"),
                 ("Box plot", "Distribution + outliers by category", "seaborn"),
                 ("Heatmap", "Correlation matrix or 2D frequency", "seaborn"),
                 ("Pair plot", "All pairwise relationships in a dataset", "seaborn"),
             ]),
        ]),
        ("Matplotlib Essentials", 1, [
            "The core pattern: create a figure, add axes, plot data, label, show.",
            ("bullet", "import matplotlib.pyplot as plt"),
            ("bullet", "fig, ax = plt.subplots(figsize=(10, 6))"),
            ("bullet", "ax.plot(x, y, color='steelblue', linewidth=2, label='Revenue')"),
            ("bullet", "ax.set_title('Monthly Revenue 2024', fontsize=14)"),
            ("bullet", "ax.set_xlabel('Month') / ax.set_ylabel('Revenue (GBP)')"),
            ("bullet", "ax.legend() / plt.tight_layout() / plt.show()"),
        ]),
        ("Seaborn Essentials", 1, [
            "Seaborn builds on matplotlib and is designed for statistical plots with less boilerplate.",
            ("bullet", "import seaborn as sns"),
            ("bullet", "sns.set_theme(style='whitegrid') — set global style"),
            ("bullet", "sns.histplot(df['age'], bins=20, kde=True)"),
            ("bullet", "sns.scatterplot(data=df, x='salary', y='experience', hue='department')"),
            ("bullet", "sns.boxplot(data=df, x='region', y='sales')"),
            ("bullet", "sns.heatmap(df.corr(), annot=True, cmap='coolwarm', fmt='.2f')"),
            ("bullet", "sns.pairplot(df, hue='target_column')"),
        ]),
        ("Hands-On Exercise Suggestions", 1, [
            ("bullet", "Exercise 1: Plot monthly sales totals from a CSV as a bar chart"),
            ("bullet", "Exercise 2: Visualise age distribution of the Titanic dataset with histogram + KDE"),
            ("bullet", "Exercise 3: Scatter plot salary vs experience, coloured by department"),
            ("bullet", "Exercise 4: Correlation heatmap for a financial dataset"),
            ("bullet", "Stretch: Create a multi-panel figure (2x2 subplots) summarising a dataset"),
        ]),
    ]
)


# ══════════════════════════════════════════════════════════════════════════════
# EVENT 02 — CLOUD & DEVOPS
# ══════════════════════════════════════════════════════════════════════════════

EVENT2 = EVENTS[1]

write_md(EVENT2, "markdown", "01_workshop_description.md", """
# Workshop Description — Paste into Step 1

I'm organising a two-day Cloud and DevOps Fundamentals workshop for 15 mid-level software engineers at a SaaS company. We have a dedicated lab room with workstations for both days, 6 hours of content each day. Participants write code daily (mostly Python and Java) but have no cloud or infrastructure experience. I want to cover AWS core services (EC2, S3, RDS, IAM), containerisation with Docker, container orchestration basics with Kubernetes, and a CI/CD pipeline walkthrough using GitHub Actions. Each participant will have a temporary AWS sandbox account. All labs are hands-on with real infrastructure.
""")

write_md(EVENT2, "markdown", "02_clarification_answers.md", """
# Clarification Answers — Paste into Step 3

Day 1 is September 9th and Day 2 is September 10th. Both days run 9am to 4:30pm with a 45 minute lunch and two 15 minute breaks, giving about 5.5 hours of content per day.

Day 1 focus: AWS fundamentals and Docker. Roughly 1 hour AWS overview and IAM, 2 hours EC2 and S3 hands-on, 1 hour Docker intro and building images, 1.5 hours Docker Compose and containerising a sample app.

Day 2 focus: Kubernetes and CI/CD. Roughly 2 hours Kubernetes concepts and kubectl basics, 1.5 hours deploying to a local K8s cluster (minikube), 1.5 hours GitHub Actions pipeline from scratch, 30 minutes wrap-up and architecture review.

All workstations run Ubuntu 22.04. Docker, kubectl, minikube, and the AWS CLI are pre-installed. AWS sandbox accounts are provisioned per participant with a $20 credit limit. Internet access is unrestricted. Participants should have a GitHub account before arriving.
""")

make_docx(
    docx_path(EVENT2, "templates", "template_devops_workshop_format.docx"),
    "Cloud & DevOps Workshop — Output Format Template",
    [
        ("Module Page Structure", 1, [
            ("bullet", "Architecture Diagram Description — describe the component being built before any steps"),
            ("bullet", "Concept Explanation — max 200 words, link to official docs at end"),
            ("bullet", "Lab Steps — numbered, each step starts with the CLI command or console action"),
            ("bullet", "Expected Output — show exact terminal output or console state after each major step"),
            ("bullet", "Teardown Instructions — how to clean up resources after the lab"),
            ("bullet", "Troubleshooting Table — 3–5 common errors with fix"),
        ]),
        ("Lab Step Formatting", 1, [
            "All lab steps must follow this format:",
            ("bullet", "Step number followed by action verb: 'Create', 'Run', 'Navigate', 'Verify'"),
            ("bullet", "CLI commands in fenced code blocks with shell or bash language tag"),
            ("bullet", "AWS Console steps described as: Service > Section > Button"),
            ("bullet", "Expected output shown in a separate code block labelled # Expected output:"),
        ]),
        ("Two-Day Schedule Format", 1, [
            ("table", None,
             ["Field", "Day 1", "Day 2"],
             [
                 ("Theme", "Cloud Foundations + Docker", "Kubernetes + CI/CD"),
                 ("Morning (09:00–12:00)", "Theory + guided lab", "Hands-on lab"),
                 ("Afternoon (13:00–16:30)", "Hands-on project", "Pipeline build + review"),
             ]),
        ]),
    ]
)

make_docx(
    docx_path(EVENT2, "content", "content_aws_core_services_reference.docx"),
    "AWS Core Services — Workshop Reference",
    [
        ("IAM — Identity and Access Management", 1, [
            ("bullet", "Users: individual identities with long-term credentials"),
            ("bullet", "Groups: collections of users sharing a permission set"),
            ("bullet", "Roles: temporary credentials assumed by services or federated users"),
            ("bullet", "Policies: JSON documents defining Allow/Deny on actions and resources"),
            ("bullet", "Principle of least privilege — grant only what is needed"),
            ("bullet", "Key CLI commands: aws iam list-users, aws iam create-role, aws iam attach-role-policy"),
        ]),
        ("EC2 — Elastic Compute Cloud", 1, [
            ("bullet", "Instance types: t3.micro (free tier), t3.small, t3.medium for lab use"),
            ("bullet", "AMI: Amazon Machine Image — defines OS and pre-installed software"),
            ("bullet", "Security groups: stateful firewall rules attached to instances"),
            ("bullet", "Key pairs: SSH authentication — private key stays with participant"),
            ("bullet", "Launch: aws ec2 run-instances --image-id ami-XXXX --instance-type t3.micro --key-name MyKey"),
            ("bullet", "Connect: ssh -i MyKey.pem ec2-user@<public-ip>"),
            ("bullet", "Terminate: aws ec2 terminate-instances --instance-ids i-XXXX"),
        ]),
        ("S3 — Simple Storage Service", 1, [
            ("bullet", "Buckets are globally unique, region-scoped containers for objects"),
            ("bullet", "Objects: files up to 5TB; metadata attached as key-value pairs"),
            ("bullet", "Access control: bucket policies (resource-based) vs IAM policies (identity-based)"),
            ("bullet", "aws s3 mb s3://my-bucket-name — create bucket"),
            ("bullet", "aws s3 cp file.txt s3://my-bucket/ — upload file"),
            ("bullet", "aws s3 ls s3://my-bucket/ — list objects"),
            ("bullet", "aws s3 sync ./local-folder s3://my-bucket/ — sync directory"),
        ]),
        ("Docker Essentials", 1, [
            ("bullet", "Image: read-only template; Container: running instance of an image"),
            ("bullet", "docker build -t myapp:1.0 . — build from Dockerfile in current directory"),
            ("bullet", "docker run -d -p 8080:80 myapp:1.0 — run detached, map host:container port"),
            ("bullet", "docker ps — list running containers; docker ps -a — all containers"),
            ("bullet", "docker logs <container-id> — view stdout logs"),
            ("bullet", "docker exec -it <container-id> bash — open shell inside container"),
            ("bullet", "docker stop <container-id> && docker rm <container-id> — stop and remove"),
        ]),
        ("Timing Benchmarks", 1, [
            ("table", None,
             ["Lab", "Duration", "Notes"],
             [
                 ("IAM user + policy creation", "30 min", "Console + CLI both"),
                 ("EC2 launch + SSH + install nginx", "45 min", "Verify in browser"),
                 ("S3 bucket + upload + static site", "30 min", "Enable static hosting"),
                 ("Docker build + run sample app", "45 min", "Python Flask app"),
                 ("Docker Compose multi-service", "60 min", "App + DB containers"),
                 ("kubectl deploy + expose service", "60 min", "minikube local cluster"),
                 ("GitHub Actions CI pipeline", "75 min", "Build, test, push image"),
             ]),
        ]),
    ]
)

make_pdf(
    pdf_path(EVENT2, "content", "content_kubernetes_cicd_reference.pdf"),
    "Kubernetes and CI/CD Fundamentals — Reference",
    [
        ("Kubernetes Core Concepts", 1, [
            ("table", None,
             ["Object", "What It Is", "Analogy"],
             [
                 ("Pod", "Smallest deployable unit; 1+ containers", "A single running process"),
                 ("Deployment", "Manages replicas and rolling updates", "A process supervisor"),
                 ("Service", "Stable network endpoint for a set of pods", "A load balancer DNS name"),
                 ("ConfigMap", "Non-sensitive config data injected into pods", "An .env file"),
                 ("Secret", "Sensitive data (passwords, tokens) base64 encoded", "An encrypted .env file"),
                 ("Namespace", "Virtual cluster for resource isolation", "A project folder"),
             ]),
        ]),
        ("Essential kubectl Commands", 1, [
            ("bullet", "kubectl get pods -n default — list pods in default namespace"),
            ("bullet", "kubectl describe pod <name> — detailed pod info and events"),
            ("bullet", "kubectl apply -f deployment.yaml — create/update from manifest"),
            ("bullet", "kubectl delete -f deployment.yaml — delete resources from manifest"),
            ("bullet", "kubectl logs <pod-name> -f — stream pod logs"),
            ("bullet", "kubectl exec -it <pod-name> -- bash — shell into pod"),
            ("bullet", "kubectl port-forward svc/<service> 8080:80 — local access to service"),
            ("bullet", "kubectl rollout status deployment/<name> — check rollout progress"),
        ]),
        ("GitHub Actions CI/CD Pipeline Structure", 1, [
            "A workflow file lives at .github/workflows/ci.yml in the repository.",
            ("bullet", "on: push/pull_request triggers — when the pipeline runs"),
            ("bullet", "jobs: named jobs that run on ubuntu-latest runners"),
            ("bullet", "steps: sequential actions within a job"),
            ("bullet", "actions/checkout@v3 — clone the repo into the runner"),
            ("bullet", "actions/setup-python@v4 — install a specific Python version"),
            ("bullet", "run: pip install -r requirements.txt && pytest — install and test"),
            ("bullet", "docker/build-push-action — build and push image to a registry"),
            ("bullet", "secrets.DOCKER_PASSWORD — reference repo secrets securely"),
        ]),
        ("Common Lab Errors and Fixes", 1, [
            ("table", None,
             ["Error", "Cause", "Fix"],
             [
                 ("ImagePullBackOff", "Image not found or auth failed", "Check image name and registry secret"),
                 ("CrashLoopBackOff", "Container exits immediately", "kubectl logs to check app error"),
                 ("Pending pod", "Insufficient cluster resources", "kubectl describe pod for events"),
                 ("Connection refused", "Service not exposing correct port", "Check targetPort in Service spec"),
                 ("403 on S3", "Missing IAM permission", "Attach s3:PutObject to role policy"),
             ]),
        ]),
    ]
)


# ══════════════════════════════════════════════════════════════════════════════
# EVENT 03 — AGILE & PROJECT MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════

EVENT3 = EVENTS[2]

write_md(EVENT3, "markdown", "01_workshop_description.md", """
# Workshop Description — Paste into Step 1

I'm running a half-day Agile and Project Management Fundamentals workshop for 18 team leads and product owners at a mid-sized product company. We have a large meeting room booked for 4 hours. Participants have managed projects using ad-hoc methods but have no formal Agile training. I want to cover the Agile Manifesto and core principles, Scrum roles and ceremonies, Kanban board design and flow metrics, and a practical retrospective exercise the teams can use immediately. No laptops required — this is a collaborative, discussion and activity based session. Participants work across engineering, design, and marketing functions.
""")

write_md(EVENT3, "markdown", "02_clarification_answers.md", """
# Clarification Answers — Paste into Step 3

The event is on October 3rd, 1pm to 5pm — no lunch break, two 10 minute breaks planned.

Content split: 30 minutes Agile principles and mindset discussion, 45 minutes Scrum deep dive with role-play activity, 45 minutes Kanban board design exercise, 30 minutes retrospective formats and facilitation practice, 30 minutes open Q&A and how to apply this on Monday.

No tech setup required. Room has whiteboards, sticky notes and markers are provided. We'll print Scrum and Kanban reference cards for each participant to take home.

The audience is mixed: 8 people from engineering, 5 from product/design, 5 from marketing. Engineering leads have heard of Agile but the others are completely new. Exercises should be designed so no technical background is needed.

The goal is for each team to leave with a draft Kanban board for one of their current projects and at least one retro format they commit to running within the next two weeks.
""")

make_docx(
    docx_path(EVENT3, "templates", "template_agile_workshop_format.docx"),
    "Agile Workshop — Output Format Template",
    [
        ("Module Page Structure", 1, [
            "This workshop is non-technical and activity-driven. Module pages must reflect that.",
            ("bullet", "Module title, time slot, duration, and facilitator notes flag at the top"),
            ("bullet", "Learning Objective — one clear sentence: 'By the end of this module, participants will be able to…'"),
            ("bullet", "Facilitator Background — 100–150 words of concept context for the instructor, not participant-facing"),
            ("bullet", "Activity Description — step-by-step with estimated time per step"),
            ("bullet", "Materials Needed — physical materials list (sticky notes, markers, printed cards, etc.)"),
            ("bullet", "Discussion Prompts — 3–5 questions to drive group reflection after the activity"),
            ("bullet", "Key Takeaway — one sentence the facilitator should land before moving on"),
        ]),
        ("Activity Formatting Rules", 1, [
            ("bullet", "Time per step shown in brackets: e.g. [5 min] Individual reflection"),
            ("bullet", "Group activities clearly distinguish: individual → pair → whole group"),
            ("bullet", "All activities must be completable with zero technical setup"),
            ("bullet", "Include a facilitator tip for each activity: common pitfalls or timing risks"),
        ]),
        ("Overview Page Requirements", 1, [
            ("table", None,
             ["Field", "Required"],
             [
                 ("Workshop Title", "Yes"),
                 ("Date and Time", "Yes"),
                 ("Room and Materials List", "Yes"),
                 ("Audience Description", "Yes"),
                 ("Schedule Table", "Yes"),
                 ("Facilitator Pre-Work Checklist", "Yes"),
                 ("Participant Takeaways Summary", "Yes"),
             ]),
        ]),
    ]
)

make_docx(
    docx_path(EVENT3, "content", "content_scrum_kanban_reference.docx"),
    "Scrum and Kanban — Facilitator Reference",
    [
        ("Scrum Roles", 1, [
            ("table", None,
             ["Role", "Responsibility", "Common Misconception"],
             [
                 ("Product Owner", "Owns and prioritises the backlog; represents stakeholder value", "Not a project manager or BA"),
                 ("Scrum Master", "Facilitates ceremonies; removes impediments; coaches the team", "Not a team manager or task assigner"),
                 ("Developer", "Cross-functional team member who delivers the increment", "Not just engineers — includes designers, QA"),
             ]),
        ]),
        ("Scrum Ceremonies", 1, [
            ("table", None,
             ["Ceremony", "Frequency", "Duration (2-week sprint)", "Purpose"],
             [
                 ("Sprint Planning", "Start of each sprint", "Up to 4 hours", "Select and plan sprint backlog"),
                 ("Daily Scrum", "Every day", "15 minutes", "Synchronise and flag blockers"),
                 ("Sprint Review", "End of sprint", "Up to 2 hours", "Demo increment to stakeholders"),
                 ("Retrospective", "End of sprint", "Up to 1.5 hours", "Inspect and adapt the process"),
                 ("Backlog Refinement", "Mid-sprint", "Up to 2 hours", "Groom and estimate upcoming items"),
             ]),
        ]),
        ("Kanban Core Principles", 1, [
            ("bullet", "Visualise work — every work item on the board; nothing invisible"),
            ("bullet", "Limit Work in Progress (WIP) — reduce multitasking and expose bottlenecks"),
            ("bullet", "Manage flow — measure and optimise how work moves through the system"),
            ("bullet", "Make policies explicit — column definitions, WIP limits, and done criteria visible to all"),
            ("bullet", "Improve collaboratively — use data (cycle time, throughput) to drive changes"),
        ]),
        ("Kanban Board Design Exercise", 1, [
            "Instructions for the hands-on board design activity:",
            ("bullet", "[5 min] Each team picks one current project or workflow to map"),
            ("bullet", "[10 min] Teams list every status a piece of work can be in from idea to done"),
            ("bullet", "[10 min] Teams group statuses into columns and agree WIP limits per column"),
            ("bullet", "[5 min] Teams identify which column is currently their biggest bottleneck"),
            ("bullet", "[10 min] Gallery walk — teams present boards, others ask one question each"),
            "Facilitator tip: Push back on teams that create more than 6 columns — complexity kills adoption.",
        ]),
        ("Retrospective Formats", 1, [
            ("table", None,
             ["Format", "Best For", "Duration", "Structure"],
             [
                 ("Start / Stop / Continue", "First retro, new teams", "30–45 min", "3 columns of sticky notes"),
                 ("4Ls (Liked, Learned, Lacked, Longed For)", "Detailed reflection", "45–60 min", "4 quadrants"),
                 ("Sailboat", "Teams feeling blocked", "45 min", "Wind=helping, Anchor=blocking"),
                 ("Mad / Sad / Glad", "Emotionally safe opener", "30 min", "3 emotion columns"),
                 ("5 Whys", "Root cause analysis", "30–45 min", "Iterative questioning"),
             ]),
        ]),
    ]
)

make_pdf(
    pdf_path(EVENT3, "content", "content_agile_principles_reference.pdf"),
    "Agile Principles and Mindset — Facilitator Reference",
    [
        ("The Agile Manifesto — Four Values", 1, [
            ("table", None,
             ["We value...", "Over..."],
             [
                 ("Individuals and interactions", "Processes and tools"),
                 ("Working software", "Comprehensive documentation"),
                 ("Customer collaboration", "Contract negotiation"),
                 ("Responding to change", "Following a plan"),
             ]),
            'Facilitator note: Emphasise "that is, while there is value in the items on the right, we value the items on the left more." This prevents the common misreading that Agile means no documentation or no planning.',
        ]),
        ("The 12 Principles — Workshop-Relevant Highlights", 1, [
            "Select 4–5 principles most relevant to a mixed business audience:",
            ("bullet", "Principle 1: Deliver working software frequently — from a couple of weeks to a couple of months, with a preference for the shorter timescale."),
            ("bullet", "Principle 3: Deliver working software frequently — business people and developers must work together daily."),
            ("bullet", "Principle 5: Build projects around motivated individuals. Give them the environment and support they need, and trust them to get the job done."),
            ("bullet", "Principle 10: Simplicity — the art of maximising the amount of work not done — is essential."),
            ("bullet", "Principle 12: At regular intervals, the team reflects on how to become more effective, then tunes and adjusts its behaviour accordingly."),
        ]),
        ("Common Misconceptions to Address", 1, [
            ("table", None,
             ["Misconception", "Reality"],
             [
                 ("Agile means no planning", "Agile replans frequently with new information — planning never stops"),
                 ("Scrum Master = Project Manager", "SM has no authority; facilitates and coaches, does not assign work"),
                 ("Agile only works for software", "Agile principles apply to any knowledge work — design, marketing, operations"),
                 ("Daily standups are status reports", "Standups are for the team, not management — focus on blockers and coordination"),
                 ("Agile means no documentation", "Documentation is produced when it adds value, not as a default artifact"),
             ]),
        ]),
        ("Discussion Prompts for Mixed Audiences", 1, [
            ("bullet", "Where in your current workflow does work sit longest before moving forward?"),
            ("bullet", "When did you last change your process based on what you learned from a project?"),
            ("bullet", "Who are your real stakeholders and how often do you show them work in progress?"),
            ("bullet", "What would you do differently if you knew a project's requirements would change halfway through?"),
            ("bullet", "What is one thing your team currently does that adds no value to the end result?"),
        ]),
    ]
)

print(f"\nAll done.")

# EventOps AI for Technical Workshops

**SE4471 - Course Project**

## Team Members
* **Aiden Paleczny**
* **David Gibb**
* **Carl Haffar**
* **Kush Trivedi**

## Project Description
An application designed to streamline the complex planning and content coordination required for specialized technical workshops and training sessions. By acting as an advanced planning assistant, the system transforms rough topic ideas and unstructured instructor notes into ready-to-use structured coordination artifacts and deployment-ready curricula, significantly reducing the manual overhead currently involved in organizing technical events. We aim to implement RAG with relevant documents such as set up documentation for commonly used environments. We also are planning to connect our agent using MCP with GitHub to automatically set up repositories, and with an email sending platform to send generated invites / set up instructions.

## Tech Stack
- **Language**: Python 3.10+
- **LLM**: Google Gemini 3.1 Flash Lite (free tier)
- **Embeddings**: Google Embedding 1 (free tier)
- **Vector Database**: ChromaDB
- **Orchestration**: LangChain
- **UI**: Streamlit
- **Data Models**: Pydantic
- **GitHub Integration**: PyGithub

## Project Structure
```
├── app.py                          # Main Streamlit entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── knowledge_base/                 # RAG knowledge base (12 documents)
│   ├── 01_ml_workshop_syllabus_template.md
│   ├── 02_web_dev_bootcamp_syllabus_template.md
│   ├── 03_opengl_cpp_setup_guide.md
│   ├── 04_ml_environment_setup_guide.md
│   ├── 05_docker_kubernetes_setup_guide.md
│   ├── 06_venue_university_lecture_hall.md
│   ├── 07_venue_corporate_training_room.md
│   ├── 08_venue_coworking_event_space.md
│   ├── 09_cloud_deployment_workshop_template.md
│   ├── 10_hackathon_workshop_scheduling_guide.md
│   ├── 11_accessibility_standards_guide.md
│   └── 12_api_framework_workshop_template.md
├── src/
│   ├── config.py                   # Configuration and environment variables
│   ├── rag/                        # RAG pipeline
│   │   ├── document_loader.py      # Knowledge base document ingestion
│   │   ├── vector_store.py         # ChromaDB vector store management
│   │   └── retriever.py            # Semantic retrieval functions
│   ├── memory/                     # Event context memory
│   │   └── event_state.py          # Event State Object (Pydantic models)
│   ├── workflow/                   # Agentic workflow orchestration
│   │   ├── prompts.py              # LLM prompt templates for each stage
│   │   └── controller.py           # Workflow controller (5-stage pipeline)
│   ├── output/                     # Structured output generation
│   │   ├── curriculum_generator.py # Markdown curriculum bundle generator
│   │   └── checklist_generator.py  # JSON coordination checklist generator
│   ├── integrations/               # External service integrations
│   │   └── github_publisher.py     # GitHub repository creation and file push
│   └── ui/                         # User interface
│       └── streamlit_app.py        # Streamlit web application
├── scripts/
│   └── build_vector_store.py       # Standalone vector store builder
├── tests/
│   ├── test_event_state.py         # Event State Object tests
│   └── test_output_generators.py   # Output generator tests
└── output_artifacts/               # Generated workshop deliverables (gitignored)
```

## Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd project-phase-1-group-3-1
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your API keys:
   ```
   GOOGLE_API_KEY=your_key_here
   GITHUB_TOKEN=your_token_here   # optional — only needed for GitHub export
   RESEND_API_KEY=your_key_here   # optional — only needed for emailing schedules
   RESEND_FROM_EMAIL="EventOps AI <noreply@mail.study-share.app>" # optional — defaults to this exact address
   ```
   - See the **Getting API Keys** section below for instructions on both keys.

4. **Build the knowledge base vector store:**
   ```bash
   python scripts/build_vector_store.py
   ```

5. **Run the application:**
   ```bash
   streamlit run app.py
   ```
   or:
   ```bash
   python -m streamlit run app.py
   ```

## Getting API Keys

### Google Gemini API Key (required)

> All Google accounts currently have access to a free tier API key, with a variety of Gemini and Gemma models.
> Each of these have rate limits corresponding to how powerful each model is.
> For this project, Gemini 3.1 Flash Lite and Gemini Embedding 1 are used, since they have reasonable rate limits and power.

1. Go to: `https://aistudio.google.com/api-keys`
2. Sign in to your Google account if you haven't already.
3. Follow any setup steps it gives. (accept terms of service etc)
4. On the right side of the page, there will be an option to copy the API key (copy icon), next to "Set up billing".
    - Click to copy.
    - Paste into the `.env` file: `GOOGLE_API_KEY=your_key_here`
5. Done!

> Documentation can be found at: `https://ai.google.dev/gemini-api/docs/quickstart`

### GitHub Personal Access Token (optional)

Only required if you want to use the **GitHub Repository Export** feature, which pushes the generated curriculum and checklist directly to a new GitHub repository.

1. Go to **GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)**
2. Click **Generate new token (classic)**
3. Give it a descriptive name (e.g. `EventOps AI`) and set an expiration
4. Under **Select scopes**, check only **`repo`** (full control of repositories) — no other scopes are needed
5. Click **Generate token** and copy it immediately (it is only shown once)
6. Paste it into your `.env` file: `GITHUB_TOKEN=ghp_yourTokenHere`

Once the token is set, a **Push to GitHub** button will appear on the completion screen after artifacts are generated. You can choose to make the repository private and/or mark it as a GitHub template repository.

### Resend API Key (optional)

Only required if you want to use the **Email Notifications** feature, which emails generated day-of schedules and GitHub links to attendees directly.

1. Go to [Resend API Keys](https://resend.com/api-keys)
2. Click **Create API Key**. Give it **Sending access**.
3. Copy it and paste it into your `.env` file as `RESEND_API_KEY=re_yourTokenHere`.
4. *Important*: For free accounts, you can only send test emails to your own registered email address. **To send emails to external recipients**, you must verify a domain at [resend.com/domains](https://resend.com/domains) and set your custom sender address in `.env`: `RESEND_FROM_EMAIL="Your Name <noreply@yourdomain.com>"`.
   
## Sample Data:
- Describe your workshop:
```txt
I'm organizing a full-day Cybersecurity Fundamentals bootcamp for 28 junior developers at a mid-sized tech company. We have a dedicated training room for 6 hours. Participants are comfortable with basic networking and Linux commands but have no security background. I want to cover threat modeling, hands-on CTF challenges, and an intro to penetration testing tools. The room has isolated lab machines with pre-configured VMs but no internet access
```
- Clarification:
```txt
Target date is March 28th, 9am to 3pm with a 1 hour lunch break so effectively 5 hours of content
roughly 1.5h threat modeling theory, 2h hands-on tools/labs, 1.5h CTF, 30min wrap-up/debrief
yes IT confirmed Nmap, Burp Suite and Metasploit are pre-installed on the VMs. no external targets needed, all labs are self-contained on the local network so no firewall exceptions required
already checked with IT, isolated lab VLAN supports all 28 users, no internet traffic so no throttling concerns
company is handling catering internally, boxed lunches delivered to the room. two 15min coffee breaks planned, one mid-morning and one mid-afternoon. no dietary flags raised yet but will confirm closer to the date
```

## Architecture

EventOps AI uses a **5-stage agentic workflow** exposed through a **7-step user interface**:

1. **Describe Your Workshop** — Free-text input of workshop details
2. **Review Extracted Details** — Review and correct the AI-extracted planning data (with correction loop)
3. **Interactive Clarification** — Generates targeted questions to fill information gaps (skippable)
4. **Module Decomposition** — Breaks topics into sequential learning modules using RAG-retrieved templates (with correction loop)
5. **Constraint Validation** — Audits the plan against venue/technical constraints, flags conflicts (with conflict dismissal and re-validation loop)
6. **Artifact Generation** — Produces deployment-ready Markdown curriculum + JSON coordination checklist
7. **Completion** — View, download, and export all generated artifacts and event state; optionally push to a new GitHub repository, and optionally send email schedules to attendees

Users can apply free-text corrections and re-run stages at steps 2, 4, and 5 without restarting the workflow. Individual conflicts can be dismissed with resolution notes.

All stages read from and write to a shared **Event State Object** (JSON), ensuring consistency across the pipeline.

## Generated Outputs

- **Curriculum Bundle (Markdown)**: Overview page, per-module pages, environment setup guide — all files include inline knowledge base citations `[Source: document_name]`
- **Coordination Checklist (JSON)**: Pre-event tasks, venue readiness checks, attendee communications, day-of run sheet, conflict flags
- **GitHub Repository** *(optional)*: All curriculum files and the checklist pushed to a new GitHub repo under `curriculum/` and root. Unresolved high/critical conflicts are automatically opened as GitHub Issues. Requires a `GITHUB_TOKEN` in `.env` — see **Getting API Keys** above.
- **Email Notifications** *(optional)*: Automatically email the generated curriculum schedule and GitHub repository link to a list of attendees. Requires a `RESEND_API_KEY` in `.env` and a verified sending domain.

## Running Tests
```bash
python tests/test_event_state.py
python tests/test_output_generators.py
```

---

[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/3lPW8z05)
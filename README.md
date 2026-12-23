# FlowPilot AI — Autonomous Multi-Agent AI Automation Platform

**HACKZENTRA 2026 · Problem Statement 04 (Agentic AI & Intelligent Automation)**  
Organized by **Innovation Hacks Global Ecosystem Pvt. Ltd.** on **HACKSYRA**  
Project Author: **Manish Kumar Ratnakar**

---

## Overview

**FlowPilot AI** is an enterprise-grade autonomous multi-agent platform that converts natural-language business instructions into verified, auditable, human-approved workflows. Unlike single-prompt chatbots, FlowPilot AI orchestrates **7 specialized LangGraph + Gemini agents** backed by deterministic **Pandas/OpenPyXL** analytics, **PostgreSQL/SQLAlchemy** persistence, **JWT + RBAC** security, **immutable audit logging**, and a **persistent Human-in-the-Loop (HITL) approval gate**.

### Core Safety Guarantee
No external email, report release, or downstream action executes autonomously. Every high-impact action pauses at **Step 7 (`awaiting_approval`)** inside PostgreSQL until a human reviewer inspects, optionally edits, and explicitly approves or rejects the deliverable. Moreover, **fake/mock AI responses are strictly disabled**: if `GEMINI_API_KEY` is missing, the backend fails closed with HTTP `503 Service Unavailable`.

---

## Multi-Agent Roster

| Step | Agent | Module | Responsibility |
|---:|---|---|---|
| 1 | **Orchestrator Agent** | `backend/app/agents/orchestrator.py` | Parses NL intent, assigns subtasks, scores risk level |
| 2 | **Research Agent** | `backend/app/agents/research.py` | Determines data requirements, extracts PDF/DOCX/CSV context |
| 3 | **Data Analysis Agent** | `backend/app/agents/data_analysis.py` | Executes deterministic Pandas KPIs + Gemini insight synthesis |
| 4 | **Planning Agent** | `backend/app/agents/planning.py` | Builds prioritized DAG steps, dependencies, effort & success metrics |
| 5 | **Communication Agent** | `backend/app/agents/communication.py` | Drafts executive summary, Markdown report & leadership email |
| 6 | **Monitoring Agent** | `backend/app/agents/monitoring.py` | Audits completeness, detects failures & triggers bounded retries |
| 7 | **HITL Approval Gate** | `backend/app/routers/approvals.py` | Human edits, approves, or rejects output with full audit log |
| 8 | **Execution Agent** | `backend/app/agents/execution.py` | Publishes report & dispatches email (only when approved) |

---

## Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS, JavaScript, Recharts, Lucide Icons
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SlowAPI Rate Limiting
- **AI & Orchestration:** LangGraph (`StateGraph`), LangChain Core, Gemini API (`langchain-google-genai`, configurable via `GEMINI_MODEL`)
- **Data & Document Intelligence:** Pandas, OpenPyXL, pypdf, python-docx
- **Database:** PostgreSQL 16 + SQLAlchemy 2.0 (SQLite supported for quick local smoke tests)
- **Security:** bcrypt password hashing, JWT Bearer tokens (`python-jose`), RBAC (`admin` / `manager` / `analyst`), SHA-256 upload hashing, extension/size limits, secret-scrubbing audit trail
- **Deployment:** Docker Compose, Render (`render.yaml`), Vercel (`vercel.json`)

*Note: Exact latest minor/patch dependency versions should be verified against PyPI/npm during fresh installs.*

---

## Quick Start (Local Development)

### 1. Configure Environment
```bash
cp .env.example .env
# Edit .env and set:
#   JWT_SECRET_KEY=<generate a strong random secret>
#   GEMINI_API_KEY=<your Google AI Studio Gemini API key>
#   DATABASE_URL=postgresql+psycopg2://flowpilot:flowpilot_secret@localhost:5432/flowpilot_db
```
Generate a secure JWT secret:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### 2. Option A — Docker Compose (Recommended)
```bash
docker compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API Docs (Swagger UI): `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/api/v1/health`

### 3. Option B — Manual Local Run
**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend (new terminal):**
```bash
cd frontend
npm install
npm run dev
```

---

## Running the HACKZENTRA 2026 Demo Scenario

1. Open `http://localhost:5173` and **Register** (the first account becomes `admin`).
2. Go to **Document Analysis** and upload `sample_data/q4_2026_sales_report.csv`.
3. Click **Run Pandas Analysis** to inspect instant deterministic KPIs (Net Revenue: ₹3.98 Cr, Profit Margin: 75.26%, Top Product: FlowPilot Enterprise License at 41.12% share).
4. Open **AI Agent Workspace** and submit the pre-loaded prompt:
   > *"Analyze my sales report, identify the top-performing products, prepare a business summary, and draft an email for management."*
5. Watch all 6 autonomous agents update live across the 8-step visual pipeline.
6. At **Step 7**, review/edit the drafted email subject, body, and recipient in the **Human-in-the-Loop** panel, add a reviewer note, and click **Approve & Execute Step 8**.
7. View the published report and email status under **Analytics & Reports**, step logs under **Execution History**, and the immutable trail under **Settings**.

---

## Running Tests
```bash
cd backend
pytest -v
```

---

## Documentation Index

- `docs/ARCHITECTURE.md` — System architecture, LangGraph DAG, sequence & ER diagrams
- `docs/API_DOCS.md` — Full REST & SSE endpoint reference
- `docs/DEPLOYMENT.md` — Docker, Render (Backend + Postgres), Vercel (Frontend) guide
- `docs/TESTING_REPORT.md` — Verified local checks + live E2E test matrix
- `docs/DEMO_VIDEO_SCRIPT.md` — 4-minute hackathon demo video script
- `docs/PITCH_DECK.md` — 10-slide HACKZENTRA 2026 presentation deck outline
- `docs/INNOVATION_AND_IMPACT.md` — Problem Statement 04 alignment, competitive advantages & impact

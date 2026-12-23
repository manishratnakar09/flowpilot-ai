# FlowPilot AI — System Architecture & Multi-Agent Design

## 1. High-Level System Architecture

```mermaid
flowchart TB
    U[Enterprise User / Reviewer] --> FE[React 18 + Tailwind + Recharts UI]
    FE -->|REST JSON + Bearer JWT| API[FastAPI Backend + SlowAPI Rate Limiter]
    API --> AUTH[Auth / JWT / RBAC Middleware]
    API --> DOCSVC[Document & Pandas Analytics Tools]
    API --> ORCH[LangGraph Multi-Agent Orchestrator]
    ORCH --> GEM[Gemini API - Structured Output]
    ORCH --> DB[(PostgreSQL 16 + SQLAlchemy 2.0)]
    API --> DB
    DOCSVC --> FS[(Validated Upload Storage)]
    ORCH --> HITL{Step 7: HITL Approval Gate}
    HITL -->|Approved| EXEC[Execution Agent]
    HITL -->|Rejected| AUDIT[(Audit Logs)]
    EXEC --> SMTP[SMTP Email Dispatch / Safe Log Mode]
    EXEC --> DB
    API --> AUDIT
```

## 2. Multi-Agent LangGraph Execution Workflow

```mermaid
flowchart LR
    S((START)) --> O[1. Orchestrator Agent]
    O --> R[2. Research Agent]
    R --> D[3. Data Analysis Agent<br/>Pandas + Gemini]
    D --> P[4. Planning Agent]
    P --> C[5. Communication Agent]
    C --> M[6. Monitoring Agent]
    M -->|Retryable gap & retries < max| C
    M -->|Healthy| G((Pause -> PostgreSQL<br/>awaiting_approval))
    G -->|Step 7: Human Approves| E[8. Execution Agent]
    G -->|Step 7: Human Rejects| X((Rejected / Logged))
    E --> F((COMPLETED))
```

## 3. Database Entity-Relationship Design (PostgreSQL)

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : owns
    USERS ||--o{ WORKFLOW_DEFINITIONS : designs
    USERS ||--o{ WORKFLOW_RUNS : triggers
    WORKFLOW_DEFINITIONS ||--o{ WORKFLOW_RUNS : instantiates
    DOCUMENTS ||--o{ WORKFLOW_RUNS : grounds
    WORKFLOW_RUNS ||--o{ AGENT_TASKS : spawns
    WORKFLOW_RUNS ||--o{ EXECUTION_LOGS : emits
    WORKFLOW_RUNS ||--o{ APPROVAL_REQUESTS : pauses_for
    WORKFLOW_RUNS ||--o{ BUSINESS_REPORTS : produces
    WORKFLOW_RUNS ||--o{ EMAIL_DRAFTS : drafts
    USERS ||--o{ AUDIT_LOGS : performs
```

## 4. Module Boundaries

- **`app/core/`**: Security (`bcrypt`, JWT, RBAC), rate limiting (`slowapi`), secret-scrubbing audit logger.
- **`app/tools/`**: Grounded, side-effect-isolated tools (`data_tools.py`, `document_tools.py`, `email_tools.py`, `llm_client.py`).
- **`app/agents/`**: Pure agent node functions operating over `FlowPilotState` (`TypedDict`) with strict Pydantic structured outputs.
- **`app/orchestration/`**: Compiled `pre_approval_graph` (6 agents + conditional retry) and `execution_graph` (post-approval Step 8).
- **`app/routers/`**: REST + SSE API routes partitioned by domain.
- **`frontend/src/pages/`**: 10 responsive enterprise pages supporting dark/light themes.

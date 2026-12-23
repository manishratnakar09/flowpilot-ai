# FlowPilot AI — API Documentation

Base URL: `/api/v1` (Interactive OpenAPI Swagger available at `/docs`).

## Authentication
All protected routes require header:
`Authorization: Bearer <access_token>`

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | Public | DB connection, Gemini readiness, model & SMTP status |
| `POST` | `/auth/register` | Public | Register account (1st user becomes `admin`; subsequent default to `analyst`/`manager`) |
| `POST` | `/auth/login` | Public | Authenticate and issue JWT Bearer token |
| `GET` | `/auth/me` | Bearer | Current authenticated user profile |
| `POST` | `/documents/upload` | Bearer | Upload `.csv`, `.xlsx`, `.pdf`, `.docx`, `.txt`, `.md` (size & ext validated) |
| `GET` | `/documents` | Bearer | List user-owned uploaded documents |
| `GET` | `/documents/{doc_id}/analyze` | Bearer | Deterministic Pandas KPIs, top products, trends & anomalies |
| `DELETE` | `/documents/{doc_id}` | Bearer | Delete document record & disk file |
| `GET` | `/workflows/definitions` | Bearer | List saved drag-and-drop workflow builder definitions |
| `POST` | `/workflows/definitions` | Bearer | Persist workflow nodes & edges JSON |
| `DELETE` | `/workflows/definitions/{wf_id}` | Bearer | Delete workflow definition |
| `POST` | `/workflows/run` | Bearer | Queue real LangGraph + Gemini run (`503` if `GEMINI_API_KEY` absent) |
| `GET` | `/workflows/runs` | Bearer | List execution history (Admin sees all) |
| `GET` | `/workflows/runs/{run_id}` | Bearer | Full state snapshot, step logs & approval payload |
| `GET` | `/workflows/runs/{run_id}/stream` | Bearer | SSE live event stream for workflow updates |
| `GET` | `/tasks` | Bearer | List agent/manual tasks (`?status=`, `?agent_name=`) |
| `POST` | `/tasks` | Bearer | Create manual task |
| `PATCH` | `/tasks/{task_id}` | Bearer | Update status, priority, or description |
| `DELETE` | `/tasks/{task_id}` | Bearer | Delete task |
| `GET` | `/approvals` | Bearer | List HITL approval requests |
| `POST` | `/approvals/{id}/decide` | Bearer | Approve (optionally edit email) to run Step 8, or Reject safely |
| `GET` | `/analytics/overview` | Bearer | Live dashboard KPIs, agent task latency & status pie data |
| `GET` | `/analytics/reports` | Bearer | List finalized executive business reports |
| `GET` | `/analytics/email-drafts` | Bearer | List generated email drafts & dispatch statuses |
| `GET` | `/admin/audit-logs` | Bearer | Security audit logs (scoped to actor unless `admin`) |
| `GET` | `/admin/users` | Admin | List all workspace users |

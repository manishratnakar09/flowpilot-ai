# FlowPilot AI — Testing & Verification Report

## A. Verified Automated Checks Executed During Build

| Check | Scope | Result |
|---|---|---|
| Python AST Syntax Verification | All 42 `.py` modules (backend + tests) | **42 / 42 PASS** |
| JSON Config Validation | `vercel.json`, `frontend/package.json` | **PASS** |
| Deterministic Sales CSV Analysis | `sample_data/q4_2026_sales_report.csv` (120 rows) | **PASS** |
| Excel (`.xlsx`) Roundtrip Parity | Converted CSV → XLSX → `analyze_business_dataset()` | **PASS** |
| Document Metadata Extractor | Row count, column headers, preview extraction | **PASS** |
| Upload Security Guard | Rejected disallowed `.exe` extension | **PASS** |
| HITL Email Gate Guard | Blocked dispatch (`PermissionError`) when unapproved | **PASS** |
| Safe Log-Only Dispatch Mode | Verified `smtp_disabled_logged` when `SMTP_ENABLED=false` | **PASS** |
| Audit Log Secret Scrubber | Redacted `GEMINI_API_KEY` & `password` fields | **PASS** |

### Verified Sample Dataset Metrics (`sample_data/q4_2026_sales_report.csv`)
- Total Rows: **120** (Active: **118**, Refunded/Excluded: **2 / 1.7%**)
- Net Revenue: **₹3,97,83,960.00 (₹3.98 Cr)** | Gross incl. Refunds: **₹4,02,71,640.00**
- Net Profit: **₹2,99,41,964.46 (₹2.99 Cr)** | Profit Margin: **75.26%**
- Units Sold: **681** | Average Order Value: **₹3,37,152.20**
- Top Product: **FlowPilot Enterprise License** — ₹1,63,57,700 (95 units, **41.12%** share)
- #2 Product: **Data Connector Suite** — ₹63,74,900 (194 units, **16.02%** share)
- #3 Product: **AI Compliance Add-on** — ₹50,64,480 (111 units, **12.73%** share)
- Top Region: **West India** (₹1,21,05,280 / **30.43%**), followed by **South India** (₹87,05,450 / **21.88%**)
- Detected Anomalies: **12 IQR high-value outliers (> ₹7,30,575.00)** and **2 refunded orders**

## B. Tests Pending Live Environment (Run With Your Credentials)

*These require `pip install -r backend/requirements.txt`, `npm install`, PostgreSQL, and a live `GEMINI_API_KEY`.*

| Test Suite / Flow | Command | What It Verifies |
|---|---|---|
| Full Backend Pytest | `cd backend && pytest -v` | `test_data_tools`, `test_security`, `test_graph_wiring`, `test_api_smoke` |
| Frontend Production Build | `cd frontend && npm run build` | Vite/Tailwind bundle compilation |
| Live Multi-Agent E2E Run | Trigger demo prompt via `/workspace` | All 6 Gemini + LangGraph agents → HITL pause → Approval → Step 8 report + email |
| Live SMTP Delivery | Set `SMTP_ENABLED=true` with test inbox | Real email dispatch strictly post-approval |

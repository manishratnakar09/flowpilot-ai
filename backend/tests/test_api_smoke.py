import os
from pathlib import Path
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_smoke.db"
os.environ["GEMINI_API_KEY"] = ""  # verify strict fail-closed when missing

from app.main import app  # noqa: E402
from app.database import init_db  # noqa: E402

SAMPLE_CSV = Path(__file__).resolve().parents[2] / "sample_data" / "q4_2026_sales_report.csv"


def test_end_to_end_auth_upload_and_fail_closed_llm():
    init_db()
    client = TestClient(app)

    # Health check
    h = client.get("/api/v1/health")
    assert h.status_code == 200
    assert h.json()["database_connected"] is True

    # Register user
    reg = client.post("/api/v1/auth/register", json={
        "full_name": "Smoke Tester",
        "email": "smoke@flowpilot.ai",
        "password": "StrongPassword123!",
        "organization": "FlowPilot Test",
    })
    assert reg.status_code in {201, 409}

    login = client.post("/api/v1/auth/login", json={
        "email": "smoke@flowpilot.ai",
        "password": "StrongPassword123!",
    })
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Upload CSV & run deterministic Pandas preview
    with open(SAMPLE_CSV, "rb") as f:
        up = client.post("/api/v1/documents/upload", headers=headers, files={"file": ("q4_2026_sales_report.csv", f, "text/csv")})
    assert up.status_code == 201
    doc_id = up.json()["id"]

    ana = client.get(f"/api/v1/documents/{doc_id}/analyze", headers=headers)
    assert ana.status_code == 200
    assert ana.json()["kpis"]["total_rows"] == 120

    # Verify fail-closed 503 when GEMINI_API_KEY is absent (no fake AI responses!)
    run = client.post("/api/v1/workflows/run", headers=headers, json={
        "instruction": "Analyze my sales report, identify top-performing products, and draft an email for management.",
        "document_id": doc_id,
    })
    assert run.status_code == 503

import pytest
from app.core.security import create_access_token, hash_password, verify_password
from app.core.audit import _scrub
from app.tools.document_tools import validate_upload_extension
from app.tools.email_tools import dispatch_approved_email


def test_password_hashing_and_verify():
    pw = "StrongPass!2026"
    hashed = hash_password(pw)
    assert hashed != pw
    assert verify_password(pw, hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_jwt_token_creation():
    token = create_access_token("u-123", "test@flowpilot.ai", "analyst")
    assert isinstance(token, str) and len(token.split(".")) == 3


def test_audit_scrubs_secrets():
    cleaned = _scrub({"gemini_api_key": "secret123", "password": "abc", "note": "ok"})
    assert cleaned["gemini_api_key"] == "[REDACTED]"
    assert cleaned["password"] == "[REDACTED]"
    assert cleaned["note"] == "ok"


def test_upload_extension_guard():
    assert validate_upload_extension("report.csv") == ".csv"
    assert validate_upload_extension("deck.PDF") == ".pdf"
    with pytest.raises(ValueError):
        validate_upload_extension("malware.exe")


def test_email_dispatch_blocked_without_hitl():
    with pytest.raises(PermissionError):
        dispatch_approved_email("ceo@company.com", "Test", "Body", approval_verified=False)

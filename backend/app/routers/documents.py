import uuid
from typing import List
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.audit import log_audit_event
from app.core.security import get_current_user
from app.database import get_db
from app.models.entities import Document, User
from app.schemas.api_schemas import DocumentResponse
from app.tools.data_tools import analyze_business_dataset
from app.tools.document_tools import (
    compute_sha256, extract_document_metadata_and_text, validate_upload_extension
)

router = APIRouter(prefix="/documents", tags=["Documents & Data"])


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    safe_name = Path(file.filename or "upload.txt").name
    try:
        ext = validate_upload_extension(safe_name)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds max limit of {settings.MAX_UPLOAD_MB} MB.")

    stored_name = f"{uuid.uuid4()}{ext}"
    stored_path = settings.upload_path / stored_name
    stored_path.write_bytes(content)

    try:
        meta = extract_document_metadata_and_text(str(stored_path))
    except Exception as exc:
        stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"Failed to parse uploaded file: {exc}")

    doc = Document(
        owner_id=current_user.id,
        filename=safe_name,
        stored_path=str(stored_path),
        file_type=meta["file_type"],
        size_bytes=len(content),
        row_count=meta["row_count"],
        columns_json=meta["columns"],
        extracted_preview=meta["extracted_text"],
        sha256_hash=compute_sha256(content),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    log_audit_event(
        db,
        action="document.upload",
        resource_type="document",
        resource_id=doc.id,
        actor=current_user,
        ip_address=request.client.host if request.client else None,
        details={"filename": safe_name, "type": meta["file_type"], "size_bytes": len(content)},
    )
    return DocumentResponse.model_validate(doc)


@router.get("", response_model=List[DocumentResponse])
def list_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = (
        db.query(Document)
        .filter(Document.owner_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )
    return [DocumentResponse.model_validate(d) for d in docs]


@router.get("/{doc_id}/analyze")
def preview_tabular_analysis(
    doc_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Deterministic Pandas analysis preview for uploaded CSV/Excel files (works even before LLM run)."""
    doc = db.query(Document).filter(Document.id == doc_id, Document.owner_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    if doc.file_type not in {"csv", "xlsx"}:
        raise HTTPException(status_code=400, detail="Statistical preview is available only for CSV and Excel files.")
    return analyze_business_dataset(doc.stored_path)


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    doc_id: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == doc_id, Document.owner_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    Path(doc.stored_path).unlink(missing_ok=True)
    db.delete(doc)
    db.commit()
    log_audit_event(
        db,
        action="document.delete",
        resource_type="document",
        resource_id=doc_id,
        actor=current_user,
        ip_address=request.client.host if request.client else None,
    )

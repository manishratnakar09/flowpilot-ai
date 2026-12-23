import hashlib
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd
from pypdf import PdfReader
from docx import Document as DocxDocument

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".pdf", ".docx", ".txt", ".md"}


def validate_upload_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
        )
    return ext


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract_document_metadata_and_text(file_path: str, max_chars: int = 8000) -> Dict[str, Any]:
    path = Path(file_path)
    ext = path.suffix.lower()
    row_count: Optional[int] = None
    columns: Optional[List[str]] = None
    text_preview = ""

    if ext == ".csv":
        df = pd.read_csv(path)
        row_count = int(len(df))
        columns = [str(c) for c in df.columns]
        text_preview = f"CSV Columns ({len(columns)}): {', '.join(columns)}\nRows: {row_count}\n\n"
        text_preview += df.head(12).to_string(index=False)
    elif ext == ".xlsx":
        df = pd.read_excel(path, engine="openpyxl")
        row_count = int(len(df))
        columns = [str(c) for c in df.columns]
        text_preview = f"Excel Columns ({len(columns)}): {', '.join(columns)}\nRows: {row_count}\n\n"
        text_preview += df.head(12).to_string(index=False)
    elif ext == ".pdf":
        reader = PdfReader(str(path))
        chunks = []
        for idx, page in enumerate(reader.pages[:20]):
            chunks.append(f"--- Page {idx + 1} ---\n" + (page.extract_text() or ""))
        text_preview = "\n".join(chunks)
    elif ext == ".docx":
        doc = DocxDocument(str(path))
        text_preview = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    elif ext in {".txt", ".md"}:
        text_preview = path.read_text(encoding="utf-8", errors="replace")

    return {
        "file_type": ext.lstrip("."),
        "row_count": row_count,
        "columns": columns,
        "extracted_text": text_preview[:max_chars],
    }

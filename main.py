
import os
import re
import sqlite3
import uuid
from collections import Counter
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import fitz
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"
DB_PATH = DATA_DIR / "researchmate.db"

MAX_FILE_SIZE = 20 * 1024 * 1024
MAX_PDF_PAGES = 500

DATA_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                filename TEXT NOT NULL,
                authors TEXT DEFAULT '',
                year TEXT DEFAULT '',
                abstract TEXT DEFAULT '',
                full_text TEXT NOT NULL,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="ResearchMate API",
    description="Open-source AI research paper assistant",
    version="1.0.0",
    lifespan=lifespan
)


def row_to_dict(row, include_text=False):
    if row is None:
        return None

    result = dict(row)

    if not include_text:
        result.pop("full_text", None)

    return result


def extract_pdf_text(pdf_bytes):
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception:
        raise HTTPException(400, "The uploaded file is not a valid PDF.")

    try:
        if document.page_count > MAX_PDF_PAGES:
            raise HTTPException(
                400,
                f"PDF exceeds the {MAX_PDF_PAGES}-page limit."
            )

        pages = [page.get_text() for page in document]
        text = "\n".join(pages).strip()

        if len(text) < 50:
            raise HTTPException(
                422,
                "No readable text found. Scanned PDFs require OCR."
            )

        return text

    finally:
        document.close()


def summarize_text(text, sentence_limit=5):
    """Create an extractive summary using sentence frequency scoring."""

    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [
        s.strip() for s in sentences
        if len(s.split()) >= 8
    ]

    if not sentences:
        return "Not enough readable text to generate a summary."

    stop_words = {
        "the", "and", "for", "that", "with", "this", "from",
        "are", "was", "were", "have", "has", "had", "been",
        "into", "their", "there", "these", "those", "which",
        "while", "where", "when", "what", "will", "would",
        "could", "should", "than", "then", "also", "such",
        "using", "used", "use", "can", "may", "might",
        "our", "its", "they", "them", "but", "not", "all"
    }

    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    frequencies = Counter(
        word for word in words if word not in stop_words
    )

    if not frequencies:
        return "Not enough meaningful text to summarize."

    maximum = max(frequencies.values())

    scores = []

    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(
            r'\b[a-zA-Z]{3,}\b',
            sentence.lower()
        )

        score = sum(
            frequencies[word] / maximum
            for word in sentence_words
            if word not in stop_words
        )

        score /= max(len(sentence_words), 1)

        scores.append((index, score, sentence))

    best = sorted(
        scores,
        key=lambda item: item[1],
        reverse=True
    )[:sentence_limit]

    best.sort(key=lambda item: item[0])

    return " ".join(item[2] for item in best)


class NotesRequest(BaseModel):
    notes: str = Field(default="", max_length=20000)


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "ResearchMate",
        "version": "1.0.0"
    }


@app.post("/api/papers", status_code=201)
async def upload_paper(file: UploadFile = File(...)):
    filename = Path(file.filename or "paper.pdf").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    pdf_bytes = await file.read(MAX_FILE_SIZE + 1)

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(413, "PDF must be smaller than 20 MB.")

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(400, "Invalid PDF file signature.")

    text = extract_pdf_text(pdf_bytes)

    title = Path(filename).stem.replace("_", " ").replace("-", " ")

    # Use the first meaningful extracted line as a better title.
    first_lines = [
        line.strip()
        for line in text.splitlines()
        if len(line.strip()) > 8
    ]

    if first_lines:
        title = first_lines[0][:200]

    year_match = re.search(
        r'\b(?:19|20)\d{2}\b',
        text[:5000]
    )

    year = year_match.group(0) if year_match else ""

    created_at = datetime.now(timezone.utc).isoformat()

    with connect_db() as conn:
        cursor = conn.execute("""
            INSERT INTO papers
            (title, filename, year, full_text, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (title, filename, year, text, created_at))

        paper_id = cursor.lastrowid
        conn.commit()

    return {
        "message": "Paper uploaded successfully.",
        "id": paper_id,
        "title": title,
        "filename": filename,
        "word_count": len(text.split())
    }


@app.get("/api/papers")
def get_papers(q: str = ""):
    with connect_db() as conn:
        if q.strip():
            search = f"%{q.strip()}%"
            rows = conn.execute("""
                SELECT id, title, filename, authors, year,
                       abstract, notes, created_at
                FROM papers
                WHERE title LIKE ?
                   OR authors LIKE ?
                   OR abstract LIKE ?
                   OR full_text LIKE ?
                ORDER BY created_at DESC
            """, (search, search, search, search)).fetchall()
        else:
            rows = conn.execute("""
                SELECT id, title, filename, authors, year,
                       abstract, notes, created_at
                FROM papers
                ORDER BY created_at DESC
            """).fetchall()

    return [row_to_dict(row) for row in rows]


@app.get("/api/papers/{paper_id}")
def get_paper(paper_id: int):
    with connect_db() as conn:
        row = conn.execute(
            "SELECT * FROM papers WHERE id = ?",
            (paper_id,)
        ).fetchone()

    if not row:
        raise HTTPException(404, "Paper not found.")

    result = row_to_dict(row, include_text=True)
    result["word_count"] = len(result["full_text"].split())

    return result


@app.post("/api/papers/{paper_id}/summarize")
def summarize_paper(paper_id: int):
    with connect_db() as conn:
        row = conn.execute(
            "SELECT full_text FROM papers WHERE id = ?",
            (paper_id,)
        ).fetchone()

    if not row:
        raise HTTPException(404, "Paper not found.")

    return {
        "paper_id": paper_id,
        "summary": summarize_text(row["full_text"]),
        "method": "Extractive NLP"
    }


@app.put("/api/papers/{paper_id}/notes")
def save_notes(paper_id: int, request: NotesRequest):
    with connect_db() as conn:
        cursor = conn.execute(
            "UPDATE papers SET notes = ? WHERE id = ?",
            (request.notes, paper_id)
        )
        conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(404, "Paper not found.")

    return {"message": "Notes saved successfully."}


@app.delete("/api/papers/{paper_id}")
def delete_paper(paper_id: int):
    with connect_db() as conn:
        cursor = conn.execute(
            "DELETE FROM papers WHERE id = ?",
            (paper_id,)
        )
        conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(404, "Paper not found.")

    return {"message": "Paper deleted successfully."}


@app.get("/api/papers/{paper_id}/citation")
def get_citation(paper_id: int):
    with connect_db() as conn:
        row = conn.execute(
            "SELECT title, authors, year FROM papers WHERE id = ?",
            (paper_id,)
        ).fetchone()

    if not row:
        raise HTTPException(404, "Paper not found.")

    authors = row["authors"] or "Author unknown"
    year = row["year"] or "n.d."

    citation = f"{authors} ({year}). {row['title']}."

    return {"citation": citation}


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

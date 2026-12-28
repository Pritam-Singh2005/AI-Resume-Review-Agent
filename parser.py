"""Turn an uploaded resume into plain text and split it into sections."""
import io

from docx import Document
from pypdf import PdfReader

HEADINGS = {
    "summary": ["summary", "objective", "profile", "about me"],
    "experience": ["experience", "work experience", "employment", "internships", "internship"],
    "projects": ["projects", "academic projects", "personal projects"],
    "skills": ["skills", "technical skills", "key skills"],
    "education": ["education", "academics"],
    "certifications": ["certifications", "certificates", "achievements"],
}


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        # Many resume templates keep their content inside tables.
        lines += [c.text for t in doc.tables for row in t.rows for c in row.cells]
        return "\n".join(lines)
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    raise ValueError("Please upload a PDF, DOCX or TXT file.")


def split_sections(text: str) -> dict:
    """Lines before the first known heading go under 'header'."""
    sections = {"header": []}
    current = "header"
    for line in text.splitlines():
        key = line.strip().lower().rstrip(":")
        match = next((name for name, words in HEADINGS.items() if key in words), None)
        if match:
            current = match
            sections.setdefault(current, [])
        elif line.strip():
            sections[current].append(line.strip())
    return {name: "\n".join(lines) for name, lines in sections.items() if lines}

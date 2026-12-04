import re
from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = {
    "Programming": ["python", "java", "javascript", "typescript", "c++", "c#", "sql", "r", "go", "bash"],
    "AI and Data": ["machine learning", "deep learning", "artificial intelligence", "nlp", "natural language processing", "generative ai", "llm", "large language model", "rag", "retrieval augmented generation", "prompt engineering", "computer vision", "tensorflow", "pytorch", "scikit-learn", "sklearn", "pandas", "numpy", "data analysis", "data science", "statistics", "feature engineering", "model evaluation", "classification", "regression", "transformers", "embeddings"],
    "Backend and APIs": ["spring boot", "spring", "rest api", "rest apis", "api development", "fastapi", "flask", "django", "node.js", "express", "microservices", "jwt", "authentication"],
    "Databases and Cloud": ["mysql", "postgresql", "oracle", "mongodb", "redis", "sqlite", "aws", "azure", "gcp", "docker", "kubernetes"],
    "Tools and Practices": ["git", "github", "linux", "testing", "unit testing", "agile", "communication", "problem solving", "data structures", "object-oriented programming", "oop"]
}


def extract_text(filename: str, content: bytes) -> str:
    """Extract plain text from .txt, .pdf, or .docx uploaded content."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        return content.decode("utf-8", errors="replace")
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        document = Document(BytesIO(content))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            parts.extend(cell.text for row in table.rows for cell in row.cells)
        return "\n".join(parts)
    raise ValueError("Supported resume file types are .txt, .pdf, and .docx.")


def _has_phrase(text: str, phrase: str) -> bool:
    # Use word boundaries while allowing common separators in multiword phrases.
    escaped = re.escape(phrase.lower()).replace(r"\ ", r"\s+")
    return re.search(r"(?<!\w)" + escaped + r"(?!\w)", text.lower()) is not None


def find_skills(text: str) -> dict[str, list[str]]:
    found = {}
    for category, terms in SKILLS.items():
        matches = [term for term in terms if _has_phrase(text, term)]
        if matches:
            found[category] = sorted(matches)
    return found


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def analyze_texts(resume_text: str, job_text: str) -> dict:
    resume_text = resume_text.strip()
    job_text = job_text.strip()
    if len(resume_text) < 30:
        raise ValueError("Please provide more resume text (at least 30 characters).")
    if len(job_text) < 30:
        raise ValueError("Please provide more job description text (at least 30 characters).")

    # Word and character n-grams help match both phrases and spelling variants.
    vectorizer = TfidfVectorizer(
        stop_words="english", ngram_range=(1, 2), sublinear_tf=True,
        max_features=20000, strip_accents="unicode"
    )
    try:
        vectors = vectorizer.fit_transform([resume_text, job_text])
        similarity = float(cosine_similarity(vectors[0], vectors[1])[0, 0])
    except ValueError:
        similarity = 0.0

    resume_skills = find_skills(resume_text)
    job_skills = find_skills(job_text)
    resume_terms = {term for terms in resume_skills.values() for term in terms}
    job_terms = {term for terms in job_skills.values() for term in terms}
    matched = sorted(job_terms & resume_terms)
    missing = sorted(job_terms - resume_terms)
    coverage = len(matched) / len(job_terms) if job_terms else None
    score = round(100 * (0.65 * similarity + 0.35 * coverage)) if coverage is not None else round(100 * similarity)

    evidence = {}
    sentences = _sentences(resume_text)
    for term in matched:
        snippet = next((s for s in sentences if _has_phrase(s, term)), None)
        if snippet:
            evidence[term] = snippet[:260] + ("…" if len(snippet) > 260 else "")

    return {
        "score": max(0, min(100, score)),
        "similarity": round(similarity * 100),
        "coverage": round(coverage * 100) if coverage is not None else None,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "evidence": evidence,
    }

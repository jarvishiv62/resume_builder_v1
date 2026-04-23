"""
Pydantic schemas for all FastAPI request/response models.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# ─── Health ──────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    service: str


# ─── Keyword Extraction ──────────────────────────────────────────────────────

class KeywordExtractionRequest(BaseModel):
    text: str = Field(..., min_length=20, description="Job description text")
    max_keywords: int = Field(default=40, ge=5, le=100)


class KeywordExtractionResponse(BaseModel):
    keywords: List[str]
    count: int


# ─── LaTeX Parser ────────────────────────────────────────────────────────────

class LatexParseRequest(BaseModel):
    latex_content: str = Field(..., min_length=50, description="Raw LaTeX resume string")


class LatexParseResponse(BaseModel):
    sections: dict = Field(description="Section name → raw LaTeX content")
    plain_text_by_section: dict = Field(description="Section name → plain text")
    merged_plain_text: str = Field(description="All sections merged into a single plain text string")


# ─── ATS Score ───────────────────────────────────────────────────────────────

class ATSScoreRequest(BaseModel):
    resume_text: str = Field(..., description="Plain text extracted from resume (all sections merged)")
    jd_text: str = Field(..., description="Raw job description text")
    jd_keywords: Optional[List[str]] = Field(
        default=None,
        description="Pre-extracted JD keywords. If omitted, will be extracted automatically."
    )


class ATSScoreResponse(BaseModel):
    score: int = Field(description="ATS match score 0–100")
    matched_keywords: List[str]
    missing_keywords: List[str]
    total_jd_keywords: int

"""Pydantic schemas for all FastAPI endpoints."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    service: str

class KeywordExtractionRequest(BaseModel):
    text: str = Field(..., min_length=20)
    max_keywords: int = Field(default=40, ge=5, le=100)

class KeywordExtractionResponse(BaseModel):
    keywords: List[str]
    count: int

class LatexParseRequest(BaseModel):
    latex_content: str = Field(..., min_length=50)

class LatexParseResponse(BaseModel):
    sections: Dict[str, str]
    plain_text_by_section: Dict[str, str]
    merged_plain_text: str

class ATSScoreRequest(BaseModel):
    resume_text: str
    jd_text: str
    jd_keywords: Optional[List[str]] = None

class ATSScoreResponse(BaseModel):
    score: int
    keyword_score: int
    matched_keywords: List[str]
    missing_keywords: List[str]
    total_jd_keywords: int
    breakdown: Dict[str, Any] = {}

class DeepOptimizeRequest(BaseModel):
    latex_content: str = Field(..., min_length=100)
    job_description: str = Field(..., min_length=50)

class DeepOptimizeResponse(BaseModel):
    mode_used: str
    ats_score: int
    ats_score_before: int
    ats_score_delta: int
    keywords: Dict[str, List[str]]
    breakdown: Dict[str, Any]
    section_scores: Dict[str, Any]
    skill_gap: Dict[str, Any]
    bullet_analyses: List[Dict[str, Any]]
    suggestions: List[Dict[str, Any]]
    optimized_latex: str
    pass_rate: Dict[str, Any]
    job_title_confidence: Dict[str, Any]

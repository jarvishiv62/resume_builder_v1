"""
LaTeX Resume Optimizer — Python NLP Microservice
FastAPI service providing:
  POST /extract-keywords  — TF-IDF + RAKE keyword extraction
  POST /parse-latex       — Safe LaTeX section parser
  POST /ats-score         — ATS match score calculator
  GET  /health            — Health check
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from schemas.models import (
    KeywordExtractionRequest,
    KeywordExtractionResponse,
    LatexParseRequest,
    LatexParseResponse,
    ATSScoreRequest,
    ATSScoreResponse,
    HealthResponse,
)
from services.keyword_extractor import KeywordExtractor
from services.latex_parser import LatexParser
from services.ats_scorer import ATSScorer

# ─── App Init ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Resume Optimizer NLP Service",
    description="Non-AI NLP microservice for LaTeX resume optimization",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://laravel:8000"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

# ─── Service Instances ───────────────────────────────────────────────────────
keyword_extractor = KeywordExtractor()
latex_parser      = LatexParser()
ats_scorer        = ATSScorer()


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse)
def health():
    """Health check endpoint — used by Docker healthcheck."""
    return HealthResponse(status="ok", service="python-nlp")


@app.post("/extract-keywords", response_model=KeywordExtractionResponse)
def extract_keywords(request: KeywordExtractionRequest):
    """
    Extract keywords from job description text using TF-IDF + RAKE.
    Returns a ranked list of keywords up to max_keywords.
    """
    if not request.text or len(request.text.strip()) < 20:
        raise HTTPException(status_code=422, detail="Text is too short for keyword extraction.")

    try:
        keywords = keyword_extractor.extract(
            text=request.text,
            max_keywords=request.max_keywords,
        )
        return KeywordExtractionResponse(
            keywords=keywords,
            count=len(keywords),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Keyword extraction failed: {str(e)}")


@app.post("/parse-latex", response_model=LatexParseResponse)
def parse_latex(request: LatexParseRequest):
    """
    Parse a raw LaTeX resume string into named sections with plain text.
    """
    if not request.latex_content or len(request.latex_content.strip()) < 50:
        raise HTTPException(status_code=422, detail="LaTeX content is too short.")

    try:
        result = latex_parser.parse(request.latex_content)
        return LatexParseResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LaTeX parsing failed: {str(e)}")


@app.post("/ats-score", response_model=ATSScoreResponse)
def ats_score(request: ATSScoreRequest):
    """
    Calculate ATS match score between resume plain text and JD.
    Returns score, matched keywords, and missing keywords.
    """
    if not request.resume_text or not request.jd_text:
        raise HTTPException(status_code=422, detail="Both resume_text and jd_text are required.")

    try:
        # If jd_keywords not provided, extract them first
        jd_keywords = request.jd_keywords
        if not jd_keywords:
            jd_keywords = keyword_extractor.extract(request.jd_text, max_keywords=40)

        result = ats_scorer.score(
            resume_text=request.resume_text,
            jd_text=request.jd_text,
            jd_keywords=jd_keywords,
        )
        return ATSScoreResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ATS scoring failed: {str(e)}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)

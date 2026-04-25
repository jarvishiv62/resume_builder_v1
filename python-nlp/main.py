"""
LaTeX Resume Optimizer — Deep Non-AI NLP Microservice
Endpoints:
  POST /optimize      — Full deep optimization pipeline (main endpoint)
  POST /extract-keywords
  POST /parse-latex
  POST /ats-score
  GET  /health
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from schemas.models import (
    KeywordExtractionRequest, KeywordExtractionResponse,
    LatexParseRequest, LatexParseResponse,
    ATSScoreRequest, ATSScoreResponse,
    DeepOptimizeRequest, DeepOptimizeResponse,
    HealthResponse,
)
from services.keyword_extractor  import KeywordExtractor
from services.latex_parser       import LatexParser
from services.ats_scorer         import ATSScorer
from services.bullet_analyzer    import BulletAnalyzer
from services.latex_rewriter     import LatexRewriter
from services.skill_taxonomy_svc import SkillTaxonomyService
from services.section_analyzer   import SectionAnalyzer
from services.career_level       import (
    adapt_suggestions_for_level, get_ats_pass_rate,
    get_job_title_confidence, get_junior_section_weights
)

app = FastAPI(title="Resume Optimizer Deep NLP", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://laravel:8000"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

# Singletons
keyword_extractor  = KeywordExtractor()
latex_parser       = LatexParser()
ats_scorer         = ATSScorer()
bullet_analyzer    = BulletAnalyzer(domain="default")
latex_rewriter     = LatexRewriter(domain="default")
skill_taxonomy_svc = SkillTaxonomyService()
section_analyzer   = SectionAnalyzer()


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", service="python-nlp-deep")


@app.post("/extract-keywords", response_model=KeywordExtractionResponse)
def extract_keywords(request: KeywordExtractionRequest):
    if not request.text or len(request.text.strip()) < 20:
        raise HTTPException(status_code=422, detail="Text too short.")
    try:
        keywords = keyword_extractor.extract(request.text, request.max_keywords)
        return KeywordExtractionResponse(keywords=keywords, count=len(keywords))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/parse-latex", response_model=LatexParseResponse)
def parse_latex(request: LatexParseRequest):
    if not request.latex_content or len(request.latex_content.strip()) < 50:
        raise HTTPException(status_code=422, detail="LaTeX too short.")
    try:
        result = latex_parser.parse(request.latex_content)
        return LatexParseResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ats-score", response_model=ATSScoreResponse)
def ats_score(request: ATSScoreRequest):
    if not request.resume_text or not request.jd_text:
        raise HTTPException(status_code=422, detail="resume_text and jd_text required.")
    try:
        jd_keywords = request.jd_keywords or keyword_extractor.extract(request.jd_text)
        result = ats_scorer.score(
            resume_text=request.resume_text,
            jd_text=request.jd_text,
            jd_keywords=jd_keywords,
        )
        return ATSScoreResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/optimize", response_model=DeepOptimizeResponse)
def deep_optimize(request: DeepOptimizeRequest):
    """
    Full deep optimization pipeline:
    1. Parse LaTeX into sections
    2. Extract JD keywords (spaCy + RAKE + TF-IDF + bigrams)
    3. Skill gap analysis
    4. Bullet analysis (weak verb + passive + metric detection)
    5. Section quality scoring
    6. Deep multi-signal ATS scoring
    7. Rewrite LaTeX bullets + inject missing keywords
    8. Build prioritized suggestions
    9. Career level adaptation (junior)
    10. Compute ATS pass rate + job title confidence
    """
    try:
        # Step 1: Parse LaTeX
        parsed      = latex_parser.parse(request.latex_content)
        sections    = parsed["sections"]
        plain_by_sec = parsed["plain_text_by_section"]
        resume_text  = parsed["merged_plain_text"]

        # Step 2: Extract JD keywords
        jd_keywords = keyword_extractor.extract(request.job_description, max_keywords=50)

        # Step 3: Skill gap analysis
        skill_data  = skill_taxonomy_svc.analyze(resume_text, request.job_description, jd_keywords)

        # Step 4: Bullet analysis
        all_bullet_analyses: list[dict] = []
        bullet_by_section:   dict[str, list[dict]] = {}
        for sec_name, sec_latex in sections.items():
            if sec_name in ("experience", "projects", "work experience", "personal projects"):
                raw_bullets = bullet_analyzer.extract_bullets_from_latex(sec_latex)
                results     = bullet_analyzer.analyze_bullets(raw_bullets, sec_name)
                dicts       = [r.to_dict() for r in results]
                all_bullet_analyses.extend(dicts)
                bullet_by_section[sec_name] = dicts

        # Step 5: Section quality scoring
        section_scores = section_analyzer.analyze_all(
            sections, plain_by_sec, jd_keywords, bullet_by_section
        )

        # Step 6: Deep ATS scoring (BEFORE rewrite = original score)
        ats_result_before = ats_scorer.score(
            resume_text=resume_text,
            jd_text=request.job_description,
            jd_keywords=jd_keywords,
            skill_score=skill_data["skill_score"],
            bullet_analyses=all_bullet_analyses,
            section_scores=section_scores,
        )
        score_before = ats_result_before["score"]

        # Step 7: Rewrite LaTeX
        optimized_latex, applied_changes = latex_rewriter.rewrite(
            latex=request.latex_content,
            missing_keywords=ats_result_before["missing_keywords"],
            bullet_analyses=all_bullet_analyses,
            sections=sections,
        )

        # Step 8: Re-score after rewrite for delta
        rewritten_plain = latex_parser.parse(optimized_latex)["merged_plain_text"]
        ats_result_after = ats_scorer.score(
            resume_text=rewritten_plain,
            jd_text=request.job_description,
            jd_keywords=jd_keywords,
            skill_score=skill_data["skill_score"],
            bullet_analyses=all_bullet_analyses,
            section_scores=section_scores,
        )
        score_after = ats_result_after["score"]

        # Step 9: Build + prioritize suggestions
        skill_suggestions  = skill_taxonomy_svc.build_skill_gap_suggestions(
            skill_data["coverage_by_category"]
        )
        bullet_suggestions = [
            {
                "type":         "Rewrite",
                "section":      b["section"].title(),
                "original":     b["original"],
                "suggested":    b["rewritten"],
                "impact":       b["impact_score"],
                "issues":       b["issues"],
                "change_color": "purple",
            }
            for b in all_bullet_analyses if b.get("issues")
        ]
        all_suggestions = applied_changes + skill_suggestions + bullet_suggestions
        # Deduplicate by original+section
        seen = set()
        unique_suggestions = []
        for s in all_suggestions:
            key = (s.get("original",""), s.get("section",""))
            if key not in seen:
                seen.add(key)
                unique_suggestions.append(s)

        # Step 10: Career level adaptation
        adapted_suggestions = adapt_suggestions_for_level(
            unique_suggestions, section_scores, all_bullet_analyses
        )

        # Metrics
        pass_rate        = get_ats_pass_rate(score_after)
        job_confidence   = get_job_title_confidence(resume_text, request.job_description)

        return DeepOptimizeResponse(
            mode_used="non-ai",
            ats_score=score_after,
            ats_score_before=score_before,
            ats_score_delta=score_after - score_before,
            keywords={
                "matched": ats_result_after["matched_keywords"],
                "missing": ats_result_after["missing_keywords"],
            },
            breakdown=ats_result_after["breakdown"],
            section_scores={k: v for k, v in section_scores.items()},
            skill_gap={
                "coverage_by_category": skill_data["coverage_by_category"],
                "missing_categories":   skill_data["missing_categories"],
            },
            bullet_analyses=all_bullet_analyses,
            suggestions=adapted_suggestions[:20],
            optimized_latex=optimized_latex,
            pass_rate=pass_rate,
            job_title_confidence=job_confidence,
        )

    except Exception as e:
        import traceback
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}\n{traceback.format_exc()}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)

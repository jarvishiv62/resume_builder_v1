"""
Career level detection and suggestion adapter.
Junior mode (0-2 yrs): focuses on projects, education, internships,
transferable skills. Adjusts scoring weights and suggestion text accordingly.
"""

import re


CAREER_LEVEL = "junior"   # Hardcoded per user choice


def adapt_suggestions_for_level(
    suggestions:  list[dict],
    section_scores: dict,
    bullet_analyses: list[dict],
) -> list[dict]:
    """
    Adapts suggestions for junior-level candidates:
    - Promotes Projects section improvements
    - Emphasizes transferable skills over years of experience
    - Adds junior-specific guidance messages
    """
    adapted = []

    for suggestion in suggestions:
        s = suggestion.copy()

        # Boost projects-related suggestions for juniors
        if s.get("section", "").lower() in ("projects", "education"):
            s["impact"] = min(100, s.get("impact", 0) + 20)
            s["junior_priority"] = True
        else:
            s["junior_priority"] = False

        # Reframe experience-heavy language for juniors
        suggested = s.get("suggested", "")
        suggested = suggested.replace("years of experience", "hands-on experience")
        suggested = suggested.replace("led a team", "contributed to a team")
        suggested = suggested.replace("managed engineers", "collaborated with engineers")
        s["suggested"] = suggested

        adapted.append(s)

    # Add junior-specific meta suggestions
    has_projects = any(
        s.get("section", "").lower() == "projects" for s in suggestions
    )
    if not has_projects:
        adapted.insert(0, {
            "type":           "Structure",
            "section":        "Projects",
            "original":       "",
            "suggested":      "Add a Projects section with 2-3 personal or academic projects. "
                              "Include tech stack, your role, and any measurable outcomes "
                              "(e.g. GitHub stars, deployed URL, users).",
            "impact":         85,
            "junior_priority": True,
            "change_color":   "blue",
        })

    # Check if experience bullets have strong verbs for junior context
    for b in bullet_analyses:
        if "weak_verb" in b.get("issues", []) and b.get("section", "").lower() == "experience":
            adapted.append({
                "type":    "Rewrite",
                "section": "Experience",
                "original":  b["original"],
                "suggested": b["rewritten"] + " — Tip: as a junior, specificity beats seniority. "
                             "Show WHAT you built and HOW.",
                "impact":    b.get("impact_score", 20),
                "junior_priority": True,
                "change_color": "purple",
            })

    # Re-sort by impact descending (junior boosts applied)
    adapted.sort(key=lambda x: x.get("impact", 0), reverse=True)

    return adapted


def get_junior_section_weights() -> dict[str, float]:
    """
    Adjusted section importance weights for junior candidates.
    These weight the section scores differently in the overall ATS calculation.
    """
    return {
        "projects":   0.35,   # Heavy weight — juniors' main differentiator
        "skills":     0.30,   # Skill breadth is crucial
        "experience": 0.20,   # Less weight since experience is limited
        "summary":    0.15,   # Opener still matters
    }


def get_ats_pass_rate(ats_score: int, career_level: str = "junior") -> dict:
    """
    Estimate ATS pass rate based on score and career level.
    Junior roles typically have more applicants, harder ATS filters.
    """
    # Junior ATS thresholds are stricter (more applicants competing)
    thresholds = {
        "junior": {
            "high":   75,
            "medium": 55,
            "low":    0,
        }
    }

    t = thresholds.get(career_level, thresholds["junior"])

    if ats_score >= t["high"]:
        return {
            "pass_rate":    "High (75-90%)",
            "pass_percent": min(90, 75 + (ats_score - t["high"])),
            "status":       "good",
            "message":      "Strong ATS pass rate. Likely to reach human review.",
        }
    elif ats_score >= t["medium"]:
        return {
            "pass_rate":    "Moderate (40-74%)",
            "pass_percent": 40 + int((ats_score - t["medium"]) / (t["high"] - t["medium"]) * 34),
            "status":       "warning",
            "message":      "Moderate ATS pass rate. Address missing keywords to improve.",
        }
    else:
        return {
            "pass_rate":    "Low (<40%)",
            "pass_percent": max(5, ats_score // 2),
            "status":       "danger",
            "message":      "Low ATS pass rate. Resume needs significant keyword alignment.",
        }


def get_job_title_confidence(resume_text: str, jd_text: str) -> dict:
    """
    Estimate how well the resume's implied role matches the JD title.
    Simple heuristic: look for role title words in resume.
    """
    # Extract job title from JD (first 200 chars usually has it)
    title_area   = jd_text[:300].lower()
    resume_lower = resume_text.lower()

    # Common role title keywords
    roles = {
        "software engineer":     ["software engineer", "developer", "swe"],
        "full stack":            ["full stack", "fullstack", "full-stack"],
        "backend engineer":      ["backend", "back-end", "back end", "server"],
        "devops engineer":       ["devops", "sre", "platform engineer", "infrastructure"],
        "data scientist":        ["data scientist", "machine learning", "ml engineer"],
        "frontend engineer":     ["frontend", "front-end", "ui engineer"],
    }

    best_match  = None
    best_score  = 0

    for role, keywords in roles.items():
        jd_hits     = sum(1 for kw in keywords if kw in title_area)
        resume_hits = sum(1 for kw in keywords if kw in resume_lower)
        score       = (jd_hits * 2 + resume_hits) * 20
        if score > best_score:
            best_score = score
            best_match = role

    confidence = min(100, best_score)

    return {
        "matched_role": best_match or "General Tech Role",
        "confidence":   confidence,
        "status":       "good" if confidence >= 60 else "warning" if confidence >= 35 else "danger",
        "message":      (
            f"Resume aligns well with '{best_match}' roles."
            if confidence >= 60 else
            f"Consider tailoring resume language to match '{best_match}' job titles more explicitly."
        ),
    }

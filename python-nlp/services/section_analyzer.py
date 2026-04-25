"""
Section quality analyzer.
Scores each resume section 0-100 based on completeness, keyword richness,
bullet quality, and structural best practices.
"""

import re
from data.skill_taxonomy import ALIAS_TO_CANONICAL


class SectionAnalyzer:

    def analyze_all(
        self,
        sections:      dict[str, str],       # section_name → raw LaTeX
        plain_by_sec:  dict[str, str],        # section_name → plain text
        jd_keywords:   list[str],
        bullet_issues: dict[str, list[dict]], # section_name → bullet analyses
    ) -> dict[str, dict]:
        """
        Score each present section and return per-section quality data.
        Only scores: summary, skills, experience, projects.
        """
        results = {}
        scoreable = {"summary", "skills", "experience", "projects",
                     "work experience", "technical skills", "personal projects"}

        for name, plain_text in plain_by_sec.items():
            if name not in scoreable:
                continue

            normalized = self._normalize_name(name)
            latex_body = sections.get(name, "")
            bullets    = bullet_issues.get(name, [])

            if normalized == "summary":
                results[normalized] = self._score_summary(plain_text, jd_keywords)
            elif normalized == "skills":
                results[normalized] = self._score_skills(plain_text, latex_body, jd_keywords)
            elif normalized == "experience":
                results[normalized] = self._score_experience(plain_text, latex_body, bullets)
            elif normalized == "projects":
                results[normalized] = self._score_projects(plain_text, latex_body, bullets)

        return results

    def _normalize_name(self, name: str) -> str:
        mapping = {
            "work experience":   "experience",
            "technical skills":  "skills",
            "personal projects": "projects",
            "open source":       "projects",
        }
        return mapping.get(name.lower(), name.lower())

    # ─── Summary Scorer ───────────────────────────────────────────────────────
    def _score_summary(self, text: str, jd_keywords: list[str]) -> dict:
        score     = 0
        feedback  = []
        word_count = len(text.split())

        # Length: 30-80 words is ideal
        if 30 <= word_count <= 80:
            score += 30
        elif 15 <= word_count < 30:
            score += 15
            feedback.append("Summary is too short — aim for 30–80 words")
        elif word_count > 80:
            score += 20
            feedback.append("Summary is too long — trim to 30–80 words for ATS")
        else:
            feedback.append("Summary is missing or very short — add a 30–80 word opener")

        # Keyword richness
        matched_kws = [kw for kw in jd_keywords if kw.lower() in text.lower()]
        kw_score    = min(40, int((len(matched_kws) / max(len(jd_keywords), 1)) * 40))
        score      += kw_score
        if kw_score < 20:
            feedback.append("Summary lacks JD keywords — weave in role-relevant terms")

        # First-person check (should NOT start with "I")
        if re.match(r'^\s*I\b', text):
            score -= 10
            feedback.append("Avoid starting summary with 'I' — use third-person or omit pronoun")
        else:
            score += 15

        # Presence of strong action/achievement language
        strong_indicators = [
            r'\d+\+?\s*years?', r'\d+%', r'proven', r'expert',
            r'specializ', r'passionate', r'results-driven', r'architect',
        ]
        for ind in strong_indicators:
            if re.search(ind, text, re.IGNORECASE):
                score += 5
                break

        return {
            "score":    min(100, max(0, score)),
            "feedback": feedback,
            "label":    "Summary",
        }

    # ─── Skills Scorer ────────────────────────────────────────────────────────
    def _score_skills(self, text: str, latex: str, jd_keywords: list[str]) -> dict:
        score    = 0
        feedback = []

        # How many JD keywords are present
        matched = [kw for kw in jd_keywords if kw.lower() in text.lower()]
        jd_coverage = int((len(matched) / max(len(jd_keywords), 1)) * 50)
        score += jd_coverage
        if jd_coverage < 25:
            feedback.append("Skills section is missing many JD-required skills")

        # Check if skills are categorized (e.g. \textbf{Languages}: ...)
        if re.search(r'\\textbf\{', latex):
            score += 20
        else:
            feedback.append("Organize skills into categories (Languages, Frameworks, Tools) for better readability")
            score += 5

        # Number of distinct skills
        skill_count = len([s for s in text.split(',') if len(s.strip()) > 1])
        if skill_count >= 15:
            score += 20
        elif skill_count >= 8:
            score += 12
            feedback.append("Consider adding more skills — aim for 15+")
        else:
            score += 5
            feedback.append("Skills section is sparse — list all relevant tools and technologies")

        # Not a flat comma dump — has some structure
        if '\n' in latex or r'\item' in latex:
            score += 10

        return {
            "score":    min(100, max(0, score)),
            "feedback": feedback,
            "label":    "Skills",
        }

    # ─── Experience Scorer ───────────────────────────────────────────────────
    def _score_experience(self, text: str, latex: str, bullets: list[dict]) -> dict:
        score    = 0
        feedback = []

        # Count \item bullets
        bullet_count = len(re.findall(r'\\item', latex))
        if bullet_count >= 8:
            score += 25
        elif bullet_count >= 4:
            score += 15
        else:
            score += 5
            feedback.append("Add more bullet points — aim for 3–6 per role")

        # Bullet quality from analysis
        if bullets:
            issues_count = sum(len(b.get("issues", [])) for b in bullets)
            quality_pct  = max(0, 1 - (issues_count / (len(bullets) * 3)))
            score        += int(quality_pct * 35)
            weak_count    = sum(1 for b in bullets if "weak_verb" in b.get("issues", []))
            metric_miss   = sum(1 for b in bullets if "no_metric" in b.get("issues", []))
            if weak_count > 0:
                feedback.append(f"{weak_count} bullet(s) start with weak verbs — rewrites applied")
            if metric_miss > len(bullets) // 2:
                feedback.append("Most bullets lack quantifiable metrics — add numbers/percentages")
        else:
            score += 15

        # Dates present
        if re.search(r'\d{4}', latex):
            score += 15
        else:
            feedback.append("Add employment dates (e.g. 2022 – Present) to each role")

        # Company/role names present
        if re.search(r'\\textbf\{', latex) or re.search(r'\\textit\{', latex):
            score += 15
        else:
            feedback.append("Bold or italicize company names and job titles for clarity")

        # Check for passive voice
        passive_count = sum(1 for b in bullets if "passive_voice" in b.get("issues", []))
        if passive_count == 0:
            score += 10
        else:
            feedback.append(f"{passive_count} bullet(s) use passive voice — fixes applied")

        return {
            "score":    min(100, max(0, score)),
            "feedback": feedback,
            "label":    "Experience",
        }

    # ─── Projects Scorer ─────────────────────────────────────────────────────
    def _score_projects(self, text: str, latex: str, bullets: list[dict]) -> dict:
        score    = 0
        feedback = []

        # Check for tech stack mentions
        tech_count = len(re.findall(
            r'\b(?:python|react|node|django|docker|aws|typescript|go|java|ml|api)\b',
            text, re.IGNORECASE
        ))
        if tech_count >= 4:
            score += 30
        elif tech_count >= 2:
            score += 18
            feedback.append("Mention more technologies used in each project")
        else:
            score += 5
            feedback.append("List the tech stack for each project (e.g. 'Built with React, Node.js, PostgreSQL')")

        # GitHub/live links
        if re.search(r'(github\.com|gitlab\.com|\\href|http)', latex, re.IGNORECASE):
            score += 20
        else:
            feedback.append("Add GitHub or live links to projects using \\href{}{}")

        # Impact/outcome present
        if re.search(r'(\d+%|\d+x|\d+\s*users|deployed|launched|production)', text, re.IGNORECASE):
            score += 25
        else:
            feedback.append("Add impact metrics — users, stars, or deployment status")

        # Number of projects
        project_count = len(re.findall(r'\\textbf\{', latex))
        if project_count >= 3:
            score += 15
        elif project_count >= 2:
            score += 10
        else:
            feedback.append("Add at least 2–3 notable projects")
            score += 5

        # Bullet quality
        if bullets:
            weak_count = sum(1 for b in bullets if "weak_verb" in b.get("issues", []))
            if weak_count == 0:
                score += 10

        return {
            "score":    min(100, max(0, score)),
            "feedback": feedback,
            "label":    "Projects",
        }

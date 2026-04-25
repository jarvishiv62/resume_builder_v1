"""
Skill taxonomy service.
Analyzes skill gap between resume and JD, returning:
- per-category coverage scores (0-100)
- matched skills per category
- missing skill categories
- skill gap suggestions
"""

from data.skill_taxonomy import (
    SKILLS, ALIAS_TO_CANONICAL, SKILLS_BY_CATEGORY,
    CATEGORY_DISPLAY_NAMES, SKILL_BY_CANONICAL
)


class SkillTaxonomyService:

    def analyze(
        self,
        resume_text:  str,
        jd_text:      str,
        jd_keywords:  list[str],
    ) -> dict:
        """
        Full skill gap analysis.
        Returns a dict with coverage per category + overall skill score.
        """
        resume_skills = self._extract_skills(resume_text)
        jd_skills     = self._extract_skills(jd_text)

        # Also check jd_keywords against taxonomy
        for kw in jd_keywords:
            canonical = ALIAS_TO_CANONICAL.get(kw.lower())
            if canonical:
                jd_skills.add(canonical)

        coverage_by_category: dict[str, dict] = {}
        all_missing: list[str] = []

        for category, skill_list in SKILLS_BY_CATEGORY.items():
            jd_needs     = [s for s in skill_list if s in jd_skills]
            resume_has   = [s for s in jd_needs   if s in resume_skills]
            missing      = [s for s in jd_needs   if s not in resume_skills]

            if not jd_needs:
                continue

            score = int((len(resume_has) / len(jd_needs)) * 100) if jd_needs else 0

            coverage_by_category[category] = {
                "display_name":  CATEGORY_DISPLAY_NAMES.get(category, category),
                "score":         score,
                "jd_requires":   jd_needs,
                "resume_has":    resume_has,
                "missing":       missing,
                "total_jd_req":  len(jd_needs),
            }
            all_missing.extend(missing)

        # Overall skill score = weighted avg across categories that JD requires
        scores = [v["score"] for v in coverage_by_category.values()]
        overall = int(sum(scores) / len(scores)) if scores else 0

        # Missing category names for SkillGapChart
        missing_categories = [
            v["display_name"]
            for v in coverage_by_category.values()
            if v["score"] < 40
        ]

        return {
            "skill_score":          overall,
            "coverage_by_category": coverage_by_category,
            "all_missing_skills":   list(dict.fromkeys(all_missing)),  # deduplicated
            "missing_categories":   missing_categories,
            "resume_skills":        list(resume_skills),
            "jd_skills":            list(jd_skills),
        }

    def _extract_skills(self, text: str) -> set[str]:
        """
        Extract all recognized skills from plain text.
        Returns a set of canonical skill names.
        """
        text_lower = text.lower()
        found: set[str] = set()

        for alias, canonical in ALIAS_TO_CANONICAL.items():
            # Word-boundary safe match
            import re
            pattern = re.compile(
                r'(?<![a-z0-9])' + re.escape(alias) + r'(?![a-z0-9])',
                re.IGNORECASE
            )
            if pattern.search(text_lower):
                found.add(canonical)

        return found

    def build_skill_gap_suggestions(
        self,
        coverage_by_category: dict,
        limit: int = 10,
    ) -> list[dict]:
        """
        Build actionable suggestions for skill gaps, sorted by impact.
        """
        suggestions = []

        for category, data in coverage_by_category.items():
            if not data["missing"]:
                continue

            gap      = 100 - data["score"]
            for skill in data["missing"]:
                suggestions.append({
                    "type":      "Keyword",
                    "section":   "Skills",
                    "original":  "",
                    "suggested": f"Add '{skill}' to your Skills section "
                                 f"(required in JD under {data['display_name']})",
                    "impact":    gap,
                    "category":  data["display_name"],
                })

        # Sort by impact descending
        suggestions.sort(key=lambda x: x["impact"], reverse=True)
        return suggestions[:limit]

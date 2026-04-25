"""
Deep ATS Scorer — multi-signal scoring engine.

Signals used (weighted):
  1. Keyword match (exact + synonym + phrase)  — 35%
  2. Skill category coverage                   — 25%
  3. Bullet quality score                      — 20%
  4. Section completeness                      — 20%
"""

from services.synonym_expander import DeepMatcher


class ATSScorer:

    WEIGHTS = {
        "keyword":  0.35,
        "skill":    0.25,
        "bullet":   0.20,
        "section":  0.20,
    }

    def __init__(self):
        self.deep_matcher = DeepMatcher()

    def score(
        self,
        resume_text:     str,
        jd_text:         str,
        jd_keywords:     list,
        skill_score:     int  = 0,
        bullet_analyses: list = None,
        section_scores:  dict = None,
    ) -> dict:
        bullet_analyses = bullet_analyses or []
        section_scores  = section_scores  or {}

        # Signal 1: Keyword
        kw_results    = self.deep_matcher.match_keywords(resume_text, jd_keywords)
        matched       = [kw for kw, r in kw_results.items() if r["matched"]]
        missing       = [kw for kw, r in kw_results.items() if not r["matched"]]
        keyword_score = int((len(matched) / max(len(jd_keywords), 1)) * 100)

        match_types = {"exact": 0, "phrase": 0, "synonym": 0, "stem": 0}
        for r in kw_results.values():
            if r["matched"]:
                match_types[r.get("match_type", "exact")] += 1

        # Signal 2: Skill
        skill_signal = skill_score

        # Signal 3: Bullet quality
        if bullet_analyses:
            total   = len(bullet_analyses)
            clean   = sum(1 for b in bullet_analyses if not b.get("issues"))
            metrics = sum(1 for b in bullet_analyses if b.get("has_metric", False))
            bullet_signal = int((clean / total) * 60 + (metrics / total) * 40)
        else:
            bullet_signal = 50

        # Signal 4: Section completeness
        if section_scores:
            section_signal = int(
                sum(v.get("score", 0) for v in section_scores.values()) /
                max(len(section_scores), 1)
            )
        else:
            section_signal = 50

        composite = int(
            keyword_score  * self.WEIGHTS["keyword"] +
            skill_signal   * self.WEIGHTS["skill"]   +
            bullet_signal  * self.WEIGHTS["bullet"]  +
            section_signal * self.WEIGHTS["section"]
        )
        composite = min(100, max(0, composite))

        return {
            "score":             composite,
            "keyword_score":     keyword_score,
            "matched_keywords":  matched,
            "missing_keywords":  missing,
            "total_jd_keywords": len(jd_keywords),
            "breakdown": {
                "keyword_score": keyword_score,
                "skill_score":   skill_signal,
                "bullet_score":  bullet_signal,
                "section_score": section_signal,
                "match_types":   match_types,
                "weights":       self.WEIGHTS,
            },
        }
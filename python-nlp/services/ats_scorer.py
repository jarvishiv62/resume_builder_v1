"""
ATS (Applicant Tracking System) match score calculator.

Algorithm:
1. Normalize both resume and JD text.
2. For each JD keyword, check exact match + partial stem match in resume.
3. Score = matched / total * 100, capped at 100.
"""

import re
from typing import List, Dict


class ATSScorer:

    def score(
        self,
        resume_text: str,
        jd_text:     str,
        jd_keywords: List[str],
    ) -> dict:
        """
        Return score dict: { score, matched_keywords, missing_keywords, total_jd_keywords }
        """
        resume_lower = resume_text.lower()
        matched:  List[str] = []
        missing:  List[str] = []

        for keyword in jd_keywords:
            kw_lower = keyword.lower().strip()

            if not kw_lower:
                continue

            # Check 1: exact match
            if kw_lower in resume_lower:
                matched.append(keyword)
                continue

            # Check 2: partial stem match (e.g. "TypeScripts" matches "TypeScript")
            if self._stem_match(kw_lower, resume_lower):
                matched.append(keyword)
                continue

            # Check 3: all words of a phrase are present individually
            if ' ' in kw_lower:
                words = kw_lower.split()
                if all(w in resume_lower for w in words if len(w) > 2):
                    matched.append(keyword)
                    continue

            missing.append(keyword)

        total = len(jd_keywords)
        raw_score = int((len(matched) / total) * 100) if total > 0 else 0
        final_score = min(raw_score, 100)

        return {
            'score':             final_score,
            'matched_keywords':  matched,
            'missing_keywords':  missing,
            'total_jd_keywords': total,
        }

    def _stem_match(self, keyword: str, text: str) -> bool:
        """
        Check if a stemmed version of the keyword is found in text.
        Simple suffix stripping (no NLTK dependency needed).
        """
        # Strip common suffixes
        suffixes = ['ing', 'tion', 'ed', 'er', 'ly', 's', 'es', 'ment', 'al']
        stem = keyword
        for suffix in suffixes:
            if keyword.endswith(suffix) and len(keyword) - len(suffix) >= 4:
                stem = keyword[: -len(suffix)]
                break

        if stem != keyword and stem in text:
            return True

        # Also try the keyword as a word boundary match
        pattern = re.compile(r'\b' + re.escape(keyword[:max(4, len(keyword)-2)]), re.IGNORECASE)
        return bool(pattern.search(text))

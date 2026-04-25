"""
Bullet point analyzer.
Detects: weak verbs, passive voice, missing quantification, bullet length issues.
Returns structured analysis per bullet with suggested rewrites.
"""

import re
from typing import Optional
from data.action_verbs import (
    VERB_REPLACEMENTS, WEAK_VERBS, PASSIVE_PATTERNS,
    QUANTIFICATION_INDICATORS, STRONG_VERBS_BY_DOMAIN
)


class BulletIssue:
    WEAK_VERB      = "weak_verb"
    NO_METRIC      = "no_metric"
    PASSIVE_VOICE  = "passive_voice"
    TOO_SHORT      = "too_short"
    TOO_LONG       = "too_long"


class BulletAnalysisResult:
    def __init__(
        self,
        original:     str,
        issues:       list[str],
        rewritten:    str,
        section:      str,
        impact_score: int,   # 0–100: how much fixing this improves the resume
        has_metric:   bool,
    ):
        self.original     = original
        self.issues       = issues
        self.rewritten    = rewritten
        self.section      = section
        self.impact_score = impact_score
        self.has_metric   = has_metric

    def to_dict(self) -> dict:
        return {
            "original":     self.original,
            "issues":       self.issues,
            "rewritten":    self.rewritten,
            "section":      self.section,
            "impact_score": self.impact_score,
            "has_metric":   self.has_metric,
        }


class BulletAnalyzer:
    """
    Analyzes LaTeX \\item bullets from experience and projects sections.
    """

    MIN_WORDS = 5
    MAX_WORDS = 35

    def __init__(self, domain: str = "default"):
        self.domain = domain

    def analyze_bullets(
        self,
        plain_bullets: list[str],
        section: str,
    ) -> list[BulletAnalysisResult]:
        """
        Analyze a list of plain-text bullet strings.
        Returns a BulletAnalysisResult for each bullet.
        """
        results = []
        for bullet in plain_bullets:
            bullet = bullet.strip()
            if not bullet or len(bullet) < 5:
                continue
            result = self._analyze_single(bullet, section)
            results.append(result)
        return results

    def _analyze_single(self, bullet: str, section: str) -> BulletAnalysisResult:
        issues:       list[str] = []
        rewritten     = bullet
        impact_score  = 0

        # 1. Passive voice check
        passive_match = self._detect_passive(bullet)
        if passive_match:
            issues.append(BulletIssue.PASSIVE_VOICE)
            rewritten = self._fix_passive(rewritten, passive_match)
            impact_score += 20

        # 2. Weak verb check
        weak_verb, strong_verb = self._detect_weak_verb(bullet)
        if weak_verb:
            issues.append(BulletIssue.WEAK_VERB)
            rewritten = self._replace_verb(rewritten, weak_verb, strong_verb)
            impact_score += 25

        # 3. Quantification check
        has_metric = self._has_quantification(bullet)
        if not has_metric:
            issues.append(BulletIssue.NO_METRIC)
            impact_score += 30

        # 4. Length check
        word_count = len(bullet.split())
        if word_count < self.MIN_WORDS:
            issues.append(BulletIssue.TOO_SHORT)
            impact_score += 15
        elif word_count > self.MAX_WORDS:
            issues.append(BulletIssue.TOO_LONG)
            impact_score += 10

        return BulletAnalysisResult(
            original=bullet,
            issues=issues,
            rewritten=rewritten,
            section=section,
            impact_score=min(impact_score, 100),
            has_metric=has_metric,
        )

    def _detect_passive(self, text: str) -> Optional[str]:
        """Return the matched passive pattern or None."""
        for pattern in PASSIVE_PATTERNS:
            m = re.search(pattern, text, re.IGNORECASE)
            if m:
                return m.group(0)
        return None

    def _fix_passive(self, text: str, passive_match: str) -> str:
        """
        Remove passive opener and capitalize remaining text.
        e.g. 'Was responsible for building' → 'Built'
        """
        # Map common passive openers to active replacements
        replacements = {
            "was responsible for": "",
            "were responsible for": "",
            "was tasked with": "",
            "were tasked with": "",
            "was assigned": "",
            "were assigned": "",
            "was involved in": "",
            "were involved in": "",
            "was asked to": "",
            "were asked to": "",
            "was part of": "Contributed to",
            "were part of": "Contributed to",
            "has been": "",
            "have been": "",
            "was able to": "",
            "were able to": "",
            "was used": "Utilized",
            "were used": "Utilized",
        }
        lower_match = passive_match.lower()
        replacement = replacements.get(lower_match, "")
        result = re.sub(re.escape(passive_match), replacement, text, flags=re.IGNORECASE).strip()

        # Capitalize first char and detect/fix first word if now weak
        if result:
            result = result[0].upper() + result[1:]

        return result

    def _detect_weak_verb(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """
        Detect if the bullet starts with a weak verb.
        Returns (weak_verb, strong_replacement) or (None, None).
        """
        # Try multi-word phrases first (e.g. "worked on", "was responsible for")
        words = text.strip().split()
        if not words:
            return None, None

        for phrase_len in [3, 2, 1]:
            if len(words) >= phrase_len:
                phrase = " ".join(words[:phrase_len]).lower()
                if phrase in VERB_REPLACEMENTS:
                    mapping = VERB_REPLACEMENTS[phrase]
                    strong  = mapping.get(self.domain, mapping.get("default", ""))
                    return phrase, strong

        # Also check single first word as weak verb
        first_word = words[0].lower().rstrip(".,;:")
        if first_word in WEAK_VERBS and first_word not in VERB_REPLACEMENTS:
            # Pick a domain-appropriate strong verb
            pool = STRONG_VERBS_BY_DOMAIN.get(self.domain, STRONG_VERBS_BY_DOMAIN["default"])
            strong = pool[hash(first_word) % len(pool)]
            return first_word, strong

        return None, None

    def _replace_verb(self, text: str, weak_verb: str, strong_verb: str) -> str:
        """Replace the leading weak verb with a strong one."""
        if not strong_verb:
            return text
        pattern = re.compile(r'^' + re.escape(weak_verb), re.IGNORECASE)
        result  = pattern.sub(strong_verb, text, count=1)
        if result:
            result = result[0].upper() + result[1:]
        return result

    def _has_quantification(self, text: str) -> bool:
        """Return True if bullet contains a numeric metric or quantification."""
        for pattern in QUANTIFICATION_INDICATORS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def extract_bullets_from_latex(self, latex_section: str) -> list[str]:
        r"""
        Extract plain-text content of \\item lines from a LaTeX section.
        Returns a list of plain-text strings (one per bullet).
        """
        # Match \item ... up to next \item or end of itemize
        item_pattern = re.compile(
            r'\\item\s+(.*?)(?=\\item|\\end\{itemize\}|\\end\{enumerate\}|\Z)',
            re.DOTALL
        )
        bullets = []
        for match in item_pattern.finditer(latex_section):
            raw = match.group(1).strip()
            # Strip nested LaTeX commands for analysis
            plain = re.sub(r'\\[a-zA-Z]+\*?\{([^{}]*)\}', r'\1', raw)
            plain = re.sub(r'\\[a-zA-Z]+\*?', ' ', plain)
            plain = re.sub(r'[{}\[\]]', ' ', plain)
            plain = re.sub(r'\s+', ' ', plain).strip()
            if plain:
                bullets.append(plain)
        return bullets

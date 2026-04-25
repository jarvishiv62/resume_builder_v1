"""
Synonym expander and bigram/trigram phrase matcher.
Used by the deep ATS scorer to catch keyword matches that exact matching misses.
"""

import re
from data.synonyms import SYNONYM_INDEX, SYNONYM_GROUPS, are_synonyms


class SynonymExpander:

    def expand_keywords(self, keywords: list[str]) -> dict[str, list[str]]:
        """
        For each keyword, return it plus all its synonyms.
        Returns: { keyword → [keyword, synonym1, synonym2, ...] }
        """
        expanded: dict[str, list[str]] = {}
        for kw in keywords:
            synonyms = self._get_synonyms(kw)
            expanded[kw] = list(dict.fromkeys([kw] + synonyms))  # deduplicated
        return expanded

    def _get_synonyms(self, keyword: str) -> list[str]:
        lower = keyword.lower().strip()
        group_idx = SYNONYM_INDEX.get(lower)
        if group_idx is None:
            return []
        group = SYNONYM_GROUPS[group_idx]
        return [s for s in group if s.lower() != lower]


class NgramMatcher:
    """
    Generates bigrams and trigrams from text for phrase-level ATS matching.
    e.g. "CI/CD pipelines" is a bigram that TF-IDF would split into ["ci/cd", "pipelines"].
    """

    def extract_ngrams(self, text: str, n: int) -> list[str]:
        """Extract all n-grams from text."""
        tokens = self._tokenize(text)
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngram = " ".join(tokens[i:i+n])
            ngrams.append(ngram)
        return ngrams

    def extract_all_phrases(self, text: str) -> set[str]:
        """Extract unigrams, bigrams, and trigrams from text."""
        phrases = set()
        tokens  = self._tokenize(text)

        # Unigrams
        phrases.update(tokens)

        # Bigrams
        for i in range(len(tokens) - 1):
            phrases.add(f"{tokens[i]} {tokens[i+1]}")

        # Trigrams
        for i in range(len(tokens) - 2):
            phrases.add(f"{tokens[i]} {tokens[i+1]} {tokens[i+2]}")

        return phrases

    def _tokenize(self, text: str) -> list[str]:
        """Tokenize preserving tech terms like CI/CD, C++, .NET."""
        # Normalize
        text = text.lower()
        # Keep alphanumeric, +, #, /, ., -
        tokens = re.findall(r'[a-z0-9][a-z0-9+#./\-]*', text)
        # Filter very short tokens
        return [t for t in tokens if len(t) >= 2]


class DeepMatcher:
    """
    Combines exact matching + synonym matching + bigram/trigram matching.
    Returns detailed per-keyword match results.
    """

    def __init__(self):
        self.synonym_expander = SynonymExpander()
        self.ngram_matcher    = NgramMatcher()

    def match_keywords(
        self,
        resume_text:  str,
        jd_keywords:  list[str],
    ) -> dict[str, dict]:
        """
        For each JD keyword, determine if it matches in the resume and how.
        Returns: { keyword → { matched: bool, match_type: str, matched_as: str } }
        """
        resume_lower  = resume_text.lower()
        resume_phrases = self.ngram_matcher.extract_all_phrases(resume_text)
        expanded_kws  = self.synonym_expander.expand_keywords(jd_keywords)

        results: dict[str, dict] = {}

        for keyword, variants in expanded_kws.items():
            kw_lower = keyword.lower().strip()

            # 1. Exact match
            if kw_lower in resume_lower:
                results[keyword] = {"matched": True, "match_type": "exact", "matched_as": keyword}
                continue

            # 2. Bigram/trigram phrase match
            kw_phrases = self.ngram_matcher.extract_all_phrases(keyword)
            phrase_match = kw_phrases & resume_phrases
            if phrase_match:
                results[keyword] = {
                    "matched":    True,
                    "match_type": "phrase",
                    "matched_as": next(iter(phrase_match)),
                }
                continue

            # 3. Synonym match
            synonym_found = None
            for synonym in variants[1:]:  # skip keyword itself
                if synonym.lower() in resume_lower:
                    synonym_found = synonym
                    break
            if synonym_found:
                results[keyword] = {
                    "matched":    True,
                    "match_type": "synonym",
                    "matched_as": synonym_found,
                }
                continue

            # 4. Stem/partial match (last resort)
            if self._stem_match(kw_lower, resume_lower):
                results[keyword] = {
                    "matched":    True,
                    "match_type": "stem",
                    "matched_as": keyword,
                }
                continue

            results[keyword] = {"matched": False, "match_type": "none", "matched_as": ""}

        return results

    def _stem_match(self, keyword: str, text: str) -> bool:
        """Check if a stemmed version of the keyword is found."""
        suffixes = ["ing", "tion", "ed", "er", "ly", "s", "es", "ment"]
        for suffix in suffixes:
            if keyword.endswith(suffix) and len(keyword) - len(suffix) >= 4:
                stem = keyword[:-len(suffix)]
                if re.search(r'\b' + re.escape(stem), text):
                    return True
        # Prefix match (first 6 chars)
        if len(keyword) >= 6:
            if re.search(r'\b' + re.escape(keyword[:6]), text):
                return True
        return False

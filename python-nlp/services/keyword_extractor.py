"""
Keyword extraction service using TF-IDF and RAKE algorithms.
Merges results from both methods and deduplicates.
"""

import re
import math
import string
from typing import List, Dict
from collections import Counter


class KeywordExtractor:
    """
    Extracts ranked keywords from job description text using:
    1. RAKE (Rapid Automatic Keyword Extraction) — phrase-level
    2. TF-IDF single word scoring — term frequency weighted
    Results are merged, deduplicated, and ranked.
    """

    STOP_WORDS = {
        "a","an","the","and","or","but","in","on","at","to","for","of","with",
        "by","from","as","is","are","was","were","be","been","being","have",
        "has","had","do","does","did","will","would","could","should","may",
        "might","must","shall","can","need","not","no","nor","so","yet","both",
        "either","neither","whether","if","then","that","this","these","those",
        "i","we","you","he","she","it","they","our","your","his","her","its",
        "their","my","what","which","who","whom","when","where","why","how",
        "all","any","both","each","few","more","most","other","some","such",
        "than","too","very","just","also","about","above","across","after",
        "against","along","among","around","before","behind","below","beside",
        "between","beyond","during","except","inside","into","near","off",
        "outside","over","past","since","through","throughout","under","until",
        "upon","within","without","work","working","role","position","job",
        "candidate","looking","seeking","responsible","responsibilities",
        "opportunity","team","company","organization","business","help",
        "including","provide","ensure","support","manage","develop","using",
        "new","use","used","well","good","great","strong","ability","skills",
        "knowledge","understanding","experience","preferred","required",
        "excellent","effective","efficient","proven","demonstrated","ability",
        "collaborate","communicate","build","create","implement",
    }

    def extract(self, text: str, max_keywords: int = 40) -> List[str]:
        """
        Extract up to max_keywords keywords from text.
        Returns a list ranked by importance score.
        """
        normalized = self._normalize(text)

        rake_keywords  = self._rake_extract(normalized)
        tfidf_keywords = self._tfidf_extract(normalized)

        # Merge: RAKE phrases take priority, fill remaining slots with TF-IDF words
        merged = self._merge_keywords(rake_keywords, tfidf_keywords, max_keywords)

        # Restore original casing from the source text
        return self._restore_casing(merged, text)

    def _normalize(self, text: str) -> str:
        """Lowercase, remove special chars, normalize whitespace."""
        text = text.lower()
        text = re.sub(r'[^\w\s\+\#\-\.]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _rake_extract(self, text: str) -> Dict[str, float]:
        """
        Simplified RAKE:
        1. Split text into candidate phrases using stop words as delimiters.
        2. Score each phrase = sum(word_degrees) / sum(word_frequencies).
        Returns dict: phrase → score (descending score = higher importance).
        """
        # Split on stop words and punctuation to get candidate phrases
        stop_pattern = r'\b(?:' + '|'.join(re.escape(w) for w in self.STOP_WORDS) + r')\b'
        candidates = re.split(stop_pattern, text)

        word_freq:   Dict[str, int]   = Counter()
        word_degree: Dict[str, float] = {}

        phrases = []
        for candidate in candidates:
            words = [w.strip() for w in candidate.split() if w.strip() and len(w.strip()) >= 2]
            if not words:
                continue
            phrase = ' '.join(words)
            if len(phrase) < 2 or len(words) > 5:
                continue
            phrases.append(words)
            for word in words:
                word_freq[word]   = word_freq.get(word, 0) + 1
                word_degree[word] = word_degree.get(word, 0) + len(words)

        # Score phrases
        phrase_scores: Dict[str, float] = {}
        for words in phrases:
            phrase = ' '.join(words)
            score = sum(
                word_degree.get(w, 0) / max(word_freq.get(w, 1), 1)
                for w in words
            )
            # Boost multi-word tech phrases (e.g. "machine learning", "ci/cd")
            if len(words) > 1:
                score *= 1.3
            phrase_scores[phrase] = max(phrase_scores.get(phrase, 0), score)

        return phrase_scores

    def _tfidf_extract(self, text: str) -> Dict[str, float]:
        """
        TF-IDF on the single document:
        Since we only have one document, we use term frequency (TF) weighted by
        IDF approximated from term length and uniqueness — a practical heuristic.
        """
        words = text.split()
        filtered = [
            w for w in words
            if w not in self.STOP_WORDS
            and len(w) >= 3
            and not w.isdigit()
            and re.match(r'^[a-z][a-z0-9+#.\-]*$', w)
        ]

        freq = Counter(filtered)
        total = len(filtered) or 1

        # Score = TF * log(word_length) * 1 / (rank_penalty)
        # Longer, less-common terms score higher
        scored = {}
        for word, count in freq.items():
            tf  = count / total
            idf = math.log(1 + len(word))  # Approx IDF via word length
            scored[word] = tf * idf

        return scored

    def _merge_keywords(
        self,
        rake_scores:  Dict[str, float],
        tfidf_scores: Dict[str, float],
        max_keywords: int,
    ) -> List[str]:
        """
        Combine RAKE and TF-IDF results.
        RAKE multi-word phrases take slots first; TF-IDF fills remaining slots.
        Deduplicates: if a word is already contained in a RAKE phrase, skip it.
        """
        # Sort RAKE by score descending
        sorted_rake  = sorted(rake_scores.items(),  key=lambda x: x[1], reverse=True)
        sorted_tfidf = sorted(tfidf_scores.items(), key=lambda x: x[1], reverse=True)

        seen_words: set = set()
        result:     List[str] = []

        # Phase 1: RAKE phrases (prefer multi-word)
        for phrase, _ in sorted_rake:
            if len(result) >= max_keywords:
                break
            words = set(phrase.split())
            if words & seen_words:
                continue  # Skip if phrase overlaps heavily with seen words
            result.append(phrase)
            seen_words.update(words)

        # Phase 2: TF-IDF single words not already covered
        for word, _ in sorted_tfidf:
            if len(result) >= max_keywords:
                break
            if word not in seen_words:
                result.append(word)
                seen_words.add(word)

        return result[:max_keywords]

    def _restore_casing(self, keywords: List[str], original_text: str) -> List[str]:
        """
        Try to match each keyword back to original text casing.
        Handles acronyms (AWS, CI/CD) and proper nouns (React, TypeScript).
        """
        restored = []
        for kw in keywords:
            pattern = re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE)
            match = pattern.search(original_text)
            if match:
                restored.append(match.group(0))
            else:
                restored.append(kw)
        return restored

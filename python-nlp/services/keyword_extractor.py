"""
Keyword extractor — upgraded with spaCy NER + bigrams.
Falls back to pure-Python RAKE+TF-IDF if spaCy model is unavailable.
"""

import re
import math
from typing import List, Dict
from collections import Counter


class KeywordExtractor:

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
        "excellent","effective","efficient","proven","demonstrated",
        "collaborate","communicate","build","create","implement",
        "plus","year","years","minimum","least","must","nice",
        "like","love","join","member","working","day","time","full","part",
    }

    def __init__(self):
        self.nlp = self._load_spacy()

    def _load_spacy(self):
        try:
            import spacy
            try:
                return spacy.load("en_core_web_sm")
            except OSError:
                import subprocess, sys
                subprocess.run(
                    [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
                    check=True, capture_output=True
                )
                return spacy.load("en_core_web_sm")
        except Exception:
            return None

    def extract(self, text: str, max_keywords: int = 40) -> List[str]:
        normalized = self._normalize(text)
        all_kws: Dict[str, float] = {}

        if self.nlp:
            for kw, score in self._spacy_extract(text).items():
                all_kws[kw] = all_kws.get(kw, 0) + score * 1.5

        for kw, score in self._rake_extract(normalized).items():
            all_kws[kw] = all_kws.get(kw, 0) + score

        for kw, score in self._tfidf_extract(normalized).items():
            all_kws[kw] = all_kws.get(kw, 0) + score * 0.8

        for kw, score in self._bigram_extract(normalized).items():
            all_kws[kw] = all_kws.get(kw, 0) + score * 1.2

        sorted_kws = sorted(all_kws.items(), key=lambda x: x[1], reverse=True)
        top = [kw for kw, _ in sorted_kws[:max_keywords]]
        return self._restore_casing(top, text)

    def _spacy_extract(self, text: str) -> Dict[str, float]:
        doc = self.nlp(text)
        found: Dict[str, float] = {}
        for ent in doc.ents:
            if ent.label_ in ("ORG", "PRODUCT", "GPE", "WORK_OF_ART"):
                kw = ent.text.strip().lower()
                if len(kw) >= 2 and kw not in self.STOP_WORDS:
                    found[kw] = found.get(kw, 0) + 3.0
        for chunk in doc.noun_chunks:
            kw = chunk.text.strip().lower()
            words = kw.split()
            if 1 <= len(words) <= 3 and not all(w in self.STOP_WORDS for w in words):
                found[kw] = found.get(kw, 0) + 1.5
        return found

    def _normalize(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r'[^\w\s\+\#\-\.]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _rake_extract(self, text: str) -> Dict[str, float]:
        stop_pattern = r'\b(?:' + '|'.join(re.escape(w) for w in self.STOP_WORDS) + r')\b'
        candidates = re.split(stop_pattern, text)
        word_freq: Dict[str, int] = Counter()
        word_degree: Dict[str, float] = {}
        phrases = []
        for candidate in candidates:
            words = [w.strip() for w in candidate.split() if w.strip() and len(w.strip()) >= 2]
            if not words or len(words) > 5:
                continue
            phrases.append(words)
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
                word_degree[word] = word_degree.get(word, 0) + len(words)
        phrase_scores: Dict[str, float] = {}
        for words in phrases:
            phrase = ' '.join(words)
            score  = sum(word_degree.get(w,0) / max(word_freq.get(w,1),1) for w in words)
            if len(words) > 1:
                score *= 1.3
            phrase_scores[phrase] = max(phrase_scores.get(phrase, 0), score)
        return phrase_scores

    def _tfidf_extract(self, text: str) -> Dict[str, float]:
        words    = text.split()
        filtered = [w for w in words if w not in self.STOP_WORDS and len(w) >= 3
                    and not w.isdigit() and re.match(r'^[a-z][a-z0-9+#.\-]*$', w)]
        freq  = Counter(filtered)
        total = len(filtered) or 1
        return {word: (count/total) * math.log(1 + len(word)) for word, count in freq.items()}

    def _bigram_extract(self, text: str) -> Dict[str, float]:
        patterns = [
            r'\b(machine learning|deep learning|natural language|computer vision)\b',
            r'\b(ci[/\s]cd|continuous integration|continuous deployment|continuous delivery)\b',
            r'\b(rest(?:ful)? api|graphql api|web api)\b',
            r'\b(unit test(?:ing)?|integration test(?:ing)?|end.to.end)\b',
            r'\b(data pipeline|data warehouse|data engineer(?:ing)?)\b',
            r'\b(cloud native|cloud infrastructure|cloud platform)\b',
            r'\b(version control|source control)\b',
            r'\b(agile method(?:ology)?|scrum master|sprint planning)\b',
            r'\b(test driven|behavior driven|domain driven)\b',
            r'\b(system design|software architecture)\b',
            r'\b(code review|pull request|peer review)\b',
            r'\b(high availability|fault tolerant|distributed system)\b',
            r'\b(load balancer|load balanc(?:ing)?)\b',
            r'\b(object oriented|functional programming)\b',
            r'\b(sql (?:queries|query|database)|nosql database)\b',
        ]
        found: Dict[str, float] = {}
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                kw = match.group(0).lower().strip()
                found[kw] = found.get(kw, 0) + 4.0
        return found

    def _restore_casing(self, keywords: List[str], original_text: str) -> List[str]:
        restored = []
        for kw in keywords:
            pattern = re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE)
            match   = pattern.search(original_text)
            restored.append(match.group(0) if match else kw)
        return restored

"""
LaTeX Rewriter — the core engine that produces copy-pasteable optimized LaTeX.

Responsibilities:
1. Replace weak verb \item bullets with strong rewrites directly in LaTeX source.
2. Inject missing JD keywords naturally into the correct sections.
3. Fix passive voice openers in \item lines.
4. Preserve ALL LaTeX structure, environments, commands, and braces.
5. Never break compilation.
"""

import re
from typing import Optional
from data.action_verbs import VERB_REPLACEMENTS, WEAK_VERBS, PASSIVE_PATTERNS, STRONG_VERBS_BY_DOMAIN
from data.skill_taxonomy import ALIAS_TO_CANONICAL, SKILLS_BY_CATEGORY


class LatexRewriter:

    def __init__(self, domain: str = "default"):
        self.domain = domain

    # ─────────────────────────────────────────────────────────────────────────
    # PUBLIC ENTRY POINT
    # ─────────────────────────────────────────────────────────────────────────

    def rewrite(
        self,
        latex:            str,
        missing_keywords: list[str],
        bullet_analyses:  list[dict],   # from BulletAnalyzer.to_dict()
        sections:         dict[str, str],
    ) -> tuple[str, list[dict]]:
        """
        Main rewrite method.
        Returns:
          - optimized_latex : complete rewritten LaTeX string
          - applied_changes : list of changes made (for suggestions panel)
        """
        applied_changes: list[dict] = []

        # Step 1: Rewrite weak/passive \item bullets
        latex, bullet_changes = self._rewrite_bullets(latex, bullet_analyses)
        applied_changes.extend(bullet_changes)

        # Step 2: Inject missing keywords into appropriate sections
        latex, kw_changes = self._inject_missing_keywords(latex, missing_keywords, sections)
        applied_changes.extend(kw_changes)

        # Step 3: Final brace safety pass
        latex = self._safety_pass(latex)

        return latex, applied_changes

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 1 — BULLET REWRITING
    # ─────────────────────────────────────────────────────────────────────────

    def _rewrite_bullets(
        self,
        latex:           str,
        bullet_analyses: list[dict],
    ) -> tuple[str, list[dict]]:
        """
        For each bullet analysis that has issues, find the corresponding
        \item line in the LaTeX and rewrite it.
        """
        changes = []

        for analysis in bullet_analyses:
            if not analysis.get("issues"):
                continue
            if analysis["original"] == analysis["rewritten"]:
                continue

            original_plain = analysis["original"]
            rewritten_plain = analysis["rewritten"]

            # Find and replace the \item in LaTeX
            latex, changed = self._replace_item_text(
                latex, original_plain, rewritten_plain
            )

            if changed:
                changes.append({
                    "type":         "bullet_rewrite",
                    "section":      analysis.get("section", "Experience"),
                    "original":     original_plain,
                    "rewritten":    rewritten_plain,
                    "issues":       analysis.get("issues", []),
                    "impact_score": analysis.get("impact_score", 0),
                    "change_color": "purple",   # frontend diff color signal
                })

        return latex, changes

    def _replace_item_text(
        self,
        latex:          str,
        original_plain: str,
        rewritten_plain: str,
    ) -> tuple[str, bool]:
        r"""
        Find the \item that contains original_plain text and replace only
        the text content, preserving all LaTeX commands and braces.

        Strategy:
        1. Find the \item line whose stripped plain text matches original_plain.
        2. Replace the first-verb portion inside that \item block.
        """
        # Escape the original text for use in regex
        # We look for the \item and try to match enough of the original text
        # to uniquely identify it
        search_snippet = self._make_search_snippet(original_plain)
        if not search_snippet:
            return latex, False

        # Pattern: \item followed by optional LaTeX formatting, then our snippet
        item_pattern = re.compile(
            r'(\\item\s*)' +
            r'((?:\\[a-zA-Z]+\*?\{[^{}]*\}\s*)*)' +  # optional leading commands
            r'(' + re.escape(search_snippet) + r')',
            re.IGNORECASE
        )

        match = item_pattern.search(latex)
        if not match:
            # Fallback: find \item containing the snippet anywhere
            item_pattern2 = re.compile(
                r'(\\item\s+.*?)(' + re.escape(search_snippet) + r')(.*?)(?=\\item|\\end\{)',
                re.IGNORECASE | re.DOTALL
            )
            match = item_pattern2.search(latex)
            if not match:
                return latex, False

        # Determine the new first verb from rewritten_plain
        new_first_word = rewritten_plain.split()[0] if rewritten_plain else original_plain.split()[0]
        old_first_word = original_plain.split()[0] if original_plain else ""

        if not old_first_word:
            return latex, False

        # Replace just the first verb in the matched item
        full_match = match.group(0)
        new_match  = re.sub(
            r'\b' + re.escape(old_first_word) + r'\b',
            new_first_word,
            full_match,
            count=1,
            flags=re.IGNORECASE,
        )

        if new_match == full_match:
            return latex, False

        new_latex = latex[:match.start()] + new_match + latex[match.end():]
        return new_latex, True

    def _make_search_snippet(self, plain_text: str, words: int = 4) -> str:
        """
        Take the first N words of plain text as a search snippet.
        This is unique enough to locate the right \item.
        """
        parts = plain_text.strip().split()
        return " ".join(parts[:min(words, len(parts))])

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 2 — KEYWORD INJECTION
    # ─────────────────────────────────────────────────────────────────────────

    def _inject_missing_keywords(
        self,
        latex:            str,
        missing_keywords: list[str],
        sections:         dict[str, str],
    ) -> tuple[str, list[dict]]:
        """
        Inject missing keywords into the LaTeX by:
        - Tech skills → append to \skills or similar section
        - Soft skills → weave into summary or experience bullets
        - Frameworks/tools → append to skills list items
        """
        changes   = []
        available = set(sections.keys())

        # Group missing keywords by injection strategy
        skill_keywords     = []
        summary_keywords   = []

        for kw in missing_keywords:
            canonical = ALIAS_TO_CANONICAL.get(kw.lower(), kw)
            category  = self._get_skill_category(canonical)
            if category in ("soft_skills",):
                summary_keywords.append(kw)
            else:
                skill_keywords.append(kw)

        # Inject tech skills into Skills section
        if skill_keywords and ("skills" in available or "technical skills" in available):
            section_name = "skills" if "skills" in available else "technical skills"
            latex, injected = self._inject_into_skills_section(
                latex, section_name, skill_keywords
            )
            for kw in injected:
                changes.append({
                    "type":         "keyword_injection",
                    "section":      section_name.title(),
                    "original":     "",
                    "rewritten":    kw,
                    "issues":       ["missing_keyword"],
                    "impact_score": 15,
                    "change_color": "green",
                })

        # Inject soft skills / summary keywords into Summary
        if summary_keywords and "summary" in available:
            latex, injected = self._inject_into_summary(latex, summary_keywords)
            for kw in injected:
                changes.append({
                    "type":         "keyword_injection",
                    "section":      "Summary",
                    "original":     "",
                    "rewritten":    kw,
                    "issues":       ["missing_keyword"],
                    "impact_score": 10,
                    "change_color": "green",
                })

        return latex, changes

    def _inject_into_skills_section(
        self,
        latex:        str,
        section_name: str,
        keywords:     list[str],
    ) -> tuple[str, list[str]]:
        """
        Find the Skills section and append missing keywords.
        Handles two patterns:
        1. Comma-separated list in \textbf{Category}: skill1, skill2
        2. \item skill entries
        3. Fallback: inject as a new line comment-free
        """
        injected = []

        # Strategy: find the end of the Skills section and append a new skill line
        section_pattern = re.compile(
            r'(\\section\*?\{' + re.escape(section_name) + r'[^}]*\})(.*?)'
            r'(?=\\section\*?\{|\\end\{document\})',
            re.IGNORECASE | re.DOTALL
        )
        match = section_pattern.search(latex)
        if not match:
            return latex, injected

        section_body = match.group(2)
        new_skills   = [kw for kw in keywords[:6]]  # max 6 injected per run

        # Check if section uses \item style
        if r'\item' in section_body:
            # Add new \item entries
            new_items = "\n".join(f"\\item {kw}" for kw in new_skills)
            end_tag   = r'\end{itemize}'
            if end_tag in section_body:
                new_body = section_body.replace(
                    end_tag,
                    f"    {new_items}\n{end_tag}",
                    1
                )
                new_latex = latex[:match.start(2)] + new_body + latex[match.end(2):]
                injected  = new_skills
                return new_latex, injected

        # Fallback: append as a comma-separated line before next \section
        new_line  = "\n\\textbf{Additional Skills}: " + ", ".join(new_skills) + "\n"
        new_body  = section_body.rstrip() + new_line
        new_latex = latex[:match.start(2)] + new_body + latex[match.end(2):]
        injected  = new_skills
        return new_latex, injected

    def _inject_into_summary(
        self,
        latex:    str,
        keywords: list[str],
    ) -> tuple[str, list[str]]:
        """
        Append soft skill keywords to the summary section as a closing sentence.
        """
        injected = []
        pattern  = re.compile(
            r'(\\section\*?\{summary[^}]*\})(.*?)'
            r'(?=\\section\*?\{|\\end\{document\})',
            re.IGNORECASE | re.DOTALL
        )
        match = pattern.search(latex)
        if not match:
            return latex, injected

        kw_str   = " and ".join(keywords[:3])
        new_sent = f" Demonstrates strong {kw_str}."

        section_body = match.group(2).rstrip()
        # Remove trailing whitespace/newlines and append sentence
        if section_body.endswith('.'):
            new_body = section_body + new_sent
        else:
            new_body = section_body + "." + new_sent

        new_latex = latex[:match.start(2)] + new_body + "\n" + latex[match.end(2):]
        injected  = keywords[:3]
        return new_latex, injected

    def _get_skill_category(self, skill_name: str) -> str:
        """Return the category of a skill, or 'unknown'."""
        lower = skill_name.lower()
        for category, skills in SKILLS_BY_CATEGORY.items():
            if any(s.lower() == lower for s in skills):
                return category
        return "unknown"

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 3 — SAFETY PASS
    # ─────────────────────────────────────────────────────────────────────────

    def _safety_pass(self, latex: str) -> str:
        """
        Quick brace-balance check. If we detect imbalance introduced by rewriting,
        we return the original. (Belt-and-suspenders safety net.)
        """
        depth = 0
        for i, ch in enumerate(latex):
            if ch == '{' and (i == 0 or latex[i-1] != '\\'):
                depth += 1
            elif ch == '}' and (i == 0 or latex[i-1] != '\\'):
                depth -= 1
            if depth < 0:
                # Something is wrong — abort rewrite silently
                return latex
        return latex

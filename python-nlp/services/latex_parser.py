"""
LaTeX parser service.
Extracts named sections from a LaTeX resume and strips commands to plain text.
"""

import re
from typing import Dict


class LatexParser:

    def parse(self, latex_content: str) -> dict:
        """Parse raw LaTeX into sections with plain text."""
        sections             = self._extract_sections(latex_content)
        plain_text_by_section = {k: self._strip_commands(v) for k, v in sections.items()}
        merged_plain_text    = ' '.join(plain_text_by_section.values())

        return {
            'sections':              sections,
            'plain_text_by_section': plain_text_by_section,
            'merged_plain_text':     merged_plain_text,
        }

    def _extract_sections(self, latex: str) -> Dict[str, str]:
        """
        Split LaTeX at \\section{} markers.
        Returns { 'experience': '<latex>', 'skills': '<latex>', ... }
        """
        pattern = re.compile(
            r'\\section\*?\{([^}]+)\}(.*?)(?=\\section\*?\{|\\end\{document\}|\Z)',
            re.DOTALL | re.IGNORECASE
        )
        sections = {}
        for match in pattern.finditer(latex):
            name           = match.group(1).strip().lower()
            content        = match.group(2).strip()
            sections[name] = content

        if not sections:
            body = self._extract_body(latex)
            if body:
                sections['resume'] = body

        return sections

    def _extract_body(self, latex: str) -> str:
        match = re.search(r'\\begin\{document\}(.*?)\\end\{document\}', latex, re.DOTALL)
        return match.group(1).strip() if match else ''

    def _strip_commands(self, latex: str) -> str:
        """Strip LaTeX commands, return readable plain text."""
        # Remove comments
        text = re.sub(r'%[^\n]*', '', latex)
        # Unwrap common text commands: \textbf{x} → x
        for _ in range(5):
            text = re.sub(r'\\[a-zA-Z]+\*?\{[^{}]*\}\{([^{}]*)\}', r'\1', text)
            text = re.sub(r'\\[a-zA-Z]+\*?\{([^{}]*)\}',           r'\1', text)
        # Remove remaining commands and special chars
        text = re.sub(r'\\[a-zA-Z]+\*?',         ' ', text)
        text = re.sub(r'[{}\[\]]',                ' ', text)
        text = re.sub(r'[~\\&_\^\$]',             ' ', text)
        text = re.sub(r'\s+',                     ' ', text)
        return text.strip()

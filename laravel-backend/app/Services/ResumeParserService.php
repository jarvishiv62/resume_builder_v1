<?php

namespace App\Services;

use App\DTOs\ResumeData;

/**
 * Parses a raw LaTeX resume string into structured sections.
 * Also provides a safety validation layer used before any engine processes the resume.
 */
class ResumeParserService
{
    /**
     * Parse raw LaTeX into a ResumeData DTO.
     */
    public function parse(string $latexContent): ResumeData
    {
        $sections = $this->extractSections($latexContent);
        $plainTextBySection = $this->extractPlainTextFromSections($sections);

        return new ResumeData(
            rawLatex: $latexContent,
            sections: $sections,
            plainTextBySection: $plainTextBySection,
        );
    }

    /**
     * Extract named sections from LaTeX using \section{} markers.
     * Returns: ['experience' => '<latex block>', 'skills' => '<latex block>', ...]
     */
    private function extractSections(string $latex): array
    {
        $sections = [];

        /*
         * Match \section{Name} or \section*{Name} followed by content up to the
         * next \section, \end{document}, or end of string.
         */
        preg_match_all(
            '/\\\\section\*?\{([^}]+)\}(.*?)(?=\\\\section\*?\{|\\\\end\{document\}|\z)/si',
            $latex,
            $matches,
            PREG_SET_ORDER
        );

        foreach ($matches as $match) {
            $name = strtolower(trim($match[1]));
            $sections[$name] = trim($match[2]);
        }

        // Fallback: if no \section found, treat entire body as single 'resume' section
        if (empty($sections)) {
            $body = $this->extractDocumentBody($latex);
            if ($body) {
                $sections['resume'] = $body;
            }
        }

        return $sections;
    }

    /**
     * Extract text inside \begin{document}...\end{document}.
     */
    private function extractDocumentBody(string $latex): string
    {
        preg_match('/\\\\begin\{document\}(.*?)\\\\end\{document\}/si', $latex, $matches);
        return isset($matches[1]) ? trim($matches[1]) : '';
    }

    /**
     * Strip LaTeX commands from each section to get readable plain text.
     */
    private function extractPlainTextFromSections(array $sections): array
    {
        $plainText = [];
        foreach ($sections as $name => $latexContent) {
            $plainText[$name] = $this->stripLatexCommands($latexContent);
        }
        return $plainText;
    }

    /**
     * Strip LaTeX commands and return human-readable plain text.
     * Used for ATS scoring and keyword matching.
     */
    public function stripLatexCommands(string $latex): string
    {
        // Remove LaTeX comments (% to end of line)
        $text = preg_replace('/%[^\n]*\n?/', '', $latex);

        // Unwrap \textbf{text}, \textit{text}, \href{url}{text}, \emph{text}, etc.
        // Keep the innermost text argument
        for ($i = 0; $i < 5; $i++) {
            $text = preg_replace('/\\\\[a-zA-Z]+\*?\{[^{}]*\}\{([^{}]*)\}/', '$1', $text);
            $text = preg_replace('/\\\\[a-zA-Z]+\*?\{([^{}]*)\}/', '$1', $text);
        }

        // Remove remaining \commandName tokens
        $text = preg_replace('/\\\\[a-zA-Z]+\*?/', ' ', $text);

        // Remove stray braces and brackets
        $text = preg_replace('/[{}\[\]]/', ' ', $text);

        // Remove special LaTeX characters
        $text = str_replace(['~', '\\', '&', '_', '^', '$'], ' ', $text);

        // Normalize whitespace
        $text = preg_replace('/\s+/', ' ', $text);

        return trim($text);
    }

    /**
     * Validate that LaTeX is safe to process:
     * 1. Balanced braces
     * 2. Contains \begin{document} and \end{document}
     */
    public function validateLatexSafety(string $latex): bool
    {
        // Check balanced braces
        $depth = 0;
        for ($i = 0, $len = strlen($latex); $i < $len; $i++) {
            if ($latex[$i] === '{' && ($i === 0 || $latex[$i - 1] !== '\\')) {
                $depth++;
            } elseif ($latex[$i] === '}' && ($i === 0 || $latex[$i - 1] !== '\\')) {
                $depth--;
            }
            if ($depth < 0) {
                return false; // Closing brace before opening
            }
        }

        if ($depth !== 0) {
            return false; // Unbalanced
        }

        // Check document structure
        if (
            !str_contains($latex, '\begin{document}') ||
            !str_contains($latex, '\end{document}')
        ) {
            return false;
        }

        return true;
    }

    /**
     * Inject text safely into a named section without breaking LaTeX.
     * Only appends a comment — safe and non-destructive.
     */
    public function safeInjectComment(string $latex, string $sectionName, string $comment): string
    {
        $pattern = "/(\\\\section\*?\\{{$sectionName}[^}]*\\})(.*?)(\\\\section|\z)/si";

        return preg_replace_callback($pattern, function ($matches) use ($comment) {
            return $matches[1] . $matches[2] . "\n% [Optimizer Hint] {$comment}\n" . $matches[3];
        }, $latex) ?? $latex;
    }
}
<?php

namespace App\DTOs;

/**
 * Immutable value object representing a parsed LaTeX resume.
 */
readonly class ResumeData
{
    public function __construct(
        /** Raw LaTeX string exactly as submitted */
        public string $rawLatex,

        /**
         * Associative array: section name (lowercase) → raw LaTeX content of that section.
         * Example: ['experience' => '...', 'skills' => '...']
         */
        public array $sections = [],

        /**
         * Associative array: section name → plain text stripped of LaTeX commands.
         * Used by AI engines for context and by the NLP service for keyword matching.
         */
        public array $plainTextBySection = [],
    ) {}

    public static function fromArray(array $data): self
    {
        return new self(
            rawLatex:           $data['raw_latex'],
            sections:           $data['sections'] ?? [],
            plainTextBySection: $data['plain_text_by_section'] ?? [],
        );
    }

    public function toArray(): array
    {
        return [
            'raw_latex'              => $this->rawLatex,
            'sections'               => $this->sections,
            'plain_text_by_section'  => $this->plainTextBySection,
        ];
    }

    /**
     * Get all plain text merged into a single string (used for ATS scoring).
     */
    public function mergedPlainText(): string
    {
        return implode(' ', $this->plainTextBySection);
    }

    /**
     * Get plain text for a specific section, or empty string if not found.
     */
    public function sectionText(string $sectionName): string
    {
        return $this->plainTextBySection[strtolower($sectionName)] ?? '';
    }
}

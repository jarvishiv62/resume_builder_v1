<?php

namespace App\DTOs;

/**
 * Immutable value object representing a parsed Job Description.
 */
readonly class JDData
{
    public function __construct(
        /** Raw JD text as submitted */
        public string $rawText,

        /**
         * Extracted keywords (via Python NLP or PHP fallback).
         * Example: ['React', 'TypeScript', 'CI/CD', 'Agile']
         */
        public array $keywords = [],

        /** Normalized (lowercased, whitespace-trimmed) JD text */
        public string $normalizedText = '',
    ) {}

    public static function fromArray(array $data): self
    {
        return new self(
            rawText:        $data['raw_text'],
            keywords:       $data['keywords'] ?? [],
            normalizedText: $data['normalized_text'] ?? '',
        );
    }

    public function toArray(): array
    {
        return [
            'raw_text'        => $this->rawText,
            'keywords'        => $this->keywords,
            'normalized_text' => $this->normalizedText,
        ];
    }

    /**
     * Return keywords as a comma-separated string (useful for AI prompts).
     */
    public function keywordsString(): string
    {
        return implode(', ', $this->keywords);
    }
}

<?php

namespace App\DTO;

/**
 * Unified result DTO returned by all optimization engines.
 * All engines MUST return this structure — it is the contract.
 */
readonly class OptimizationResult
{
    public function __construct(
        /** Which engine actually produced this result (may differ from requested mode if fallback occurred) */
        public string $modeUsed,

        /** ATS match score as an integer 0–100 */
        public int $atsScore,

        /** Keywords from the JD that were found in the resume */
        public array $matchedKeywords,

        /** Keywords from the JD that are missing from the resume */
        public array $missingKeywords,

        /**
         * Actionable suggestions.
         * Each entry: ['type' => 'Keyword|Rewrite', 'section' => '...', 'original' => '...', 'suggested' => '...']
         */
        public array $suggestions,

        /** Final optimized LaTeX string */
        public string $optimizedLatex,

        /** True if the originally requested engine failed and a fallback was used */
        public bool $fallbackUsed = false,
    ) {
    }

    public function toArray(): array
    {
        return [
            'mode_used' => $this->modeUsed,
            'fallback_used' => $this->fallbackUsed,
            'ats_score' => $this->atsScore,
            'keywords' => [
                'matched' => $this->matchedKeywords,
                'missing' => $this->missingKeywords,
            ],
            'suggestions' => $this->suggestions,
            'optimized_latex' => $this->optimizedLatex,
        ];
    }

    /**
     * Create an instance with fallback_used flipped to true (used by OptimizationService).
     */
    public function withFallback(): self
    {
        return new self(
            modeUsed: $this->modeUsed,
            atsScore: $this->atsScore,
            matchedKeywords: $this->matchedKeywords,
            missingKeywords: $this->missingKeywords,
            suggestions: $this->suggestions,
            optimizedLatex: $this->optimizedLatex,
            fallbackUsed: true,
        );
    }
}
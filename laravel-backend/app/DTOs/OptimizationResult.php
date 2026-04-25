<?php

namespace App\DTOs;

readonly class OptimizationResult
{
    public function __construct(
        public string $modeUsed,
        public int    $atsScore,
        public array  $matchedKeywords,
        public array  $missingKeywords,
        public array  $suggestions,
        public string $optimizedLatex,
        public bool   $fallbackUsed        = false,
        // Deep Non-AI extended fields
        public int    $atsScoreBefore      = 0,
        public int    $atsScoreDelta       = 0,
        public array  $breakdown           = [],
        public array  $sectionScores       = [],
        public array  $skillGap            = [],
        public array  $bulletAnalyses      = [],
        public array  $passRate            = [],
        public array  $jobTitleConfidence  = [],
    ) {}

    public function toArray(): array
    {
        return [
            'mode_used'             => $this->modeUsed,
            'fallback_used'         => $this->fallbackUsed,
            'ats_score'             => $this->atsScore,
            'ats_score_before'      => $this->atsScoreBefore,
            'ats_score_delta'       => $this->atsScoreDelta,
            'keywords' => [
                'matched' => $this->matchedKeywords,
                'missing' => $this->missingKeywords,
            ],
            'breakdown'             => $this->breakdown,
            'section_scores'        => $this->sectionScores,
            'skill_gap'             => $this->skillGap,
            'bullet_analyses'       => $this->bulletAnalyses,
            'suggestions'           => $this->suggestions,
            'optimized_latex'       => $this->optimizedLatex,
            'pass_rate'             => $this->passRate,
            'job_title_confidence'  => $this->jobTitleConfidence,
        ];
    }

    public function withFallback(): self
    {
        return new self(
            modeUsed:           $this->modeUsed,
            atsScore:           $this->atsScore,
            matchedKeywords:    $this->matchedKeywords,
            missingKeywords:    $this->missingKeywords,
            suggestions:        $this->suggestions,
            optimizedLatex:     $this->optimizedLatex,
            fallbackUsed:       true,
            atsScoreBefore:     $this->atsScoreBefore,
            atsScoreDelta:      $this->atsScoreDelta,
            breakdown:          $this->breakdown,
            sectionScores:      $this->sectionScores,
            skillGap:           $this->skillGap,
            bulletAnalyses:     $this->bulletAnalyses,
            passRate:           $this->passRate,
            jobTitleConfidence: $this->jobTitleConfidence,
        );
    }
}

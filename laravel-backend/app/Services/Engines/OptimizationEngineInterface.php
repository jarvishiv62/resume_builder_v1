<?php

namespace App\Services\Engines;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;

/**
 * Strategy interface for all optimization engines.
 *
 * Every engine (Non-AI, Grok, Gemini) must implement this interface.
 * The OptimizationService depends only on this contract — engines are plug-and-play.
 */
interface OptimizationEngineInterface
{
    /**
     * Optimize the resume against the job description.
     *
     * @param  ResumeData  $resumeData  Parsed resume with sections and plain text.
     * @param  JDData      $jdData      Parsed JD with extracted keywords.
     * @return OptimizationResult       Unified result (same structure regardless of engine).
     *
     * @throws \RuntimeException If the engine fails and a fallback should be attempted.
     */
    public function optimize(ResumeData $resumeData, JDData $jdData): OptimizationResult;
}
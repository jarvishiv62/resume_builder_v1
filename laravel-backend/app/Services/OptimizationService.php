<?php

namespace App\Services;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;
use App\Services\Engines\GeminiEngineService;
use App\Services\Engines\GrokEngineService;
use App\Services\Engines\NonAIEngineService;
use App\Services\Engines\OpenRouterEngineService;
use App\Services\Engines\OptimizationEngineInterface;
use Illuminate\Support\Facades\Log;

/**
 * Main orchestrator for resume optimization.
 *
 * Responsibilities:
 * - Parse resume and JD into DTOs.
 * - Select the correct engine via Strategy pattern.
 * - Execute the fallback chain if an engine fails.
 * - Always return a valid OptimizationResult.
 */
class OptimizationService
{
    /**
     * Fallback chain: if mode X fails, try these modes in order.
     */
    private const FALLBACK_CHAIN = [
        'openrouter' => ['grok', 'gemini', 'non-ai'],
        'grok' => ['openrouter', 'gemini', 'non-ai'],
        'gemini' => ['openrouter', 'grok', 'non-ai'],
        'non-ai' => [],
    ];

    public function __construct(
        private readonly ResumeParserService $resumeParser,
        private readonly JDParserService $jdParser,
        private readonly NonAIEngineService $nonAIEngine,
        private readonly GrokEngineService $grokEngine,
        private readonly GeminiEngineService $geminiEngine,
        private readonly OpenRouterEngineService $openRouterEngine,
    ) {
    }

    /**
     * Optimize a resume against a job description using the specified mode.
     *
     * @param  string $latexContent    Raw LaTeX resume string
     * @param  string $jobDescription  Plain-text job description
     * @param  string $mode            'non-ai' | 'grok' | 'gemini' | 'openrouter'
     * @return OptimizationResult
     *
     * @throws \RuntimeException if all engines in the fallback chain fail
     */
    public function optimize(string $latexContent, string $jobDescription, string $mode): OptimizationResult
    {
        // 1. Parse inputs into DTOs
        $resumeData = $this->resumeParser->parse($latexContent);
        $jdData = $this->jdParser->parse($jobDescription);

        // 2. Try requested engine, then fallback chain
        $chain = array_merge([$mode], self::FALLBACK_CHAIN[$mode] ?? []);

        $lastException = null;

        foreach ($chain as $attempt) {
            try {
                Log::info("Optimization attempt with engine: {$attempt}");
                $engine = $this->resolveEngine($attempt);
                $result = $engine->optimize($resumeData, $jdData);

                // Mark as fallback if we're not on the originally requested mode
                if ($attempt !== $mode) {
                    Log::warning("Fallback to [{$attempt}] succeeded after [{$mode}] failed.");
                    return $result->withFallback();
                }

                return $result;

            } catch (\Exception $e) {
                Log::warning("Engine [{$attempt}] failed", [
                    'error' => $e->getMessage(),
                ]);
                $lastException = $e;
            }
        }

        // All engines failed
        throw new \RuntimeException(
            'All optimization engines failed. Last error: ' . $lastException?->getMessage()
        );
    }

    /**
     * Resolve a mode string to its engine implementation.
     * This is the Strategy pattern switch.
     */
    private function resolveEngine(string $mode): OptimizationEngineInterface
    {
        return match ($mode) {
            'openrouter' => $this->openRouterEngine,
            'grok' => $this->grokEngine,
            'gemini' => $this->geminiEngine,
            default => $this->nonAIEngine,
        };
    }
}
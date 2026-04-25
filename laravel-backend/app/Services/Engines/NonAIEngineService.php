<?php

namespace App\Services\Engines;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;
use App\Services\ResumeParserService;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/**
 * Non-AI deep optimization engine.
 * Delegates all heavy lifting to the Python FastAPI /optimize endpoint.
 * Returns a fully rewritten, copy-pasteable LaTeX document.
 */
class NonAIEngineService implements OptimizationEngineInterface
{
    private string $pythonServiceUrl;

    public function __construct(
        private readonly ResumeParserService $resumeParser,
    ) {
        $this->pythonServiceUrl = rtrim(config('optimization.python_nlp_url'), '/');
    }

    public function optimize(ResumeData $resumeData, JDData $jdData): OptimizationResult
    {
        $response = Http::timeout(60)
            ->post("{$this->pythonServiceUrl}/optimize", [
                'latex_content' => $resumeData->rawLatex,
                'job_description' => $jdData->rawText,
            ]);

        if (!$response->successful()) {
            throw new \RuntimeException(
                "Python deep optimizer returned {$response->status()}: " .
                substr($response->body(), 0, 300)
            );
        }

        $data = $response->json();

        Log::info('Deep Non-AI optimization complete', [
            'ats_before' => $data['ats_score_before'] ?? 0,
            'ats_after' => $data['ats_score'] ?? 0,
            'delta' => $data['ats_score_delta'] ?? 0,
        ]);

        return new OptimizationResult(
            modeUsed: 'non-ai',
            atsScore: (int) ($data['ats_score'] ?? 0),
            matchedKeywords: $data['keywords']['matched'] ?? [],
            missingKeywords: $data['keywords']['missing'] ?? [],
            suggestions: $data['suggestions'] ?? [],
            optimizedLatex: $data['optimized_latex'] ?? $resumeData->rawLatex,
            fallbackUsed: false,
        );
    }
}

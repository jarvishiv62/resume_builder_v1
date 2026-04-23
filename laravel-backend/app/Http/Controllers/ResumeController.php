<?php

namespace App\Http\Controllers;

use App\Http\Requests\OptimizeResumeRequest;
use App\Services\OptimizationService;
use App\Services\ResumeParserService;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Log;

class ResumeController extends Controller
{
    public function __construct(
        private readonly OptimizationService $optimizationService,
        private readonly ResumeParserService $resumeParser,
    ) {
    }

    /**
     * Optimize a LaTeX resume against a job description.
     *
     * POST /api/optimize-resume
     * Body:
     *   - latex_content   : string  (raw LaTeX)
     *   - job_description : string  (JD text)
     *   - mode            : string  (non-ai | grok | gemini)
     */
    public function optimize(OptimizeResumeRequest $request): JsonResponse
    {
        $latexContent = $request->input('latex_content');
        $jobDescription = $request->input('job_description');
        $mode = $request->input('mode', config('optimization.default_mode'));

        // LaTeX safety validation before handing off to any engine
        if (!$this->resumeParser->validateLatexSafety($latexContent)) {
            return response()->json([
                'error' => 'invalid_latex',
                'message' => 'The provided LaTeX content has unbalanced braces or is missing \\begin{document}/\\end{document}.',
            ], 422);
        }

        try {
            $result = $this->optimizationService->optimize(
                latexContent: $latexContent,
                jobDescription: $jobDescription,
                mode: $mode
            );

            Log::info('Resume optimization successful', [
                'mode' => $result->modeUsed,
                'ats_score' => $result->atsScore,
                'fallback' => $result->fallbackUsed,
                'user_id' => $request->user()->id,
            ]);

            return response()->json($result->toArray());

        } catch (\RuntimeException $e) {
            Log::error('All optimization engines failed', [
                'error' => $e->getMessage(),
                'user_id' => $request->user()->id,
            ]);

            return response()->json([
                'error' => 'optimization_failed',
                'message' => 'All optimization engines failed. Please try again later.',
                'detail' => app()->isLocal() ? $e->getMessage() : null,
            ], 503);

        } catch (\Exception $e) {
            Log::error('Unexpected optimization error', [
                'error' => $e->getMessage(),
                'user_id' => $request->user()->id,
            ]);

            return response()->json([
                'error' => 'server_error',
                'message' => 'An unexpected error occurred.',
            ], 500);
        }
    }
}
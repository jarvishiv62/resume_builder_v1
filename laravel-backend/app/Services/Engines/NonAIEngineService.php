<?php

namespace App\Services\Engines;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;
use App\Services\ResumeParserService;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/**
 * Non-AI (rule-based) optimization engine.
 *
 * Strategy:
 * 1. Call Python FastAPI /ats-score to get match score + matched/missing keywords.
 * 2. Generate keyword-injection suggestions (rule-based, section-aware).
 * 3. Inject missing keywords as safe LaTeX comments.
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
        $atsData = $this->fetchATSScore($resumeData, $jdData);
        $suggestions = $this->buildSuggestions($resumeData, $atsData['missing_keywords'] ?? []);
        $latex = $this->injectKeywordHints($resumeData->rawLatex, $atsData['missing_keywords'] ?? []);

        return new OptimizationResult(
            modeUsed: 'non-ai',
            atsScore: (int) ($atsData['score'] ?? 0),
            matchedKeywords: $atsData['matched_keywords'] ?? [],
            missingKeywords: $atsData['missing_keywords'] ?? [],
            suggestions: $suggestions,
            optimizedLatex: $latex,
        );
    }

    /**
     * Call Python /ats-score and return the decoded JSON array.
     *
     * @throws \RuntimeException if the Python service fails
     */
    private function fetchATSScore(ResumeData $resumeData, JDData $jdData): array
    {
        $response = Http::timeout(20)
            ->post("{$this->pythonServiceUrl}/ats-score", [
                'resume_text' => $resumeData->mergedPlainText(),
                'jd_text' => $jdData->rawText,
                'jd_keywords' => $jdData->keywords,
            ]);

        if (!$response->successful()) {
            throw new \RuntimeException(
                "Python NLP /ats-score returned {$response->status()}: {$response->body()}"
            );
        }

        return $response->json();
    }

    /**
     * Build keyword-insertion suggestions, picking the most relevant section per keyword.
     */
    private function buildSuggestions(ResumeData $resumeData, array $missingKeywords): array
    {
        $suggestions = [];

        foreach ($missingKeywords as $keyword) {
            $section = $this->pickSection($keyword, array_keys($resumeData->sections));

            $suggestions[] = [
                'type' => 'Keyword',
                'section' => ucfirst($section),
                'original' => '',
                'suggested' => "Add '{$keyword}' to your " . ucfirst($section) . ' section to improve ATS matching.',
            ];
        }

        return $suggestions;
    }

    /**
     * Heuristically pick the best section to insert a keyword.
     */
    private function pickSection(string $keyword, array $availableSections): string
    {
        $techPatterns = [
            'skills' => [
                'php',
                'python',
                'java',
                'javascript',
                'typescript',
                'react',
                'vue',
                'angular',
                'node',
                'laravel',
                'django',
                'flask',
                'docker',
                'kubernetes',
                'aws',
                'azure',
                'gcp',
                'sql',
                'mysql',
                'postgres',
                'mongodb',
                'redis',
                'git',
                'linux',
                'bash',
                'terraform',
                'ci/cd',
                'graphql',
                'rest',
                'api'
            ],
            'experience' => [
                'agile',
                'scrum',
                'leadership',
                'management',
                'communication',
                'collaboration',
                'architecture',
                'design',
                'development',
                'delivery'
            ],
        ];

        $lower = strtolower($keyword);

        foreach ($techPatterns as $sectionHint => $patterns) {
            foreach ($patterns as $pattern) {
                if (str_contains($lower, $pattern) || str_contains($pattern, $lower)) {
                    if (in_array($sectionHint, $availableSections)) {
                        return $sectionHint;
                    }
                }
            }
        }

        // Prefer experience > skills > projects > first available
        $preferred = ['experience', 'skills', 'projects'];
        foreach ($preferred as $section) {
            if (in_array($section, $availableSections)) {
                return $section;
            }
        }

        return $availableSections[0] ?? 'skills';
    }

    /**
     * Inject missing keywords as LaTeX comments so the user knows where to add them.
     * This is non-destructive — LaTeX compilation is not affected.
     */
    private function injectKeywordHints(string $latex, array $missingKeywords): string
    {
        if (empty($missingKeywords)) {
            return $latex;
        }

        $hint = implode(', ', array_slice($missingKeywords, 0, 8));

        // Try to insert after \begin{document}
        $latex = preg_replace(
            '/(\\\\begin\{document\})/',
            "$1\n% ═══════════════════════════════════════════════════════\n" .
            "% [Resume Optimizer — Non-AI Mode]\n" .
            "% Missing keywords to consider adding: {$hint}\n" .
            "% ═══════════════════════════════════════════════════════\n",
            $latex,
            1
        );

        return $latex ?? $latex;
    }
}
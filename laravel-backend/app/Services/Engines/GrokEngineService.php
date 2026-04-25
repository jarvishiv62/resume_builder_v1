<?php

namespace App\Services\Engines;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/**
 * AI optimization engine using the Groq API.
 *
 * Groq is called with a structured prompt requesting a JSON-only response.
 * The response is parsed into an OptimizationResult DTO.
 */
class GrokEngineService implements OptimizationEngineInterface
{
    private string $apiKey;
    private string $apiUrl;
    private string $model;

    public function __construct()
    {
        $this->apiKey = config('optimization.grok_api_key');
        $this->apiUrl = config('optimization.grok_api_url');
        $this->model = config('optimization.grok_model');
    }

    public function optimize(ResumeData $resumeData, JDData $jdData): OptimizationResult
    {
        if (empty($this->apiKey)) {
            throw new \RuntimeException('Groq API key is not configured.');
        }

        $response = Http::withHeaders([
            'Authorization' => "Bearer {$this->apiKey}",
            'Content-Type' => 'application/json',
        ])
            ->timeout(90)
            ->post($this->apiUrl, [
                'model' => $this->model,
                'messages' => [
                    [
                        'role' => 'system',
                        'content' => $this->systemPrompt(),
                    ],
                    [
                        'role' => 'user',
                        'content' => $this->buildUserPrompt($resumeData, $jdData),
                    ],
                ],
                'temperature' => 0.3,
                'max_tokens' => 16384,
            ]);

        if (!$response->successful()) {
            Log::error('Groq API request failed', [
                'status' => $response->status(),
                'body' => substr($response->body(), 0, 500),
            ]);
            throw new \RuntimeException("Groq API error {$response->status()}: {$response->body()}");
        }

        $rawContent = $response->json('choices.0.message.content');

        if (empty($rawContent)) {
            throw new \RuntimeException('Groq returned an empty response.');
        }

        return $this->parseResponse($rawContent, $resumeData);
    }

    private function systemPrompt(): string
    {
        return <<<'SYSTEM'
You are a LaTeX-aware resume optimizer with deep expertise in ATS (Applicant Tracking System) optimization.

Your rules:
1. ONLY modify textual content inside LaTeX commands (e.g., inside \textbf{}, item descriptions, summary text).
2. NEVER change LaTeX structure, environments, packages, or formatting commands.
3. NEVER remove or add \begin{} / \end{} blocks.
4. Rewrite bullet points using strong, quantifiable action verbs aligned with the job description.
5. Integrate missing keywords naturally — do not keyword-stuff.
6. Ensure the LaTeX compiles correctly (balanced braces, no broken syntax).
7. ALWAYS respond with valid JSON only — no markdown fences, no preamble, no commentary.
SYSTEM;
    }

    private function buildUserPrompt(ResumeData $resumeData, JDData $jdData): string
    {
        $keywords = $jdData->keywordsString();
        $resumeText = $resumeData->mergedPlainText();

        return <<<PROMPT
Keywords: {$keywords}

Resume Text: {$resumeText}

TASK: Optimize this resume for the job description above.

Requirements:
1. Add missing keywords naturally
2. Improve bullet points with action verbs and metrics
3. Ensure ATS compatibility
4. Keep professional tone

Return ONLY this JSON format (no markdown):
{
  "ats_score": 90,
  "matched_keywords": ["skill1", "skill2"],
  "missing_keywords": ["skill3", "skill4"],
  "suggestions": [
    {
      "type": "Rewrite",
      "section": "Experience",
      "original": "original bullet",
      "suggested": "improved bullet with metrics"
    }
  ],
  "optimized_latex": "complete optimized latex resume here"
}
PROMPT;
    }

    /**
     * Parse Groq's JSON response into an OptimizationResult DTO.
     */
    private function parseResponse(string $content, ResumeData $resumeData): OptimizationResult
    {
        // Strip accidental markdown fences Groq might add despite instructions
        $content = preg_replace('/^```(?:json)?\s*/m', '', $content);
        $content = preg_replace('/\s*```$/m', '', $content);
        $content = trim($content);

        try {
            $data = json_decode($content, true, 512, JSON_THROW_ON_ERROR);
        } catch (\JsonException $e) {
            Log::error('Groq response is not valid JSON', [
                'preview' => substr($content, 0, 500),
                'full_content_length' => strlen($content),
                'last_100_chars' => substr($content, -100),
                'error' => $e->getMessage(),
            ]);

            // Try to fix common JSON issues
            $content = $this->attemptJSONFix($content);

            try {
                $data = json_decode($content, true, 512, JSON_THROW_ON_ERROR);
                Log::info('Groq JSON fixed successfully');
            } catch (\JsonException $e2) {
                Log::error('Groq JSON fix attempt failed', [
                    'error' => $e2->getMessage(),
                    'fixed_preview' => substr($content, -100),
                ]);
                throw new \RuntimeException('Groq returned malformed JSON: ' . $e->getMessage());
            }
        }

        // Convert suggestions to expected format
        $formattedSuggestions = [];
        if (isset($data['suggestions']) && is_array($data['suggestions'])) {
            foreach ($data['suggestions'] as $suggestion) {
                $formattedSuggestions[] = [
                    'type' => 'Improvement',
                    'section' => 'General',
                    'original' => '',
                    'suggested' => $suggestion,
                ];
            }
        }

        return new OptimizationResult(
            modeUsed: 'groq',
            atsScore: (int) ($data['ats_score'] ?? 0),
            matchedKeywords: $data['matched_keywords'] ?? [],
            missingKeywords: $data['missing_keywords'] ?? [],
            suggestions: $formattedSuggestions,
            optimizedLatex: $data['optimized_latex'] ?? $resumeData->rawLatex,
        );
    }

    /**
     * Attempt to fix common JSON issues in Groq responses.
     */
    private function attemptJSONFix(string $content): string
    {
        // Handle truncated string in the middle
        if (preg_match('/"original":\s*"([^"]*)$/', $content, $matches)) {
            // Complete the truncated original field
            $content = preg_replace('/"original":\s*"[^"]*$/', '"original": "' . $matches[1] . '... [truncated]"', $content);
        }

        // Remove trailing commas
        $content = preg_replace('/,\s*([}\]])/', '$1', $content);

        // Fix truncated JSON by completing the structure
        if (!str_ends_with($content, '}') && !str_ends_with($content, ']')) {
            // Try to close the JSON structure
            $openBraces = substr_count($content, '{') - substr_count($content, '}');
            $openBrackets = substr_count($content, '[') - substr_count($content, ']');

            // Handle incomplete suggestion object
            if (str_contains($content, '"type": "Rewrite"') && !str_contains($content, '"suggested"')) {
                // Complete the suggestion object
                $content = rtrim($content, ", \t\n\r");
                $content .= ',';
                $content .= '"suggested": "Improved version of the bullet point"';
                $content .= '}';
                $openBraces--;
            }

            // Close the suggestions array if it's open
            if (str_contains($content, '"suggestions": [') && !str_contains($content, ']')) {
                $content .= ']';
                $openBrackets--;
            }

            // Add optimized_latex if missing
            if (!str_contains($content, '"optimized_latex"')) {
                $content .= ',';
                $content .= '"optimized_latex": ""';
                $openBraces--;
            }

            // Add missing closing brackets first, then braces
            for ($i = 0; $i < $openBrackets; $i++) {
                $content .= ']';
            }
            for ($i = 0; $i < $openBraces; $i++) {
                $content .= '}';
            }
        }

        return $content;
    }
}

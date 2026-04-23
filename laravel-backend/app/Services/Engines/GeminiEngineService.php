<?php

namespace App\Services\Engines;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/**
 * AI optimization engine using the Google Gemini API.
 *
 * Uses the generateContent endpoint with systemInstruction + user content.
 * The model is instructed to return JSON-only responses.
 */
class GeminiEngineService implements OptimizationEngineInterface
{
    private string $apiKey;
    private string $apiUrl;

    public function __construct()
    {
        $this->apiKey = config('optimization.gemini_api_key');
        $this->apiUrl = config('optimization.gemini_api_url');
    }

    public function optimize(ResumeData $resumeData, JDData $jdData): OptimizationResult
    {
        if (empty($this->apiKey)) {
            throw new \RuntimeException('Gemini API key is not configured.');
        }

        // Append API key as query param (Gemini REST requirement)
        $endpoint = "{$this->apiUrl}?key={$this->apiKey}";

        $response = Http::timeout(90)
            ->post($endpoint, [
                'system_instruction' => [
                    'parts' => [
                        ['text' => $this->systemPrompt()],
                    ],
                ],
                'contents' => [
                    [
                        'role' => 'user',
                        'parts' => [
                            ['text' => $this->buildUserPrompt($resumeData, $jdData)],
                        ],
                    ],
                ],
                'generationConfig' => [
                    'temperature' => 0.3,
                    'maxOutputTokens' => 4096,
                    'responseMimeType' => 'application/json',
                ],
            ]);

        if (!$response->successful()) {
            Log::error('Gemini API request failed', [
                'status' => $response->status(),
                'body' => substr($response->body(), 0, 500),
            ]);
            throw new \RuntimeException("Gemini API error {$response->status()}: {$response->body()}");
        }

        // Gemini response structure: candidates[0].content.parts[0].text
        $rawContent = $response->json('candidates.0.content.parts.0.text');

        if (empty($rawContent)) {
            // Check for safety filter blocks
            $finishReason = $response->json('candidates.0.finishReason');
            throw new \RuntimeException(
                "Gemini returned empty content. Finish reason: {$finishReason}"
            );
        }

        return $this->parseResponse($rawContent, $resumeData);
    }

    private function systemPrompt(): string
    {
        return <<<'SYSTEM'
You are an expert resume optimizer with deep knowledge of LaTeX typesetting and ATS systems.

Rules:
1. Only modify text content inside LaTeX commands — never alter structure, environments, or packages.
2. Rewrite bullet points with strong, specific, quantifiable action verbs aligned with the job description.
3. Integrate missing keywords naturally and contextually — no keyword stuffing.
4. Ensure all LaTeX braces remain balanced and syntax remains valid.
5. Always respond with JSON only — no markdown fences, no explanatory text.
SYSTEM;
    }

    private function buildUserPrompt(ResumeData $resumeData, JDData $jdData): string
    {
        $keywords = $jdData->keywordsString();

        return <<<PROMPT
## Job Description
{$jdData->rawText}

## Detected JD Keywords
{$keywords}

## LaTeX Resume
{$resumeData->rawLatex}

## Instructions
Optimize this LaTeX resume for the job description above. Return ONLY valid JSON with this exact structure:
{
  "ats_score": <integer 0-100>,
  "matched_keywords": ["..."],
  "missing_keywords": ["..."],
  "suggestions": [
    {
      "type": "Rewrite or Keyword",
      "section": "section name",
      "original": "original text",
      "suggested": "improved text"
    }
  ],
  "optimized_latex": "<complete optimized LaTeX>"
}
PROMPT;
    }

    /**
     * Parse Gemini's response into an OptimizationResult DTO.
     *
     * Gemini with responseMimeType: application/json should return clean JSON,
     * but we defensively strip fences in case it doesn't.
     */
    private function parseResponse(string $content, ResumeData $resumeData): OptimizationResult
    {
        $content = preg_replace('/^```(?:json)?\s*/m', '', $content);
        $content = preg_replace('/\s*```$/m', '', $content);
        $content = trim($content);

        try {
            $data = json_decode($content, true, 512, JSON_THROW_ON_ERROR);
        } catch (\JsonException $e) {
            Log::error('Gemini response is not valid JSON', [
                'preview' => substr($content, 0, 500),
                'error' => $e->getMessage(),
            ]);
            throw new \RuntimeException('Gemini returned malformed JSON: ' . $e->getMessage());
        }

        return new OptimizationResult(
            modeUsed: 'gemini',
            atsScore: (int) ($data['ats_score'] ?? 0),
            matchedKeywords: $data['matched_keywords'] ?? [],
            missingKeywords: $data['missing_keywords'] ?? [],
            suggestions: $data['suggestions'] ?? [],
            optimizedLatex: $data['optimized_latex'] ?? $resumeData->rawLatex,
        );
    }
}
<?php

namespace App\Services\Engines;

use App\DTOs\JDData;
use App\DTO\OptimizationResult;
use App\DTOs\ResumeData;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/**
 * AI optimization engine using the OpenRouter API.
 *
 * OpenRouter provides access to multiple AI models through a single API.
 * This service uses Claude 3.5 Sonnet for high-quality resume optimization.
 */
class OpenRouterEngineService implements OptimizationEngineInterface
{
    private string $apiKey;
    private string $apiUrl;
    private string $model;

    public function __construct()
    {
        $this->apiKey = config('optimization.openrouter_api_key');
        $this->apiUrl = config('optimization.openrouter_api_url');
        $this->model = config('optimization.openrouter_model');
    }

    public function optimize(ResumeData $resumeData, JDData $jdData): OptimizationResult
    {
        if (empty($this->apiKey)) {
            throw new \RuntimeException('OpenRouter API key is not configured.');
        }

        $response = Http::withHeaders([
            'Authorization' => "Bearer {$this->apiKey}",
            'Content-Type' => 'application/json',
            'HTTP-Referer' => 'https://resume-optimizer.app',
            'X-Title' => 'Resume Optimizer',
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
                'max_tokens' => 4000,
            ]);

        if (!$response->successful()) {
            Log::error('OpenRouter API request failed', [
                'status' => $response->status(),
                'body' => substr($response->body(), 0, 500),
            ]);
            throw new \RuntimeException("OpenRouter API error {$response->status()}: {$response->body()}");
        }

        $rawContent = $response->json('choices.0.message.content');

        if (empty($rawContent)) {
            throw new \RuntimeException('OpenRouter returned an empty response.');
        }

        return $this->parseResponse($rawContent, $resumeData);
    }

    private function systemPrompt(): string
    {
        return <<<'SYSTEM'
You are an expert resume optimizer with deep knowledge of ATS (Applicant Tracking System) optimization and modern hiring practices.

Your task is to analyze a resume against a job description and provide actionable improvements.

Key focus areas:
1. ATS keyword matching and optimization
2. Quantifiable achievements and metrics
3. Strong action verbs and impact statements
4. Professional formatting and structure
5. Industry-specific best practices

Always provide constructive, specific feedback that helps the candidate improve their resume's effectiveness.
SYSTEM;
    }

    private function buildUserPrompt(ResumeData $resumeData, JDData $jdData): string
    {
        $keywords = $jdData->keywordsString();

        return <<<PROMPT
## Job Description
{$jdData->rawText}

## Job Description Keywords
{$keywords}

## Resume
```latex
{$resumeData->rawLatex}
```

## Your Task
Analyze resume against job description and provide:

1. ATS match score (0-100)
2. Matched keywords from JD
3. Missing keywords to add
4. Specific suggestions for improvement
5. Do NOT include optimized_latex field

Respond ONLY with this JSON (no markdown fences, no preamble):
{
  "ats_score": 85,
  "matched_keywords": ["skill1", "skill2"],
  "missing_keywords": ["skill3", "skill4"],
  "suggestions": [
    {
      "type": "Rewrite",
      "section": "Experience",
      "original": "original bullet text",
      "suggested": "improved bullet text"
    }
  ]
}
PROMPT;
    }

    /**
     * Parse OpenRouter's JSON response into an OptimizationResult DTO.
     */
    private function parseResponse(string $content, ResumeData $resumeData): OptimizationResult
    {
        // Strip accidental markdown fences OpenRouter might add despite instructions
        $content = preg_replace('/^```(?:json)?\s*/m', '', $content);
        $content = preg_replace('/\s*```$/m', '', $content);
        $content = trim($content);

        try {
            $data = json_decode($content, true, 512, JSON_THROW_ON_ERROR);
        } catch (\JsonException $e) {
            Log::error('OpenRouter response is not valid JSON', [
                'preview' => substr($content, 0, 500),
                'full_length' => strlen($content),
                'last_100_chars' => substr($content, -100),
                'error' => $e->getMessage(),
            ]);

            // Try to fix truncated JSON
            $content = $this->attemptJSONFix($content);

            try {
                $data = json_decode($content, true, 512, JSON_THROW_ON_ERROR);
                Log::info('OpenRouter JSON fixed successfully');
            } catch (\JsonException $e2) {
                Log::error('OpenRouter JSON fix attempt failed', [
                    'error' => $e2->getMessage(),
                    'fixed_preview' => substr($content, -100),
                ]);
                throw new \RuntimeException('OpenRouter returned malformed JSON: ' . $e->getMessage());
            }
        }

        return new OptimizationResult(
            modeUsed: 'openrouter',
            atsScore: (int) ($data['ats_score'] ?? 0),
            matchedKeywords: $data['matched_keywords'] ?? [],
            missingKeywords: $data['missing_keywords'] ?? [],
            suggestions: $data['suggestions'] ?? [],
            optimizedLatex: $resumeData->rawLatex, // Always return original LaTeX
        );
    }

    /**
     * Attempt to fix common JSON issues in OpenRouter responses.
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
                $content .= '"suggested": "Improved version of bullet point"';
                $content .= '}';
                $openBraces--;
            }

            // Close suggestions array if it's open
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

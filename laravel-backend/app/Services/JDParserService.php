<?php

namespace App\Services;

use App\DTOs\JDData;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

/**
 * Parses a Job Description string into a JDData DTO.
 * Calls the Python FastAPI NLP microservice for keyword extraction.
 * Falls back to a PHP-native extractor if the Python service is unreachable.
 */
class JDParserService
{
    private string $pythonServiceUrl;

    public function __construct()
    {
        $this->pythonServiceUrl = rtrim(config('optimization.python_nlp_url'), '/');
    }

    /**
     * Parse job description text into JDData.
     */
    public function parse(string $jobDescription): JDData
    {
        $normalized = $this->normalizeText($jobDescription);
        $keywords   = $this->extractKeywords($normalized);

        return new JDData(
            rawText:        $jobDescription,
            keywords:       $keywords,
            normalizedText: $normalized,
        );
    }

    /**
     * Normalize JD text: strip HTML, collapse whitespace, trim.
     */
    private function normalizeText(string $text): string
    {
        $text = strip_tags($text);
        $text = html_entity_decode($text, ENT_QUOTES, 'UTF-8');
        $text = preg_replace('/\s+/', ' ', $text);
        return trim($text);
    }

    /**
     * Extract keywords via Python NLP microservice.
     * Falls back to PHP extraction on failure.
     *
     * @return string[] List of keyword strings
     */
    private function extractKeywords(string $text): array
    {
        try {
            $response = Http::timeout(10)
                ->post("{$this->pythonServiceUrl}/extract-keywords", [
                    'text'        => $text,
                    'max_keywords' => 40,
                ]);

            if ($response->successful()) {
                $keywords = $response->json('keywords', []);

                if (! empty($keywords)) {
                    Log::debug('JD keywords extracted via Python NLP', ['count' => count($keywords)]);
                    return $keywords;
                }
            }

            Log::warning('Python NLP returned empty/failed keyword response', [
                'status' => $response->status(),
                'body'   => substr($response->body(), 0, 200),
            ]);

        } catch (\Exception $e) {
            Log::error('Python NLP service unreachable for keyword extraction', [
                'error' => $e->getMessage(),
                'url'   => $this->pythonServiceUrl,
            ]);
        }

        // PHP fallback
        Log::info('Using PHP fallback keyword extractor');
        return $this->phpFallbackExtractor($text);
    }

    /**
     * PHP-native fallback: frequency-based keyword extraction with stopword filtering.
     *
     * @return string[]
     */
    private function phpFallbackExtractor(string $text): array
    {
        $stopWords = [
            'the', 'and', 'or', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'must', 'shall', 'can', 'need', 'ought', 'used',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as', 'into',
            'through', 'during', 'including', 'until', 'against', 'among', 'throughout',
            'a', 'an', 'this', 'that', 'these', 'those', 'we', 'our', 'you', 'your',
            'their', 'its', 'who', 'which', 'what', 'when', 'where', 'how', 'not',
            'also', 'such', 'other', 'more', 'work', 'working', 'team', 'new', 'role',
            'job', 'position', 'candidate', 'experience', 'ability', 'strong', 'good',
            'excellent', 'required', 'preferred', 'knowledge', 'understanding', 'skills',
        ];

        // Tokenize
        preg_match_all('/\b[a-zA-Z][a-zA-Z0-9+#.\-]{2,}\b/', $text, $matches);
        $words = array_map('strtolower', $matches[0]);

        // Filter
        $filtered = array_filter(
            $words,
            fn ($w) => ! in_array($w, $stopWords) && strlen($w) >= 3
        );

        // Count frequency
        $frequency = array_count_values($filtered);
        arsort($frequency);

        // Return top 40, restore original casing for well-known tech terms
        $topWords = array_keys(array_slice($frequency, 0, 40));

        return array_map(fn ($w) => $this->restoreCase($w, $text), $topWords);
    }

    /**
     * Attempt to restore original casing for acronyms and proper nouns (e.g., "AWS", "React").
     */
    private function restoreCase(string $lower, string $originalText): string
    {
        // Match the word in original text preserving casing
        if (preg_match('/\b' . preg_quote($lower, '/') . '\b/i', $originalText, $match)) {
            return $match[0];
        }
        return $lower;
    }
}
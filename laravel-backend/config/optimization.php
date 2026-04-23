<?php

return [

    /*
    |--------------------------------------------------------------------------
    | Default Optimization Mode
    |--------------------------------------------------------------------------
    | Supported: "non-ai", "grok", "gemini"
    */
    'default_mode' => env('DEFAULT_OPTIMIZATION_MODE', 'non-ai'),

    /*
    |--------------------------------------------------------------------------
    | Python NLP Microservice (FastAPI)
    |--------------------------------------------------------------------------
    | Used by Non-AI engine and JDParserService for keyword extraction + ATS scoring.
    */
    'python_nlp_url' => env('PYTHON_NLP_URL', 'http://localhost:8001'),

    /*
    |--------------------------------------------------------------------------
    | Groq API Configuration
    |--------------------------------------------------------------------------
    */
    'grok_api_key' => env('GROK_API_KEY', ''),
    'grok_api_url' => env('GROK_API_URL', 'https://api.groq.com/openai/v1/chat/completions'),
    'grok_model' => env('GROK_MODEL', 'llama-3.3-70b-versatile'),

    /*
    |--------------------------------------------------------------------------
    | OpenRouter AI Configuration
    |--------------------------------------------------------------------------
    */
    'openrouter_api_key' => env('OPENROUTER_API_KEY', ''),
    'openrouter_api_url' => env('OPENROUTER_API_URL', 'https://openrouter.ai/api/v1/chat/completions'),
    'openrouter_model' => env('OPENROUTER_MODEL', 'anthropic/claude-3-haiku'),

    /*
    |--------------------------------------------------------------------------
    | Gemini (Google) Configuration
    |--------------------------------------------------------------------------
    | Uses the gemini-2.0-flash model for speed/cost balance.
    */
    'gemini_api_key' => env('GEMINI_API_KEY', ''),
    'gemini_api_url' => env(
        'GEMINI_API_URL',
        'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent'
    ),

    /*
    |--------------------------------------------------------------------------
    | Fallback Chain
    |--------------------------------------------------------------------------
    | If a mode fails, these are tried in order before throwing an exception.
    */
    'fallback_chain' => [
        'grok' => ['gemini', 'non-ai'],
        'gemini' => ['non-ai'],
        'non-ai' => [],
    ],

];
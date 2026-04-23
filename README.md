# 📄 LaTeX Resume Optimizer

A full-stack hybrid resume optimizer that supports **AI-powered** (Grok, Gemini) and **rule-based** (Non-AI) optimization modes, built for LaTeX resumes.

---

## 🏗 Architecture

```
resume-optimizer/
├── laravel-backend/    # PHP 8.3 + Laravel 11 — API-first, Sanctum auth
├── python-nlp/         # Python 3.12 + FastAPI — TF-IDF/RAKE NLP microservice
├── nextjs-frontend/    # Next.js 14 — Monaco editor, diff viewer, ATS score UI
└── docker-compose.yml  # Wires all 3 services + MySQL
```

### Request Flow
```
Next.js → POST /api/optimize-resume (Bearer token)
  → Laravel ResumeController
    → ResumeParserService  (parse LaTeX sections)
    → JDParserService      (extract keywords via Python FastAPI)
    → OptimizationService  (Strategy pattern: resolve engine)
      ├── non-ai  → NonAIEngineService → Python /ats-score
      ├── grok    → GrokEngineService  → xAI Grok API
      └── gemini  → GeminiEngineService→ Google Gemini API
    → Fallback chain: grok → gemini → non-ai
  → Unified JSON response → Next.js (ATS score + diff + suggestions)
```

---

## 🚀 Quick Start (Docker)

### 1. Clone and configure

```bash
git clone <repo>
cd resume-optimizer
cp .env.example .env
```

Edit `.env` with your API keys:
```env
GROK_API_KEY=your_grok_key_here
GEMINI_API_KEY=your_gemini_key_here
```

### 2. Start all services

```bash
docker compose up --build
```

| Service        | URL                        |
|----------------|---------------------------|
| Next.js UI     | http://localhost:3000      |
| Laravel API    | http://localhost:8000/api  |
| Python NLP     | http://localhost:8001      |
| MySQL          | localhost:3306             |

### 3. Register and use

1. Open http://localhost:3000/register
2. Create an account
3. Paste your LaTeX resume + job description
4. Select a mode (⚡ Fast / 🧠 Grok / 🌐 Gemini)
5. Click **Optimize Resume**

---

## 🧑‍💻 Local Dev (Without Docker)

### Laravel Backend

```bash
cd laravel-backend
composer install
cp .env.example .env
php artisan key:generate
php artisan migrate
php artisan serve --port=8000
```

### Python NLP

```bash
cd python-nlp
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port=8001
```

### Next.js Frontend

```bash
cd nextjs-frontend
npm install
npm run dev
```

---

## 🔑 API Keys

| Provider | Where to get                                          |
|----------|------------------------------------------------------|
| Grok     | https://console.x.ai → API Keys                      |
| Gemini   | https://aistudio.google.com/app/apikey               |

Set them in `laravel-backend/.env`:
```env
GROK_API_KEY=xai-...
GEMINI_API_KEY=AIza...
```

---

## 🔄 Optimization Modes

| Mode     | Engine               | Cost     | Speed    | Quality  |
|----------|---------------------|----------|----------|----------|
| `non-ai` | Python TF-IDF/RAKE  | Free     | ~200ms   | Basic    |
| `grok`   | xAI Grok API        | Paid     | ~5-15s   | High     |
| `gemini` | Google Gemini API   | Paid     | ~5-15s   | High     |

**Fallback chain:** `grok` → `gemini` → `non-ai` (automatic on failure)

---

## 🌐 API Reference

### Auth
| Method | Endpoint         | Auth     | Description        |
|--------|-----------------|----------|--------------------|
| POST   | `/api/register` | None     | Register user      |
| POST   | `/api/login`    | None     | Login + get token  |
| POST   | `/api/logout`   | Bearer   | Revoke token       |
| GET    | `/api/me`       | Bearer   | Get current user   |

### Optimization
| Method | Endpoint                 | Auth   | Body                                              |
|--------|--------------------------|--------|---------------------------------------------------|
| POST   | `/api/optimize-resume`   | Bearer | `{ latex_content, job_description, mode }`        |

**Response:**
```json
{
  "mode_used": "grok",
  "fallback_used": false,
  "ats_score": 78,
  "keywords": {
    "matched": ["React", "Docker", "CI/CD"],
    "missing": ["Kubernetes", "GraphQL"]
  },
  "suggestions": [
    {
      "type": "Rewrite",
      "section": "Experience",
      "original": "Worked on backend features",
      "suggested": "Engineered RESTful APIs serving 50k+ daily requests using Python/FastAPI"
    }
  ],
  "optimized_latex": "\\documentclass{...}..."
}
```

### Python NLP (Internal — called by Laravel)
| Method | Endpoint              | Description              |
|--------|-----------------------|--------------------------|
| POST   | `/extract-keywords`   | TF-IDF + RAKE keywords   |
| POST   | `/parse-latex`        | LaTeX section parser     |
| POST   | `/ats-score`          | Match score calculator   |
| GET    | `/health`             | Health check             |

---

## 🔐 Security Notes

- All `/api/optimize-resume` calls require a valid Sanctum Bearer token
- JD input is HTML-stripped in `OptimizeResumeRequest`
- LaTeX is validated for balanced braces and `\begin{document}` before processing
- AI engines only modify text content inside LaTeX commands — structure is never touched
- API keys are never exposed to the frontend

---

## 📦 Adding a New AI Engine

1. Create `app/Services/Engines/YourEngineService.php` implementing `OptimizationEngineInterface`
2. Register it in `OptimizationServiceProvider`
3. Add it to the `match()` in `OptimizationService::resolveEngine()`
4. Add it to `config/optimization.php` fallback chain
5. Add the mode to `OptimizeResumeRequest` validation rules
6. Add the UI button to `ModeSelector.tsx`

// ─── Optimization modes ──────────────────────────────────────────────────────
export type OptimizationMode = 'non-ai' | 'grok' | 'gemini';

// ─── API Request ─────────────────────────────────────────────────────────────
export interface OptimizeRequest {
  latex_content:   string;
  job_description: string;
  mode:            OptimizationMode;
}

// ─── API Response ─────────────────────────────────────────────────────────────
export interface Suggestion {
  type:      'Keyword' | 'Rewrite';
  section:   string;
  original:  string;
  suggested: string;
}

export interface OptimizationResult {
  mode_used:       OptimizationMode;
  fallback_used:   boolean;
  ats_score:       number;
  keywords: {
    matched: string[];
    missing: string[];
  };
  suggestions:     Suggestion[];
  optimized_latex: string;
}

// ─── Auth ─────────────────────────────────────────────────────────────────────
export interface User {
  id:         number;
  name:       string;
  email:      string;
  created_at: string;
}

export interface AuthResponse {
  message:      string;
  access_token: string;
  token_type:   string;
  user:         User;
}

export interface LoginRequest {
  email:    string;
  password: string;
}

export interface RegisterRequest {
  name:                  string;
  email:                 string;
  password:              string;
  password_confirmation: string;
}

// ─── Diff ─────────────────────────────────────────────────────────────────────
export interface DiffLine {
  type:    'unchanged' | 'added' | 'removed';
  content: string;
  lineNum: number;
}

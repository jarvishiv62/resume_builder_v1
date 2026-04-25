export type OptimizationMode = 'non-ai' | 'grok' | 'gemini';

export interface OptimizeRequest {
  latex_content:   string;
  job_description: string;
  mode:            OptimizationMode;
}

export interface Suggestion {
  type:         string;
  section:      string;
  original:     string;
  suggested:    string;
  impact?:      number;
  issues?:      string[];
  change_color?: 'green' | 'purple' | 'blue';
  junior_priority?: boolean;
}

export interface SectionScore {
  score:    number;
  feedback: string[];
  label:    string;
}

export interface SkillCoverage {
  display_name:  string;
  score:         number;
  jd_requires:   string[];
  resume_has:    string[];
  missing:       string[];
  total_jd_req:  number;
}

export interface BulletAnalysis {
  original:     string;
  issues:       string[];
  rewritten:    string;
  section:      string;
  impact_score: number;
  has_metric:   boolean;
}

export interface ATSBreakdown {
  keyword_score: number;
  skill_score:   number;
  bullet_score:  number;
  section_score: number;
  match_types:   { exact: number; phrase: number; synonym: number; stem: number };
  weights:       { keyword: number; skill: number; bullet: number; section: number };
}

export interface PassRate {
  pass_rate:    string;
  pass_percent: number;
  status:       'good' | 'warning' | 'danger';
  message:      string;
}

export interface JobTitleConfidence {
  matched_role: string;
  confidence:   number;
  status:       'good' | 'warning' | 'danger';
  message:      string;
}

export interface OptimizationResult {
  mode_used:            OptimizationMode;
  fallback_used:        boolean;
  ats_score:            number;
  ats_score_before:     number;
  ats_score_delta:      number;
  keywords: {
    matched: string[];
    missing: string[];
  };
  breakdown:            ATSBreakdown;
  section_scores:       Record<string, SectionScore>;
  skill_gap: {
    coverage_by_category: Record<string, SkillCoverage>;
    missing_categories:   string[];
  };
  bullet_analyses:      BulletAnalysis[];
  suggestions:          Suggestion[];
  optimized_latex:      string;
  pass_rate:            PassRate;
  job_title_confidence: JobTitleConfidence;
}

export interface User { id: number; name: string; email: string; created_at: string; }
export interface AuthResponse { message: string; access_token: string; token_type: string; user: User; }
export interface LoginRequest { email: string; password: string; }
export interface RegisterRequest { name: string; email: string; password: string; password_confirmation: string; }
export interface DiffLine { type: 'unchanged' | 'added' | 'removed'; content: string; lineNum: number; }

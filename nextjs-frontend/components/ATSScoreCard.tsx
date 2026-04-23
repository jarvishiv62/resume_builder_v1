'use client';

import { OptimizationMode } from '@/types';

interface ATSScoreCardProps {
  score:           number;
  matchedKeywords: string[];
  missingKeywords: string[];
  modeUsed:        OptimizationMode;
  fallbackUsed:    boolean;
}

const RADIUS       = 45;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS; // ≈ 283

function getScoreColor(score: number): string {
  if (score >= 75) return '#3ecf8e';
  if (score >= 50) return '#f97316';
  return '#ef4444';
}

function getScoreLabel(score: number): string {
  if (score >= 80) return 'Excellent Match';
  if (score >= 65) return 'Good Match';
  if (score >= 45) return 'Moderate Match';
  return 'Needs Work';
}

const MODE_LABELS: Record<OptimizationMode, string> = {
  'non-ai': '⚡ Fast Mode',
  'grok':   '🧠 Grok AI',
  'gemini': '🌐 Gemini AI',
};

export default function ATSScoreCard({
  score,
  matchedKeywords,
  missingKeywords,
  modeUsed,
  fallbackUsed,
}: ATSScoreCardProps) {
  const clampedScore  = Math.min(100, Math.max(0, score));
  const strokeOffset  = CIRCUMFERENCE - (clampedScore / 100) * CIRCUMFERENCE;
  const color         = getScoreColor(clampedScore);

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-5">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold uppercase tracking-widest text-[var(--text-muted)]">
          ATS Match Score
        </h3>
        <div className="flex items-center gap-2">
          <span className="text-xs px-2 py-0.5 rounded-full bg-[var(--bg-secondary)] text-[var(--text-muted)]">
            {MODE_LABELS[modeUsed]}
          </span>
          {fallbackUsed && (
            <span className="text-xs px-2 py-0.5 rounded-full bg-orange-500/20 text-orange-400">
              ⚠ Fallback
            </span>
          )}
        </div>
      </div>

      {/* Score Ring */}
      <div className="flex items-center gap-6 mb-5">
        <div className="relative flex-shrink-0">
          <svg width="120" height="120" viewBox="0 0 110 110" className="ats-ring -rotate-90">
            {/* Track */}
            <circle
              cx="55" cy="55" r={RADIUS}
              fill="none" stroke="var(--border)" strokeWidth="8"
            />
            {/* Progress */}
            <circle
              cx="55" cy="55" r={RADIUS}
              fill="none"
              stroke={color}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={CIRCUMFERENCE}
              strokeDashoffset={strokeOffset}
              className="progress transition-all duration-1000 ease-out"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-2xl font-bold" style={{ color }}>
              {clampedScore}
            </span>
            <span className="text-[10px] text-[var(--text-muted)]">/ 100</span>
          </div>
        </div>

        <div className="flex flex-col gap-1">
          <p className="text-base font-semibold" style={{ color }}>
            {getScoreLabel(clampedScore)}
          </p>
          <p className="text-xs text-[var(--text-muted)]">
            {matchedKeywords.length} of {matchedKeywords.length + missingKeywords.length} keywords matched
          </p>
        </div>
      </div>

      {/* Keywords */}
      <div className="grid grid-cols-2 gap-3">
        {/* Matched */}
        <div>
          <p className="text-xs font-semibold text-[var(--accent-green)] mb-2">
            ✓ Matched ({matchedKeywords.length})
          </p>
          <div className="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto">
            {matchedKeywords.slice(0, 20).map((kw) => (
              <span
                key={kw}
                className="text-[11px] px-2 py-0.5 rounded-full bg-green-500/10 text-green-400 border border-green-500/30"
              >
                {kw}
              </span>
            ))}
          </div>
        </div>

        {/* Missing */}
        <div>
          <p className="text-xs font-semibold text-[var(--accent-red)] mb-2">
            ✗ Missing ({missingKeywords.length})
          </p>
          <div className="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto">
            {missingKeywords.slice(0, 20).map((kw) => (
              <span
                key={kw}
                className="text-[11px] px-2 py-0.5 rounded-full bg-red-500/10 text-red-400 border border-red-500/30"
              >
                {kw}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

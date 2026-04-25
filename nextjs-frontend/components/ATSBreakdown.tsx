'use client';

import { ATSBreakdown as ATSBreakdownType } from '@/types';

interface ATSBreakdownProps {
  breakdown:       ATSBreakdownType;
  scoreBefore:     number;
  scoreAfter:      number;
  scoreDelta:      number;
}

const SIGNAL_LABELS: Record<string, { label: string; color: string; desc: string }> = {
  keyword_score: { label: 'Keyword Match',    color: '#4f8ef7', desc: 'Exact + synonym + phrase matches' },
  skill_score:   { label: 'Skill Coverage',   color: '#a855f7', desc: 'Skill category coverage vs JD' },
  bullet_score:  { label: 'Bullet Quality',   color: '#3ecf8e', desc: 'Action verbs + metrics + length' },
  section_score: { label: 'Section Quality',  color: '#f97316', desc: 'Completeness of each section' },
};

export default function ATSBreakdownPanel({
  breakdown,
  scoreBefore,
  scoreAfter,
  scoreDelta,
}: ATSBreakdownProps) {
  const signals = ['keyword_score', 'skill_score', 'bullet_score', 'section_score'] as const;

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">ATS Score Breakdown</h3>
        {/* Delta badge */}
        {scoreDelta !== 0 && (
          <div className={`flex items-center gap-1.5 text-xs font-semibold px-3 py-1 rounded-full
            ${scoreDelta > 0
              ? 'bg-green-500/15 text-green-400 border border-green-500/30'
              : 'bg-red-500/15 text-red-400 border border-red-500/30'}`}>
            {scoreDelta > 0 ? '▲' : '▼'} {Math.abs(scoreDelta)} pts after optimization
          </div>
        )}
      </div>

      {/* Before / After score comparison */}
      <div className="grid grid-cols-2 gap-3 mb-5">
        <div className="rounded-lg bg-[var(--bg-secondary)] border border-[var(--border)] p-3 text-center">
          <p className="text-[10px] text-[var(--text-muted)] uppercase tracking-wide mb-1">Before</p>
          <p className="text-2xl font-bold text-[var(--text-muted)]">{scoreBefore}</p>
        </div>
        <div className="rounded-lg bg-[var(--bg-secondary)] border border-green-500/30 p-3 text-center">
          <p className="text-[10px] text-green-400 uppercase tracking-wide mb-1">After</p>
          <p className="text-2xl font-bold text-green-400">{scoreAfter}</p>
        </div>
      </div>

      {/* Signal bars */}
      <div className="flex flex-col gap-3">
        {signals.map((key) => {
          const value  = (breakdown as any)[key] ?? 0;
          const meta   = SIGNAL_LABELS[key];
          const weight = (breakdown.weights as any)[key.replace('_score', '')] ?? 0;
          return (
            <div key={key}>
              <div className="flex items-center justify-between mb-1">
                <div>
                  <span className="text-xs font-medium text-[var(--text-primary)]">{meta.label}</span>
                  <span className="text-[10px] text-[var(--text-muted)] ml-2">{meta.desc}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] text-[var(--text-muted)]">
                    {Math.round(weight * 100)}% weight
                  </span>
                  <span className="text-xs font-semibold" style={{ color: meta.color }}>
                    {value}
                  </span>
                </div>
              </div>
              <div className="h-2 bg-[var(--bg-secondary)] rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-700"
                  style={{ width: `${value}%`, background: meta.color }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* Match type breakdown */}
      {breakdown.match_types && (
        <div className="mt-4 pt-4 border-t border-[var(--border)]">
          <p className="text-[10px] font-semibold text-[var(--text-muted)] uppercase tracking-wide mb-2">
            Keyword Match Types
          </p>
          <div className="flex gap-3 flex-wrap">
            {Object.entries(breakdown.match_types).map(([type, count]) => (
              <div key={type} className="flex items-center gap-1.5 text-xs text-[var(--text-muted)]">
                <span className="inline-block w-2 h-2 rounded-full bg-[var(--accent-blue)]" />
                <span className="capitalize">{type}</span>
                <span className="font-semibold text-[var(--text-primary)]">{count as number}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

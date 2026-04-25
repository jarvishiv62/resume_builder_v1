'use client';

import { useState } from 'react';
import { BulletAnalysis } from '@/types';

interface BulletAnalysisProps {
  bullets: BulletAnalysis[];
}

const ISSUE_BADGES: Record<string, { label: string; color: string }> = {
  weak_verb:     { label: 'Weak Verb',    color: 'bg-purple-500/15 text-purple-400 border-purple-500/30' },
  no_metric:     { label: 'No Metric',    color: 'bg-orange-500/15 text-orange-400 border-orange-500/30' },
  passive_voice: { label: 'Passive',      color: 'bg-red-500/15 text-red-400 border-red-500/30' },
  too_short:     { label: 'Too Short',    color: 'bg-yellow-500/15 text-yellow-400 border-yellow-500/30' },
  too_long:      { label: 'Too Long',     color: 'bg-blue-500/15 text-blue-400 border-blue-500/30' },
};

export default function BulletAnalysisPanel({ bullets }: BulletAnalysisProps) {
  const [expanded, setExpanded] = useState<number | null>(null);
  const problemBullets = bullets.filter((b) => b.issues.length > 0);

  if (!problemBullets.length) {
    return (
      <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-5 text-center">
        <p className="text-sm text-green-400">✓ All bullets look strong!</p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
      <div className="px-4 py-3 border-b border-[var(--border)] bg-[var(--bg-secondary)] flex items-center justify-between">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">Bullet Analysis</h3>
        <span className="text-xs text-[var(--text-muted)]">
          {problemBullets.length} bullet{problemBullets.length !== 1 ? 's' : ''} improved
        </span>
      </div>

      <div className="divide-y divide-[var(--border)]">
        {problemBullets.map((bullet, idx) => (
          <div key={idx}>
            <button
              className="w-full px-4 py-3 text-left hover:bg-[var(--bg-secondary)] transition-colors"
              onClick={() => setExpanded(expanded === idx ? null : idx)}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  {/* Issue badges */}
                  <div className="flex flex-wrap gap-1 mb-2">
                    {bullet.issues.map((issue) => {
                      const badge = ISSUE_BADGES[issue];
                      return badge ? (
                        <span
                          key={issue}
                          className={`text-[10px] px-1.5 py-0.5 rounded border font-semibold ${badge.color}`}
                        >
                          {badge.label}
                        </span>
                      ) : null;
                    })}
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-[var(--bg-secondary)] text-[var(--text-muted)] capitalize">
                      {bullet.section}
                    </span>
                  </div>
                  <p className="text-xs text-[var(--text-muted)] font-mono truncate">
                    {bullet.original}
                  </p>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  <span className="text-xs font-semibold text-orange-400">
                    +{bullet.impact_score}pts
                  </span>
                  <span className="text-[var(--text-muted)] text-xs">
                    {expanded === idx ? '▲' : '▼'}
                  </span>
                </div>
              </div>
            </button>

            {expanded === idx && (
              <div className="px-4 pb-4 space-y-2 bg-[var(--bg-secondary)]">
                <div className="rounded-lg bg-red-500/8 border border-red-500/20 p-3">
                  <p className="text-[10px] font-semibold text-red-400 mb-1 uppercase tracking-wide">
                    Original
                  </p>
                  <p className="text-xs font-mono text-[var(--text-primary)] leading-relaxed">
                    {bullet.original}
                  </p>
                </div>
                <div className="rounded-lg bg-purple-500/8 border border-purple-500/20 p-3">
                  <p className="text-[10px] font-semibold text-purple-400 mb-1 uppercase tracking-wide">
                    Rewritten (applied in output LaTeX)
                  </p>
                  <p className="text-xs font-mono text-[var(--text-primary)] leading-relaxed">
                    {bullet.rewritten}
                  </p>
                </div>
                {!bullet.has_metric && (
                  <div className="rounded-lg bg-orange-500/8 border border-orange-500/20 p-2">
                    <p className="text-[10px] text-orange-400">
                      💡 Tip: Add a metric to this bullet (e.g. "reduced load time by 40%", "handled 5k+ requests/day")
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

'use client';

import { useState } from 'react';
import { SectionScore } from '@/types';

interface SectionScoreCardsProps {
  sectionScores: Record<string, SectionScore>;
}

const SECTION_ICONS: Record<string, string> = {
  summary:    '📝',
  skills:     '⚙️',
  experience: '💼',
  projects:   '🚀',
};

function getBarColor(score: number): string {
  if (score >= 75) return '#3ecf8e';
  if (score >= 50) return '#f97316';
  return '#ef4444';
}

function getScoreBadge(score: number): { label: string; color: string } {
  if (score >= 80) return { label: 'Excellent', color: 'text-green-400 bg-green-500/10 border-green-500/30' };
  if (score >= 60) return { label: 'Good',      color: 'text-blue-400 bg-blue-500/10 border-blue-500/30'   };
  if (score >= 40) return { label: 'Fair',       color: 'text-orange-400 bg-orange-500/10 border-orange-500/30' };
  return             { label: 'Needs Work',      color: 'text-red-400 bg-red-500/10 border-red-500/30'     };
}

export default function SectionScoreCards({ sectionScores }: SectionScoreCardsProps) {
  const [expandedSection, setExpandedSection] = useState<string | null>(null);
  const entries = Object.entries(sectionScores);

  if (!entries.length) return null;

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
      <div className="px-4 py-3 border-b border-[var(--border)] bg-[var(--bg-secondary)]">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">Section Quality</h3>
      </div>

      <div className="divide-y divide-[var(--border)]">
        {entries.map(([key, data]) => {
          const color  = getBarColor(data.score);
          const badge  = getScoreBadge(data.score);
          const isOpen = expandedSection === key;
          const icon   = SECTION_ICONS[key] ?? '📄';

          return (
            <div key={key}>
              <button
                className="w-full px-4 py-3 text-left hover:bg-[var(--bg-secondary)] transition-colors"
                onClick={() => setExpandedSection(isOpen ? null : key)}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span>{icon}</span>
                    <span className="text-sm font-medium text-[var(--text-primary)]">
                      {data.label ?? key}
                    </span>
                    <span className={`text-[10px] px-2 py-0.5 rounded-full border font-semibold ${badge.color}`}>
                      {badge.label}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-bold" style={{ color }}>
                      {data.score}
                    </span>
                    <span className="text-[var(--text-muted)] text-xs">{isOpen ? '▲' : '▼'}</span>
                  </div>
                </div>
                {/* Progress bar */}
                <div className="h-1.5 bg-[var(--bg-secondary)] rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{ width: `${data.score}%`, background: color }}
                  />
                </div>
              </button>

              {/* Expanded feedback */}
              {isOpen && data.feedback && data.feedback.length > 0 && (
                <div className="px-4 pb-3 bg-[var(--bg-secondary)]">
                  <ul className="space-y-1.5">
                    {data.feedback.map((fb, i) => (
                      <li key={i} className="flex items-start gap-2 text-xs text-[var(--text-muted)]">
                        <span className="text-orange-400 mt-0.5 flex-shrink-0">→</span>
                        <span>{fb}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

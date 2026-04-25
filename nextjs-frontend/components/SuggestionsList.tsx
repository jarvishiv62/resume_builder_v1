'use client';

import { useState } from 'react';
import { Suggestion } from '@/types';

interface SuggestionsListProps {
  suggestions: Suggestion[];
}

// ── Helpers ──────────────────────────────────────────────────────────────────

const TYPE_STYLES: Record<string, string> = {
  Rewrite:   'bg-purple-500/15 text-purple-400 border-purple-500/30',
  Keyword:   'bg-blue-500/15 text-blue-400 border-blue-500/30',
  Structure: 'bg-orange-500/15 text-orange-400 border-orange-500/30',
};

const COLOR_DOT: Record<string, string> = {
  purple: 'bg-purple-500',
  green:  'bg-green-500',
  blue:   'bg-blue-500',
};

const ISSUE_LABELS: Record<string, string> = {
  weak_verb:       '⚡ Weak Verb',
  no_metric:       '📏 No Metric',
  passive_voice:   '🔄 Passive',
  too_short:       '📏 Too Short',
  too_long:        '📏 Too Long',
  missing_keyword: '🔑 Missing KW',
};

function getImpactLabel(impact: number): { label: string; color: string } {
  if (impact >= 70) return { label: 'High',   color: 'text-red-400 bg-red-500/10 border-red-500/20' };
  if (impact >= 40) return { label: 'Medium', color: 'text-orange-400 bg-orange-500/10 border-orange-500/20' };
  return               { label: 'Low',    color: 'text-[var(--text-muted)] bg-[var(--bg-secondary)] border-[var(--border)]' };
}

// ─────────────────────────────────────────────────────────────────────────────

export default function SuggestionsList({ suggestions }: SuggestionsListProps) {
  const [expanded, setExpanded] = useState<number | null>(0);
  const [filter,   setFilter]   = useState<'all' | 'Rewrite' | 'Keyword' | 'Structure'>('all');

  if (!suggestions.length) {
    return (
      <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-5 text-center">
        <p className="text-sm text-[var(--text-muted)] py-4">No suggestions generated.</p>
      </div>
    );
  }

  // Sort by impact descending (already done backend-side, but enforce here too)
  const sorted = [...suggestions].sort((a, b) => (b.impact ?? 0) - (a.impact ?? 0));
  const filtered = filter === 'all' ? sorted : sorted.filter((s) => s.type === filter);

  const counts = {
    Rewrite:   sorted.filter((s) => s.type === 'Rewrite').length,
    Keyword:   sorted.filter((s) => s.type === 'Keyword').length,
    Structure: sorted.filter((s) => s.type === 'Structure').length,
  };

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 border-b border-[var(--border)] bg-[var(--bg-secondary)] flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h3 className="text-sm font-semibold text-[var(--text-primary)]">Suggestions</h3>
          <span className="text-xs text-[var(--text-muted)]">sorted by impact</span>
        </div>
        <span className="text-xs text-[var(--text-muted)]">{filtered.length} of {suggestions.length}</span>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-1 px-3 py-2 border-b border-[var(--border)] bg-[var(--bg-secondary)]/60">
        {(['all', 'Rewrite', 'Keyword', 'Structure'] as const).map((f) => (
          <button
            key={f}
            onClick={() => { setFilter(f); setExpanded(null); }}
            className={`text-[11px] px-2.5 py-1 rounded-md transition-colors font-medium
              ${filter === f
                ? 'bg-[var(--accent-blue)] text-white'
                : 'text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-secondary)]'
              }`}
          >
            {f === 'all'
              ? `All (${suggestions.length})`
              : `${f === 'Rewrite' ? '✏' : f === 'Keyword' ? '🔑' : '🏗'} ${f} (${counts[f]})`
            }
          </button>
        ))}
      </div>

      {/* List */}
      <div className="divide-y divide-[var(--border)] max-h-[520px] overflow-y-auto">
        {filtered.map((s, idx) => {
          const impact     = getImpactLabel(s.impact ?? 0);
          const typeStyle  = TYPE_STYLES[s.type] ?? TYPE_STYLES['Keyword'];
          const dotColor   = COLOR_DOT[s.change_color ?? 'blue'] ?? 'bg-[var(--accent-blue)]';
          const isOpen     = expanded === idx;

          return (
            <div key={idx}>
              {/* Row header */}
              <button
                className="w-full flex items-start gap-3 px-4 py-3 text-left hover:bg-[var(--bg-secondary)]/50 transition-colors"
                onClick={() => setExpanded(isOpen ? null : idx)}
              >
                {/* Color dot */}
                <span className={`mt-1.5 flex-shrink-0 w-2 h-2 rounded-full ${dotColor}`} />

                <div className="flex-1 min-w-0">
                  {/* Meta row */}
                  <div className="flex flex-wrap items-center gap-1.5 mb-1">
                    {/* Type badge */}
                    <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded border ${typeStyle}`}>
                      {s.type === 'Rewrite' ? '✏ Rewrite' : s.type === 'Keyword' ? '🔑 Keyword' : '🏗 Structure'}
                    </span>

                    {/* Section */}
                    <span className="text-[10px] text-[var(--text-muted)] bg-[var(--bg-secondary)] px-1.5 py-0.5 rounded border border-[var(--border)]">
                      {s.section}
                    </span>

                    {/* Issue badges */}
                    {(s.issues ?? []).map((issue) => (
                      <span key={issue} className="text-[10px] text-[var(--text-muted)]">
                        {ISSUE_LABELS[issue] ?? issue}
                      </span>
                    ))}

                    {/* Junior priority */}
                    {(s as any).junior_priority && (
                      <span className="text-[10px] text-yellow-400 bg-yellow-500/10 border border-yellow-500/20 px-1.5 py-0.5 rounded">
                        ⭐ Junior Priority
                      </span>
                    )}
                  </div>

                  {/* Preview of suggestion */}
                  <p className="text-xs text-[var(--text-muted)] truncate">
                    {s.suggested}
                  </p>
                </div>

                {/* Impact + chevron */}
                <div className="flex items-center gap-2 flex-shrink-0">
                  <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded border ${impact.color}`}>
                    {impact.label} +{s.impact ?? 0}
                  </span>
                  <span className="text-[var(--text-muted)] text-xs">{isOpen ? '▲' : '▼'}</span>
                </div>
              </button>

              {/* Expanded detail */}
              {isOpen && (
                <div className="px-10 pb-4 space-y-2 bg-[var(--bg-secondary)]/40">
                  {s.original && (
                    <div className="rounded-lg bg-red-500/8 border border-red-500/20 p-3">
                      <p className="text-[10px] font-semibold text-red-400 mb-1 uppercase tracking-wide">Original</p>
                      <p className="text-xs font-mono text-[var(--text-primary)] leading-relaxed">{s.original}</p>
                    </div>
                  )}
                  <div className={`rounded-lg p-3 border
                    ${s.change_color === 'purple'
                      ? 'bg-purple-500/8 border-purple-500/20'
                      : s.change_color === 'green'
                      ? 'bg-green-500/8 border-green-500/20'
                      : 'bg-blue-500/8 border-blue-500/20'
                    }`}>
                    <p className={`text-[10px] font-semibold mb-1 uppercase tracking-wide
                      ${s.change_color === 'purple' ? 'text-purple-400'
                        : s.change_color === 'green' ? 'text-green-400'
                        : 'text-blue-400'}`}>
                      {s.type === 'Rewrite' ? 'Applied in Output LaTeX' : 'Suggestion'}
                    </p>
                    <p className="text-xs font-mono text-[var(--text-primary)] leading-relaxed">{s.suggested}</p>
                  </div>
                </div>
              )}
            </div>
          );
        })}

        {filtered.length === 0 && (
          <div className="px-4 py-8 text-center text-sm text-[var(--text-muted)]">
            No {filter} suggestions found.
          </div>
        )}
      </div>
    </div>
  );
}

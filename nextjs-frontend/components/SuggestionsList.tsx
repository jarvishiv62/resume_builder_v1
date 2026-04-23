'use client';

import { useState } from 'react';
import { Suggestion } from '@/types';

interface SuggestionsListProps {
  suggestions: Suggestion[];
}

export default function SuggestionsList({ suggestions }: SuggestionsListProps) {
  const [expanded, setExpanded] = useState<number | null>(0);

  if (!suggestions.length) {
    return (
      <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-5">
        <p className="text-sm text-[var(--text-muted)] text-center py-4">
          No suggestions generated.
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
      <div className="px-4 py-3 border-b border-[var(--border)] bg-[var(--bg-secondary)] flex items-center justify-between">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">
          Suggestions
        </h3>
        <span className="text-xs text-[var(--text-muted)]">
          {suggestions.length} item{suggestions.length !== 1 ? 's' : ''}
        </span>
      </div>

      <div className="divide-y divide-[var(--border)]">
        {suggestions.map((s, idx) => (
          <div key={idx} className="p-4">
            {/* Header row */}
            <button
              className="w-full flex items-center justify-between text-left"
              onClick={() => setExpanded(expanded === idx ? null : idx)}
            >
              <div className="flex items-center gap-2">
                <span className={`
                  text-[11px] font-semibold px-2 py-0.5 rounded-full
                  ${s.type === 'Rewrite'
                    ? 'bg-purple-500/15 text-purple-400 border border-purple-500/30'
                    : 'bg-blue-500/15 text-blue-400 border border-blue-500/30'
                  }
                `}>
                  {s.type === 'Rewrite' ? '✏ Rewrite' : '🏷 Keyword'}
                </span>
                <span className="text-xs text-[var(--text-muted)]">
                  {s.section}
                </span>
              </div>
              <span className="text-[var(--text-muted)] text-xs">
                {expanded === idx ? '▲' : '▼'}
              </span>
            </button>

            {/* Expanded content */}
            {expanded === idx && (
              <div className="mt-3 space-y-2">
                {s.original && (
                  <div className="rounded-lg bg-red-500/8 border border-red-500/20 p-3">
                    <p className="text-[10px] font-semibold text-red-400 mb-1 uppercase tracking-wide">
                      Original
                    </p>
                    <p className="text-xs text-[var(--text-primary)] font-mono leading-relaxed">
                      {s.original}
                    </p>
                  </div>
                )}
                <div className="rounded-lg bg-green-500/8 border border-green-500/20 p-3">
                  <p className="text-[10px] font-semibold text-green-400 mb-1 uppercase tracking-wide">
                    Suggested
                  </p>
                  <p className="text-xs text-[var(--text-primary)] font-mono leading-relaxed">
                    {s.suggested}
                  </p>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

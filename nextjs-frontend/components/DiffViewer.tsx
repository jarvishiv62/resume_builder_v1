'use client';

import { useMemo } from 'react';
import { DiffLine } from '@/types';

interface DiffViewerProps {
  original:  string;
  optimized: string;
}

/**
 * Line-by-line inline diff viewer.
 * Green highlight  = added/changed line in optimized.
 * Red highlight    = removed/changed line from original.
 * No highlight     = unchanged line.
 */
export default function DiffViewer({ original, optimized }: DiffViewerProps) {
  const diffLines = useMemo(() => computeDiff(original, optimized), [original, optimized]);

  const addedCount   = diffLines.filter((l) => l.type === 'added').length;
  const removedCount = diffLines.filter((l) => l.type === 'removed').length;

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--border)] bg-[var(--bg-secondary)]">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">
          Inline Diff
        </h3>
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1 text-green-400">
            <span className="inline-block w-3 h-3 rounded-sm bg-green-500/30 border border-green-500/50" />
            +{addedCount} changed
          </span>
          <span className="flex items-center gap-1 text-red-400">
            <span className="inline-block w-3 h-3 rounded-sm bg-red-500/20 border border-red-500/40" />
            −{removedCount} removed
          </span>
        </div>
      </div>

      {/* Diff content */}
      <div className="overflow-auto max-h-[500px] font-mono text-xs">
        {diffLines.map((line, idx) => (
          <div
            key={idx}
            className={`flex items-start px-0 py-0 leading-5 ${
              line.type === 'added'
                ? 'diff-added'
                : line.type === 'removed'
                ? 'diff-removed'
                : ''
            }`}
          >
            {/* Line number */}
            <span className="flex-shrink-0 w-10 text-right pr-3 pt-0.5 text-[var(--text-muted)] select-none border-r border-[var(--border)]">
              {line.type !== 'removed' ? line.lineNum : ''}
            </span>
            {/* Diff marker */}
            <span className={`flex-shrink-0 w-5 text-center pt-0.5 select-none font-bold ${
              line.type === 'added'   ? 'text-green-400' :
              line.type === 'removed' ? 'text-red-400'   :
              'text-transparent'
            }`}>
              {line.type === 'added' ? '+' : line.type === 'removed' ? '−' : ' '}
            </span>
            {/* Content */}
            <span className="flex-1 pl-2 pt-0.5 pb-0.5 pr-4 whitespace-pre-wrap break-all text-[var(--text-primary)]">
              {line.content || ' '}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

// ─── Myers-inspired line diff ─────────────────────────────────────────────────
function computeDiff(original: string, optimized: string): DiffLine[] {
  const origLines = original.split('\n');
  const optLines  = optimized.split('\n');

  const result: DiffLine[] = [];
  const maxLen = Math.max(origLines.length, optLines.length);
  let optLineNum = 1;

  // Simple LCS-based approach: compare line-by-line with context window
  const origSet = new Set(origLines);
  const optSet  = new Set(optLines);

  // Build LCS table
  const lcs = longestCommonSubsequence(origLines, optLines);

  let i = 0, j = 0, lcsIdx = 0;

  while (i < origLines.length || j < optLines.length) {
    if (
      lcsIdx < lcs.length &&
      i < origLines.length &&
      j < optLines.length &&
      origLines[i] === lcs[lcsIdx] &&
      optLines[j] === lcs[lcsIdx]
    ) {
      // Unchanged line
      result.push({ type: 'unchanged', content: origLines[i], lineNum: optLineNum++ });
      i++; j++; lcsIdx++;
    } else if (j < optLines.length && (lcsIdx >= lcs.length || optLines[j] !== lcs[lcsIdx])) {
      // Added line
      result.push({ type: 'added', content: optLines[j], lineNum: optLineNum++ });
      j++;
    } else if (i < origLines.length) {
      // Removed line
      result.push({ type: 'removed', content: origLines[i], lineNum: 0 });
      i++;
    }
  }

  return result;
}

function longestCommonSubsequence(a: string[], b: string[]): string[] {
  const m = a.length, n = b.length;
  // Cap at 300 lines to avoid O(n²) performance issue for large LaTeX
  if (m > 300 || n > 300) return [];

  const dp: number[][] = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      dp[i][j] = a[i - 1] === b[j - 1] ? dp[i - 1][j - 1] + 1 : Math.max(dp[i - 1][j], dp[i][j - 1]);
    }
  }

  // Backtrack
  const result: string[] = [];
  let i = m, j = n;
  while (i > 0 && j > 0) {
    if (a[i - 1] === b[j - 1]) {
      result.unshift(a[i - 1]);
      i--; j--;
    } else if (dp[i - 1][j] > dp[i][j - 1]) {
      i--;
    } else {
      j--;
    }
  }
  return result;
}

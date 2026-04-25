'use client';

import { useMemo } from 'react';

interface DiffViewerProps {
  original:  string;
  optimized: string;
}

interface DiffLine {
  type:        'unchanged' | 'added' | 'removed';
  changeColor: 'green' | 'purple' | null;  // green=keyword injection, purple=bullet rewrite
  content:     string;
  lineNum:     number;
}

/**
 * Inline diff viewer with three highlight colours:
 *   Purple  = bullet rewrite (weak verb / passive voice fixed)
 *   Green   = keyword injection (missing JD keyword added)
 *   No color = unchanged line
 *
 * Detection heuristic:
 *   - Added line starts with \item → purple (bullet rewrite)
 *   - Added line contains \textbf{Additional Skills} or is a skills injection → green
 *   - Other added lines → green by default (keyword context)
 */
export default function DiffViewer({ original, optimized }: DiffViewerProps) {
  const diffLines = useMemo(() => computeDiff(original, optimized), [original, optimized]);

  const purpleCount = diffLines.filter((l) => l.type === 'added' && l.changeColor === 'purple').length;
  const greenCount  = diffLines.filter((l) => l.type === 'added' && l.changeColor === 'green').length;
  const removedCount = diffLines.filter((l) => l.type === 'removed').length;

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--border)] bg-[var(--bg-secondary)]">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">Inline Diff</h3>
        <div className="flex items-center gap-4 text-xs">
          <span className="flex items-center gap-1.5 text-purple-400">
            <span className="inline-block w-2.5 h-2.5 rounded-sm bg-purple-500/30 border border-purple-500/50" />
            {purpleCount} bullet rewrite{purpleCount !== 1 ? 's' : ''}
          </span>
          <span className="flex items-center gap-1.5 text-green-400">
            <span className="inline-block w-2.5 h-2.5 rounded-sm bg-green-500/20 border border-green-500/40" />
            {greenCount} keyword injection{greenCount !== 1 ? 's' : ''}
          </span>
          <span className="flex items-center gap-1.5 text-red-400">
            <span className="inline-block w-2.5 h-2.5 rounded-sm bg-red-500/15 border border-red-500/30" />
            {removedCount} removed
          </span>
        </div>
      </div>

      {/* Legend */}
      <div className="flex gap-4 px-4 py-2 border-b border-[var(--border)] bg-[var(--bg-secondary)]/50 text-[10px] text-[var(--text-muted)]">
        <span>
          <span className="inline-block w-2 h-2 rounded-sm bg-purple-500/30 border border-purple-500/40 mr-1" />
          Purple = verb rewrite / passive fix
        </span>
        <span>
          <span className="inline-block w-2 h-2 rounded-sm bg-green-500/20 border border-green-500/30 mr-1" />
          Green = keyword injected from JD
        </span>
      </div>

      {/* Diff content */}
      <div className="overflow-auto max-h-[520px] font-mono text-xs">
        {diffLines.map((line, idx) => {
          const bgClass =
            line.type === 'removed'
              ? 'bg-red-500/8 border-l-2 border-red-500'
              : line.type === 'added' && line.changeColor === 'purple'
              ? 'bg-purple-500/10 border-l-2 border-purple-500'
              : line.type === 'added' && line.changeColor === 'green'
              ? 'bg-green-500/8 border-l-2 border-green-500'
              : '';

          const markerColor =
            line.type === 'removed'
              ? 'text-red-400'
              : line.type === 'added' && line.changeColor === 'purple'
              ? 'text-purple-400'
              : line.type === 'added' && line.changeColor === 'green'
              ? 'text-green-400'
              : 'text-transparent';

          const marker =
            line.type === 'added'   ? '+' :
            line.type === 'removed' ? '−' : ' ';

          return (
            <div key={idx} className={`flex items-start ${bgClass}`}>
              {/* Line number */}
              <span className="flex-shrink-0 w-10 text-right pr-3 pt-0.5 pb-0.5 text-[var(--text-muted)] select-none border-r border-[var(--border)]">
                {line.type !== 'removed' ? line.lineNum : ''}
              </span>
              {/* Marker */}
              <span className={`flex-shrink-0 w-5 text-center pt-0.5 select-none font-bold ${markerColor}`}>
                {marker}
              </span>
              {/* Content */}
              <span className="flex-1 pl-2 pt-0.5 pb-0.5 pr-4 whitespace-pre-wrap break-all text-[var(--text-primary)] leading-5">
                {line.content || ' '}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ─── Diff computation ─────────────────────────────────────────────────────────

function classifyAddedLine(content: string): 'green' | 'purple' {
  const trimmed = content.trim();
  // Bullet rewrites: \item lines that changed
  if (trimmed.startsWith('\\item')) return 'purple';
  // Skills injection lines
  if (
    trimmed.includes('Additional Skills') ||
    trimmed.includes('\\textbf{') && trimmed.includes(':')
  ) return 'green';
  // Optimizer comment block
  if (trimmed.startsWith('%')) return 'green';
  // Summary injections (natural language appended)
  if (trimmed.length > 0 && !trimmed.startsWith('\\')) return 'green';
  return 'green';
}

function computeDiff(original: string, optimized: string): DiffLine[] {
  const origLines = original.split('\n');
  const optLines  = optimized.split('\n');
  const result: DiffLine[] = [];

  // Cap LCS at 400 lines to stay performant
  const lcs = (origLines.length <= 400 && optLines.length <= 400)
    ? longestCommonSubsequence(origLines, optLines)
    : [];

  let i = 0, j = 0, lcsIdx = 0;
  let optLineNum = 1;

  while (i < origLines.length || j < optLines.length) {
    if (
      lcsIdx < lcs.length &&
      i < origLines.length &&
      j < optLines.length &&
      origLines[i] === lcs[lcsIdx] &&
      optLines[j] === lcs[lcsIdx]
    ) {
      result.push({ type: 'unchanged', changeColor: null, content: origLines[i], lineNum: optLineNum++ });
      i++; j++; lcsIdx++;
    } else if (j < optLines.length && (lcsIdx >= lcs.length || optLines[j] !== lcs[lcsIdx])) {
      const color = classifyAddedLine(optLines[j]);
      result.push({ type: 'added', changeColor: color, content: optLines[j], lineNum: optLineNum++ });
      j++;
    } else if (i < origLines.length) {
      result.push({ type: 'removed', changeColor: null, content: origLines[i], lineNum: 0 });
      i++;
    }
  }

  return result;
}

function longestCommonSubsequence(a: string[], b: string[]): string[] {
  const m = a.length, n = b.length;
  const dp: number[][] = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));

  for (let i = 1; i <= m; i++)
    for (let j = 1; j <= n; j++)
      dp[i][j] = a[i-1] === b[j-1] ? dp[i-1][j-1] + 1 : Math.max(dp[i-1][j], dp[i][j-1]);

  const result: string[] = [];
  let i = m, j = n;
  while (i > 0 && j > 0) {
    if (a[i-1] === b[j-1]) { result.unshift(a[i-1]); i--; j--; }
    else if (dp[i-1][j] > dp[i][j-1]) i--;
    else j--;
  }
  return result;
}

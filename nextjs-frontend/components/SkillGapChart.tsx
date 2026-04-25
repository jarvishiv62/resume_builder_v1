'use client';

import { SkillCoverage } from '@/types';

interface SkillGapChartProps {
  coverageByCategory: Record<string, SkillCoverage>;
  missingCategories:  string[];
}

export default function SkillGapChart({ coverageByCategory, missingCategories }: SkillGapChartProps) {
  const entries = Object.entries(coverageByCategory)
    .filter(([, v]) => v.total_jd_req > 0)
    .sort(([, a], [, b]) => a.score - b.score); // lowest first

  if (!entries.length) return null;

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">Skill Gap Analysis</h3>
        {missingCategories.length > 0 && (
          <span className="text-xs text-red-400 bg-red-500/10 border border-red-500/20 px-2 py-0.5 rounded-full">
            {missingCategories.length} weak categor{missingCategories.length !== 1 ? 'ies' : 'y'}
          </span>
        )}
      </div>

      <div className="space-y-4">
        {entries.map(([key, data]) => {
          const color = data.score >= 70 ? '#3ecf8e' : data.score >= 40 ? '#f97316' : '#ef4444';
          return (
            <div key={key}>
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-medium text-[var(--text-primary)]">
                  {data.display_name}
                </span>
                <span className="text-xs font-semibold" style={{ color }}>
                  {data.resume_has.length}/{data.total_jd_req} skills
                </span>
              </div>

              {/* Bar */}
              <div className="h-2.5 bg-[var(--bg-secondary)] rounded-full overflow-hidden mb-1">
                <div
                  className="h-full rounded-full transition-all duration-700"
                  style={{ width: `${data.score}%`, background: color }}
                />
              </div>

              {/* Missing pills */}
              {data.missing.length > 0 && (
                <div className="flex flex-wrap gap-1 mt-1">
                  {data.missing.slice(0, 5).map((skill) => (
                    <span
                      key={skill}
                      className="text-[10px] px-1.5 py-0.5 rounded bg-red-500/10 text-red-400 border border-red-500/20"
                    >
                      + {skill}
                    </span>
                  ))}
                  {data.missing.length > 5 && (
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-[var(--bg-secondary)] text-[var(--text-muted)]">
                      +{data.missing.length - 5} more
                    </span>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

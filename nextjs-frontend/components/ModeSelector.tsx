'use client';

import { OptimizationMode } from '@/types';

interface ModeSelectorProps {
  value:    OptimizationMode;
  onChange: (mode: OptimizationMode) => void;
  disabled?: boolean;
}

const MODES: { id: OptimizationMode; label: string; icon: string; description: string; color: string }[] = [
  {
    id:          'non-ai',
    label:       'Fast Mode',
    icon:        '⚡',
    description: 'Rule-based · Free · Instant',
    color:       'border-yellow-500 bg-yellow-500/10 text-yellow-400',
  },
  {
    id:          'grok',
    label:       'Grok AI',
    icon:        '🧠',
    description: 'xAI · Context-aware · Smart',
    color:       'border-purple-500 bg-purple-500/10 text-purple-400',
  },
  {
    id:          'gemini',
    label:       'Gemini AI',
    icon:        '🌐',
    description: 'Google · Natural · ATS-tuned',
    color:       'border-blue-500 bg-blue-500/10 text-blue-400',
  },
];

export default function ModeSelector({ value, onChange, disabled = false }: ModeSelectorProps) {
  return (
    <div className="flex flex-col gap-2">
      <label className="text-xs font-semibold uppercase tracking-widest text-[var(--text-muted)]">
        Optimization Mode
      </label>
      <div className="grid grid-cols-3 gap-2">
        {MODES.map((mode) => {
          const isActive = value === mode.id;
          return (
            <button
              key={mode.id}
              type="button"
              disabled={disabled}
              onClick={() => onChange(mode.id)}
              className={`
                relative flex flex-col items-center justify-center gap-1
                rounded-lg border-2 p-3 text-center
                transition-all duration-200 cursor-pointer
                disabled:opacity-50 disabled:cursor-not-allowed
                ${isActive
                  ? mode.color
                  : 'border-[var(--border)] bg-[var(--bg-secondary)] text-[var(--text-muted)] hover:border-[var(--text-muted)]'
                }
              `}
            >
              {isActive && (
                <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-current animate-pulse" />
              )}
              <span className="text-xl leading-none">{mode.icon}</span>
              <span className="text-xs font-semibold">{mode.label}</span>
              <span className="text-[10px] opacity-70 leading-tight">{mode.description}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

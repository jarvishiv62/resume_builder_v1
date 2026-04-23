'use client';

import dynamic from 'next/dynamic';
import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { resumeApi, isAuthenticated, getStoredUser, authApi } from '@/lib/api';
import { OptimizationMode, OptimizationResult } from '@/types';
import ModeSelector   from '@/components/ModeSelector';
import ATSScoreCard   from '@/components/ATSScoreCard';
import DiffViewer     from '@/components/DiffViewer';
import SuggestionsList from '@/components/SuggestionsList';

// Lazy-load Monaco to avoid SSR issues
const MonacoEditor = dynamic(() => import('@monaco-editor/react'), { ssr: false });

const SAMPLE_LATEX = `\\documentclass[11pt,a4paper]{article}
\\usepackage{geometry}
\\geometry{margin=1in}
\\usepackage{hyperref}
\\begin{document}

\\begin{center}
  {\\LARGE \\textbf{John Doe}} \\\\[4pt]
  \\href{mailto:john@example.com}{john@example.com} $\\cdot$
  \\href{https://linkedin.com/in/johndoe}{LinkedIn} $\\cdot$
  San Francisco, CA
\\end{center}

\\section{Summary}
Experienced software developer with 5 years building web applications.
Good at working in teams. Familiar with various technologies.

\\section{Experience}
\\textbf{Software Developer} \\hfill 2020 -- Present \\\\
\\textit{TechCorp, San Francisco}
\\begin{itemize}
  \\item Worked on backend features
  \\item Fixed bugs in the codebase
  \\item Helped with deployments
\\end{itemize}

\\section{Skills}
Python, JavaScript, SQL, Git

\\section{Education}
\\textbf{B.S. Computer Science} \\hfill 2019 \\\\
\\textit{State University}

\\end{document}`;

const SAMPLE_JD = `We are looking for a Senior Software Engineer with strong experience in:
- Python (Django/FastAPI) and TypeScript/React
- RESTful API design and GraphQL
- Docker, Kubernetes, and CI/CD pipelines (GitHub Actions)
- AWS or GCP cloud services
- PostgreSQL and Redis
- Agile/Scrum methodologies
- Experience leading engineering teams
- Strong communication and collaboration skills
Candidates should have 5+ years of experience building scalable distributed systems.`;

type Tab = 'diff' | 'suggestions' | 'output';

export default function HomePage() {
  const router = useRouter();

  const [latexContent,   setLatexContent]   = useState(SAMPLE_LATEX);
  const [jobDescription, setJobDescription] = useState(SAMPLE_JD);
  const [mode,           setMode]           = useState<OptimizationMode>('non-ai');
  const [loading,        setLoading]        = useState(false);
  const [result,         setResult]         = useState<OptimizationResult | null>(null);
  const [error,          setError]          = useState<string | null>(null);
  const [activeTab,      setActiveTab]      = useState<Tab>('diff');
  const [user,           setUser]           = useState<any>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.replace('/login');
      return;
    }
    setUser(getStoredUser());
  }, [router]);

  const handleOptimize = async () => {
    if (!latexContent.trim() || !jobDescription.trim()) {
      setError('Please provide both LaTeX resume content and a job description.');
      return;
    }
    setError(null);
    setLoading(true);
    setResult(null);

    try {
      const data = await resumeApi.optimize({
        latex_content:   latexContent,
        job_description: jobDescription,
        mode,
      });
      setResult(data);
      setActiveTab('diff');
    } catch (err: any) {
      const msg = err?.response?.data?.message ?? err?.message ?? 'Optimization failed.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    await authApi.logout();
    router.replace('/login');
  };

  const copyOptimized = () => {
    if (result?.optimized_latex) {
      navigator.clipboard.writeText(result.optimized_latex);
    }
  };

  const TABS: { id: Tab; label: string }[] = [
    { id: 'diff',        label: '📝 Inline Diff' },
    { id: 'suggestions', label: '💡 Suggestions' },
    { id: 'output',      label: '📄 Output LaTeX' },
  ];

  return (
    <div className="min-h-screen flex flex-col" style={{ background: 'var(--bg-primary)' }}>

      {/* ─── Navbar ─────────────────────────────────────────────────────── */}
      <header className="border-b border-[var(--border)] bg-[var(--bg-secondary)] px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-xl">📄</span>
          <span className="font-bold text-[var(--text-primary)]">LaTeX Resume Optimizer</span>
        </div>
        {user && (
          <div className="flex items-center gap-4">
            <span className="text-sm text-[var(--text-muted)]">
              {user.name}
            </span>
            <button
              onClick={handleLogout}
              className="text-xs text-[var(--text-muted)] hover:text-[var(--accent-red)] transition-colors"
            >
              Logout
            </button>
          </div>
        )}
      </header>

      {/* ─── Main layout ────────────────────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden">

        {/* ── Left Panel: Inputs ───────────────────────────────────────── */}
        <div className="w-[55%] flex flex-col border-r border-[var(--border)] min-h-0">

          {/* LaTeX Editor */}
          <div className="flex flex-col flex-1 p-4 gap-3 min-h-0">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold uppercase tracking-widest text-[var(--text-muted)]">
                LaTeX Resume
              </label>
              <span className="text-[10px] text-[var(--text-muted)] bg-[var(--bg-secondary)] px-2 py-0.5 rounded">
                Monaco Editor
              </span>
            </div>
            <div className="flex-1 monaco-wrapper min-h-0" style={{ minHeight: 320 }}>
              <MonacoEditor
                height="100%"
                defaultLanguage="latex"
                value={latexContent}
                onChange={(v) => setLatexContent(v ?? '')}
                theme="vs-dark"
                options={{
                  fontSize:          13,
                  minimap:           { enabled: false },
                  wordWrap:          'on',
                  scrollBeyondLastLine: false,
                  lineNumbers:       'on',
                  renderWhitespace:  'none',
                  padding:           { top: 12 },
                }}
              />
            </div>
          </div>

          {/* JD Input */}
          <div className="px-4 pb-4 flex flex-col gap-2">
            <label className="text-xs font-semibold uppercase tracking-widest text-[var(--text-muted)]">
              Job Description
            </label>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              rows={6}
              placeholder="Paste the job description here..."
              className="w-full rounded-lg border border-[var(--border)] bg-[var(--bg-secondary)]
                         text-sm text-[var(--text-primary)] placeholder-[var(--text-muted)]
                         px-3 py-2 resize-none focus:outline-none focus:border-[var(--accent-blue)]
                         transition-colors font-mono"
            />
          </div>

          {/* Controls */}
          <div className="px-4 pb-5 flex flex-col gap-4">
            <ModeSelector value={mode} onChange={setMode} disabled={loading} />

            {error && (
              <div className="rounded-lg bg-red-500/10 border border-red-500/30 px-4 py-3 text-sm text-red-400">
                ⚠ {error}
              </div>
            )}

            <button
              onClick={handleOptimize}
              disabled={loading}
              className="w-full py-3 rounded-lg font-semibold text-sm
                         bg-[var(--accent-blue)] text-white
                         hover:brightness-110 active:scale-[0.99]
                         disabled:opacity-50 disabled:cursor-not-allowed
                         transition-all duration-150"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Optimizing...
                </span>
              ) : (
                '🚀 Optimize Resume'
              )}
            </button>
          </div>
        </div>

        {/* ── Right Panel: Results ─────────────────────────────────────── */}
        <div className="flex-1 flex flex-col overflow-y-auto p-4 gap-4">

          {!result && !loading && (
            <div className="flex-1 flex flex-col items-center justify-center text-center gap-3 opacity-50">
              <span className="text-5xl">🎯</span>
              <p className="text-[var(--text-muted)] text-sm">
                Paste your LaTeX resume and job description,<br />
                select a mode, and hit Optimize.
              </p>
            </div>
          )}

          {loading && (
            <div className="flex-1 flex flex-col items-center justify-center gap-4">
              <div className="w-10 h-10 border-4 border-[var(--border)] border-t-[var(--accent-blue)] rounded-full animate-spin" />
              <p className="text-sm text-[var(--text-muted)]">
                {mode === 'non-ai' ? 'Running keyword analysis...' : `Calling ${mode === 'grok' ? 'Grok' : 'Gemini'} AI...`}
              </p>
            </div>
          )}

          {result && (
            <>
              {/* ATS Score */}
              <ATSScoreCard
                score={result.ats_score}
                matchedKeywords={result.keywords.matched}
                missingKeywords={result.keywords.missing}
                modeUsed={result.mode_used}
                fallbackUsed={result.fallback_used}
              />

              {/* Tabs */}
              <div className="flex gap-1 border-b border-[var(--border)]">
                {TABS.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`px-4 py-2 text-xs font-medium transition-colors
                      ${activeTab === tab.id
                        ? 'border-b-2 border-[var(--accent-blue)] text-[var(--accent-blue)]'
                        : 'text-[var(--text-muted)] hover:text-[var(--text-primary)]'
                      }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              {/* Tab content */}
              {activeTab === 'diff' && (
                <DiffViewer
                  original={latexContent}
                  optimized={result.optimized_latex}
                />
              )}
              {activeTab === 'suggestions' && (
                <SuggestionsList suggestions={result.suggestions} />
              )}
              {activeTab === 'output' && (
                <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
                  <div className="flex items-center justify-between px-4 py-3 bg-[var(--bg-secondary)] border-b border-[var(--border)]">
                    <span className="text-sm font-semibold">Optimized LaTeX</span>
                    <button
                      onClick={copyOptimized}
                      className="text-xs text-[var(--accent-blue)] hover:underline"
                    >
                      Copy
                    </button>
                  </div>
                  <pre className="p-4 text-xs font-mono text-[var(--text-primary)] overflow-auto max-h-[500px] whitespace-pre-wrap leading-relaxed">
                    {result.optimized_latex}
                  </pre>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

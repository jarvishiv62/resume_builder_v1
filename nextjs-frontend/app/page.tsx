"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { resumeApi, isAuthenticated, getStoredUser, authApi } from "@/lib/api";
import { OptimizationMode, OptimizationResult } from "@/types";
import ModeSelector from "@/components/ModeSelector";
import ATSScoreCard from "@/components/ATSScoreCard";
import ATSBreakdownPanel from "@/components/ATSBreakdown";
import SectionScoreCards from "@/components/SectionScoreCards";
import SkillGapChart from "@/components/SkillGapChart";
import BulletAnalysis from "@/components/BulletAnalysis";
import DiffViewer from "@/components/DiffViewer";
import SuggestionsList from "@/components/SuggestionsList";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
});

const SAMPLE_LATEX = `\\documentclass[11pt,a4paper]{article}
\\usepackage{geometry}
\\geometry{margin=1in}
\\usepackage{hyperref}
\\begin{document}

\\begin{center}
  {\\LARGE \\textbf{John Doe}} \\\\[4pt]
  \\href{mailto:john@example.com}{john@example.com} $\\cdot$ San Francisco, CA
\\end{center}

\\section{Summary}
Experienced software developer with 5 years building web applications. Good at working in teams. Familiar with various technologies.

\\section{Experience}
\\textbf{Software Developer} \\hfill 2021 -- Present \\\\
\\textit{TechCorp, San Francisco}
\\begin{itemize}
  \\item Helped with backend features using Python
  \\item Fixed bugs in the codebase
  \\item Was responsible for deploying applications
  \\item Worked on REST APIs
\\end{itemize}

\\section{Skills}
Python, JavaScript, SQL, Git, React

\\section{Projects}
\\textbf{Personal Blog} \\\\
\\begin{itemize}
  \\item Made a blog using React and Node.js
  \\item Used PostgreSQL for storage
\\end{itemize}

\\section{Education}
\\textbf{B.S. Computer Science} \\hfill 2021 \\\\
\\textit{State University}

\\end{document}`;

const SAMPLE_JD = `Senior Software Engineer — Full Stack
We are looking for a Senior Software Engineer with:
- 3+ years Python (Django/FastAPI) and TypeScript/React
- RESTful API design and GraphQL experience
- Docker, Kubernetes, and CI/CD pipelines (GitHub Actions)
- AWS or GCP cloud services
- PostgreSQL and Redis
- Agile/Scrum methodologies
- Strong communication and collaboration skills
- System design and microservices experience`;

type Tab =
  | "diff"
  | "bullets"
  | "suggestions"
  | "breakdown"
  | "skills"
  | "sections"
  | "output";

const TABS: { id: Tab; label: string }[] = [
  { id: "diff", label: "📝 Diff" },
  { id: "bullets", label: "🎯 Bullets" },
  { id: "suggestions", label: "💡 Suggestions" },
  { id: "breakdown", label: "📊 Breakdown" },
  { id: "skills", label: "🧩 Skills Gap" },
  { id: "sections", label: "📋 Sections" },
  { id: "output", label: "📄 Output" },
];

export default function HomePage() {
  const router = useRouter();
  const [latexContent, setLatexContent] = useState(SAMPLE_LATEX);
  const [jobDescription, setJobDescription] = useState(SAMPLE_JD);
  const [mode, setMode] = useState<OptimizationMode>("non-ai");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<OptimizationResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>("diff");
  const [user, setUser] = useState<any>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.replace("/login");
      return;
    }
    setUser(getStoredUser());
  }, [router]);

  const handleOptimize = async () => {
    if (!latexContent.trim() || !jobDescription.trim()) {
      setError("Please provide both LaTeX content and a job description.");
      return;
    }
    setError(null);
    setLoading(true);
    setResult(null);
    try {
      const data = await resumeApi.optimize({
        latex_content: latexContent,
        job_description: jobDescription,
        mode,
      });
      setResult(data);
      setActiveTab("diff");
    } catch (err: any) {
      setError(
        err?.response?.data?.message ?? err?.message ?? "Optimization failed.",
      );
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    await authApi.logout();
    router.replace("/login");
  };

  const copyOptimized = () => {
    if (result?.optimized_latex) {
      navigator.clipboard.writeText(result.optimized_latex);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const downloadPDF = async () => {
    if (!result?.optimized_latex) return;

    try {
      // Create a blob with the LaTeX content
      const blob = new Blob([result.optimized_latex], { type: "text/plain" });
      const url = URL.createObjectURL(blob);

      // Create download link
      const a = document.createElement("a");
      a.href = url;
      a.download = "optimized_resume.tex";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error("Download failed:", error);
    }
  };

  const statusColor = (status: string) =>
    status === "good"
      ? "text-green-400"
      : status === "warning"
        ? "text-orange-400"
        : "text-red-400";

  return (
    <div
      className="min-h-screen flex flex-col"
      style={{ background: "var(--bg-primary)" }}
    >
      {/* Navbar */}
      <header className="border-b border-[var(--border)] bg-[var(--bg-secondary)] px-6 py-3 flex items-center justify-between flex-shrink-0">
        <div className="flex items-center gap-3">
          <span className="text-xl">📄</span>
          <span className="font-bold text-[var(--text-primary)]">
            LaTeX Resume Optimizer
          </span>
          <span className="text-[10px] px-2 py-0.5 rounded bg-green-500/15 text-green-400 border border-green-500/30">
            Deep Non-AI Engine
          </span>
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

      <div className="flex flex-1 overflow-hidden">
        {/* Left Panel */}
        <div className="w-[50%] flex flex-col border-r border-[var(--border)] overflow-hidden">
          <div className="flex flex-col flex-1 p-4 gap-3 min-h-0">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold uppercase tracking-widest text-[var(--text-muted)]">
                LaTeX Resume
              </label>
            </div>
            <div
              className="flex-1 monaco-wrapper min-h-0"
              style={{ minHeight: 300 }}
            >
              <MonacoEditor
                height="100%"
                defaultLanguage="latex"
                value={latexContent}
                onChange={(v) => setLatexContent(v ?? "")}
                theme="vs-dark"
                options={{
                  fontSize: 13,
                  minimap: { enabled: false },
                  wordWrap: "on",
                  scrollBeyondLastLine: false,
                  padding: { top: 12 },
                }}
              />
            </div>
          </div>

          <div className="px-4 pb-3 flex flex-col gap-2">
            <label className="text-xs font-semibold uppercase tracking-widest text-[var(--text-muted)]">
              Job Description
            </label>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              rows={5}
              className="w-full rounded-lg border border-[var(--border)] bg-[var(--bg-secondary)] text-sm text-[var(--text-primary)] placeholder-[var(--text-muted)] px-3 py-2 resize-none focus:outline-none focus:border-[var(--accent-blue)] transition-colors font-mono"
            />
          </div>

          <div className="px-4 pb-5 flex flex-col gap-3">
            <ModeSelector value={mode} onChange={setMode} disabled={loading} />
            {error && (
              <div className="rounded-lg bg-red-500/10 border border-red-500/30 px-4 py-3 text-sm text-red-400">
                ⚠ {error}
              </div>
            )}
            <button
              onClick={handleOptimize}
              disabled={loading}
              className="w-full py-3 rounded-lg font-semibold text-sm bg-[var(--accent-blue)] text-white hover:brightness-110 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Deep analyzing...
                </span>
              ) : (
                "🚀 Optimize Resume"
              )}
            </button>
          </div>
        </div>

        {/* Right Panel */}
        <div className="flex-1 flex flex-col overflow-y-auto p-4 gap-4">
          {!result && !loading && (
            <div className="flex-1 flex flex-col items-center justify-center text-center gap-3 opacity-40">
              <span className="text-5xl">🎯</span>
              <p className="text-[var(--text-muted)] text-sm">
                Paste your LaTeX resume + job description
                <br />
                and hit Optimize.
              </p>
            </div>
          )}

          {loading && (
            <div className="flex-1 flex flex-col items-center justify-center gap-3">
              <div className="w-10 h-10 border-4 border-[var(--border)] border-t-[var(--accent-blue)] rounded-full animate-spin" />
              <p className="text-sm text-[var(--text-muted)]">
                Running deep analysis...
              </p>
              <div className="text-xs text-[var(--text-muted)] text-center space-y-1">
                <p>⚡ Extracting keywords with spaCy NER</p>
                <p>🎯 Analyzing bullet points</p>
                <p>🧩 Mapping skill gaps</p>
                <p>✏️ Rewriting weak verbs in LaTeX</p>
              </div>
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

              {/* Metrics row: pass rate + job title confidence */}
              <div className="grid grid-cols-2 gap-3">
                {result.pass_rate?.pass_rate && (
                  <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-4">
                    <p className="text-[10px] uppercase tracking-wide text-[var(--text-muted)] mb-1">
                      ATS Pass Rate
                    </p>
                    <p
                      className={`text-sm font-semibold ${statusColor(result.pass_rate.status)}`}
                    >
                      {result.pass_rate.pass_rate}
                    </p>
                    <p className="text-[10px] text-[var(--text-muted)] mt-1">
                      {result.pass_rate.message}
                    </p>
                  </div>
                )}
                {result.job_title_confidence?.matched_role && (
                  <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-4">
                    <p className="text-[10px] uppercase tracking-wide text-[var(--text-muted)] mb-1">
                      Role Match
                    </p>
                    <p
                      className={`text-sm font-semibold ${statusColor(result.job_title_confidence.status)}`}
                    >
                      {result.job_title_confidence.matched_role} —{" "}
                      {result.job_title_confidence.confidence}%
                    </p>
                    <p className="text-[10px] text-[var(--text-muted)] mt-1">
                      {result.job_title_confidence.message}
                    </p>
                  </div>
                )}
              </div>

              {/* Tabs */}
              <div className="flex gap-1 border-b border-[var(--border)] overflow-x-auto">
                {TABS.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`px-3 py-2 text-xs font-medium whitespace-nowrap transition-colors
                      ${
                        activeTab === tab.id
                          ? "border-b-2 border-[var(--accent-blue)] text-[var(--accent-blue)]"
                          : "text-[var(--text-muted)] hover:text-[var(--text-primary)]"
                      }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              {/* Tab content */}
              {activeTab === "diff" && (
                <DiffViewer
                  original={latexContent}
                  optimized={result.optimized_latex}
                />
              )}
              {activeTab === "bullets" && (
                <BulletAnalysis bullets={result.bullet_analyses ?? []} />
              )}
              {activeTab === "suggestions" && (
                <SuggestionsList suggestions={result.suggestions} />
              )}
              {activeTab === "breakdown" && result.breakdown && (
                <ATSBreakdownPanel
                  breakdown={result.breakdown}
                  scoreBefore={result.ats_score_before}
                  scoreAfter={result.ats_score}
                  scoreDelta={result.ats_score_delta}
                />
              )}
              {activeTab === "skills" &&
                result.skill_gap?.coverage_by_category && (
                  <SkillGapChart
                    coverageByCategory={result.skill_gap.coverage_by_category}
                    missingCategories={
                      result.skill_gap.missing_categories ?? []
                    }
                  />
                )}
              {activeTab === "sections" && result.section_scores && (
                <SectionScoreCards sectionScores={result.section_scores} />
              )}
              {activeTab === "output" && (
                <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] overflow-hidden">
                  <div className="flex items-center justify-between px-4 py-3 bg-[var(--bg-secondary)] border-b border-[var(--border)]">
                    <span className="text-sm font-semibold">
                      Optimized LaTeX — Ready to Copy
                    </span>
                    <div className="flex gap-2">
                      <button
                        onClick={downloadPDF}
                        className="text-xs px-3 py-1 rounded-lg transition-all font-semibold bg-[var(--accent-green)]/20 text-[var(--accent-green)] border border-[var(--accent-green)]/30 hover:bg-[var(--accent-green)]/30"
                      >
                        📄 Download LaTeX
                      </button>
                      <button
                        onClick={copyOptimized}
                        className={`text-xs px-3 py-1 rounded-lg transition-all font-semibold
                          ${
                            copied
                              ? "bg-green-500/20 text-green-400 border border-green-500/30"
                              : "bg-[var(--accent-blue)]/20 text-[var(--accent-blue)] border border-[var(--accent-blue)]/30 hover:bg-[var(--accent-blue)]/30"
                          }`}
                      >
                        {copied ? "✓ Copied!" : "Copy LaTeX"}
                      </button>
                    </div>
                  </div>
                  <pre className="p-4 text-xs font-mono text-[var(--text-primary)] overflow-auto max-h-[600px] whitespace-pre-wrap leading-relaxed">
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

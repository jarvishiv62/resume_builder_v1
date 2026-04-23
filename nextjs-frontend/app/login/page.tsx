'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { authApi } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const [form,    setForm]    = useState({ email: '', password: '' });
  const [error,   setError]   = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setError(null);
    if (!form.email || !form.password) {
      setError('Email and password are required.');
      return;
    }
    setLoading(true);
    try {
      await authApi.login({ email: form.email, password: form.password });
      router.replace('/');
    } catch (err: any) {
      const msg = err?.response?.data?.message
        ?? Object.values(err?.response?.data?.errors ?? {})[0]
        ?? 'Login failed.';
      setError(Array.isArray(msg) ? msg[0] : String(msg));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4" style={{ background: 'var(--bg-primary)' }}>
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="text-4xl mb-3">📄</div>
          <h1 className="text-xl font-bold text-[var(--text-primary)]">Resume Optimizer</h1>
          <p className="text-sm text-[var(--text-muted)] mt-1">Sign in to continue</p>
        </div>

        <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-6 flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wide">Email</label>
            <input
              type="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
              placeholder="you@example.com"
              className="rounded-lg border border-[var(--border)] bg-[var(--bg-secondary)]
                         text-sm text-[var(--text-primary)] placeholder-[var(--text-muted)]
                         px-3 py-2 focus:outline-none focus:border-[var(--accent-blue)] transition-colors"
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wide">Password</label>
            <input
              type="password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
              placeholder="••••••••"
              className="rounded-lg border border-[var(--border)] bg-[var(--bg-secondary)]
                         text-sm text-[var(--text-primary)] placeholder-[var(--text-muted)]
                         px-3 py-2 focus:outline-none focus:border-[var(--accent-blue)] transition-colors"
            />
          </div>

          {error && (
            <p className="text-xs text-red-400 bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
              ⚠ {error}
            </p>
          )}

          <button
            onClick={handleSubmit}
            disabled={loading}
            className="w-full py-2.5 rounded-lg font-semibold text-sm
                       bg-[var(--accent-blue)] text-white
                       hover:brightness-110 disabled:opacity-50 disabled:cursor-not-allowed
                       transition-all"
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Signing in...
              </span>
            ) : 'Sign In'}
          </button>

          <p className="text-center text-xs text-[var(--text-muted)]">
            Don&apos;t have an account?{' '}
            <Link href="/register" className="text-[var(--accent-blue)] hover:underline">
              Register
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

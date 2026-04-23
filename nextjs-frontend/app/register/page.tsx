'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { authApi } from '@/lib/api';

export default function RegisterPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    name: '', email: '', password: '', password_confirmation: '',
  });
  const [error,   setError]   = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setError(null);
    if (!form.name || !form.email || !form.password) {
      setError('All fields are required.');
      return;
    }
    if (form.password !== form.password_confirmation) {
      setError('Passwords do not match.');
      return;
    }
    setLoading(true);
    try {
      await authApi.register(form);
      router.replace('/');
    } catch (err: any) {
      const errors = err?.response?.data?.errors;
      const msg    = errors
        ? Object.values(errors).flat().join(' ')
        : (err?.response?.data?.message ?? 'Registration failed.');
      setError(String(msg));
    } finally {
      setLoading(false);
    }
  };

  const fields: { key: keyof typeof form; label: string; type: string; placeholder: string }[] = [
    { key: 'name',                  label: 'Full Name',        type: 'text',     placeholder: 'John Doe' },
    { key: 'email',                 label: 'Email',            type: 'email',    placeholder: 'you@example.com' },
    { key: 'password',              label: 'Password',         type: 'password', placeholder: 'Min. 8 characters' },
    { key: 'password_confirmation', label: 'Confirm Password', type: 'password', placeholder: '••••••••' },
  ];

  return (
    <div className="min-h-screen flex items-center justify-center px-4" style={{ background: 'var(--bg-primary)' }}>
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="text-4xl mb-3">📄</div>
          <h1 className="text-xl font-bold text-[var(--text-primary)]">Create Account</h1>
          <p className="text-sm text-[var(--text-muted)] mt-1">Start optimizing your resume</p>
        </div>

        <div className="rounded-xl border border-[var(--border)] bg-[var(--bg-panel)] p-6 flex flex-col gap-4">
          {fields.map(({ key, label, type, placeholder }) => (
            <div key={key} className="flex flex-col gap-1.5">
              <label className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wide">
                {label}
              </label>
              <input
                type={type}
                value={form[key]}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                placeholder={placeholder}
                className="rounded-lg border border-[var(--border)] bg-[var(--bg-secondary)]
                           text-sm text-[var(--text-primary)] placeholder-[var(--text-muted)]
                           px-3 py-2 focus:outline-none focus:border-[var(--accent-blue)] transition-colors"
              />
            </div>
          ))}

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
                Creating account...
              </span>
            ) : 'Create Account'}
          </button>

          <p className="text-center text-xs text-[var(--text-muted)]">
            Already have an account?{' '}
            <Link href="/login" className="text-[var(--accent-blue)] hover:underline">
              Sign In
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

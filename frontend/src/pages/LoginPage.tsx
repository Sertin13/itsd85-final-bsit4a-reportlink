import { FormEvent, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { Alert } from "../components/Feedback";
import { userMessage } from "../components/errorMessages";

export function LoginPage() {
  const { login, sessionExpired, clearSessionMessage } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const expired = sessionExpired || Boolean((location.state as { sessionExpired?: boolean } | null)?.sessionExpired);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    clearSessionMessage();
    setError("");
    setBusy(true);
    try {
      const user = await login(email, password);
      navigate(user.role === "admin" ? "/admin/dashboard" : "/dashboard", { replace: true });
    } catch (cause) {
      setError(userMessage(cause));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-10">
      <main className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <div className="mb-8">
          <p className="text-sm font-bold uppercase tracking-[0.18em] text-reportlink-primary">ReportLink</p>
          <h1 className="mt-4 text-3xl font-bold tracking-tight">Welcome back</h1>
          <p className="mt-2 text-slate-600">Sign in to your ReportLink workspace.</p>
        </div>
        {expired && <div className="mb-4"><Alert tone="notice">Your session expired. Sign in again.</Alert></div>}
        {error && <div className="mb-4"><Alert>{error}</Alert></div>}
        <form onSubmit={submit} className="space-y-5">
          <div>
            <label htmlFor="email" className="mb-1 block text-sm font-semibold">Email address</label>
            <input id="email" type="email" autoComplete="username" required maxLength={254} value={email}
              onChange={(event) => setEmail(event.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-3 outline-none focus:border-reportlink-primary focus:ring-2 focus:ring-emerald-100" />
          </div>
          <div>
            <label htmlFor="password" className="mb-1 block text-sm font-semibold">Password</label>
            <input id="password" type="password" autoComplete="current-password" required maxLength={1024} value={password}
              onChange={(event) => setPassword(event.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-3 outline-none focus:border-reportlink-primary focus:ring-2 focus:ring-emerald-100" />
          </div>
          <button type="submit" disabled={busy} className="w-full rounded-lg bg-reportlink-primary px-4 py-3 font-semibold text-white hover:bg-emerald-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700 disabled:cursor-wait disabled:opacity-60">
            {busy ? "Signing in…" : "Sign in"}
          </button>
        </form>
        <p className="mt-6 text-xs leading-relaxed text-slate-500">Use your provisioned student or administrator account. Public registration is not available.</p>
      </main>
    </div>
  );
}

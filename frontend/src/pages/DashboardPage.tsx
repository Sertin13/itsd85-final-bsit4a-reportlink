import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import type { Report } from "../lib/api";
import { listReports } from "../lib/api";
import { Alert, EmptyState, Loading, StatusBadge } from "../components/Feedback";
import { userMessage } from "../components/errorMessages";

type Summary = { total: number; pending: number; in_progress: number; resolved: number; recent: Report[] };

export function DashboardPage() {
  const { token, user } = useAuth();
  const isAdmin = user?.role === "admin";
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [all, pending, inProgress, resolved] = await Promise.all([
          listReports({ page_size: 5 }, token ?? undefined),
          listReports({ page_size: 1, status: "pending" }, token ?? undefined),
          listReports({ page_size: 1, status: "in_progress" }, token ?? undefined),
          listReports({ page_size: 1, status: "resolved" }, token ?? undefined),
        ]);
        if (active) setSummary({
          total: all.total,
          pending: pending.total,
          in_progress: inProgress.total,
          resolved: resolved.total,
          recent: all.items,
        });
      } catch (cause) {
        if (active) setError(userMessage(cause));
      }
    }
    void load();
    return () => { active = false; };
  }, [token]);

  return <>
    <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div><p className="text-sm font-semibold text-reportlink-primary">{isAdmin ? "Administrator workspace" : "Your workspace"}</p><h1 className="mt-1 text-3xl font-bold">{isAdmin ? "Administrator dashboard" : "Your dashboard"}</h1><p className="mt-2 text-slate-600">{isAdmin ? "A current view of campus facility reports." : "A quick view of your facility reports."}</p></div>
      {isAdmin ? <Link to="/admin/reports" className="rounded-lg bg-reportlink-primary px-4 py-3 font-semibold text-white hover:bg-emerald-800">Open report queue</Link> : <Link to="/reports/new" className="rounded-lg bg-reportlink-primary px-4 py-3 font-semibold text-white hover:bg-emerald-800">New report</Link>}
    </div>
    {error && <div className="mb-5"><Alert>{error}</Alert></div>}
    {isAdmin && <div className="mb-5"><Alert tone="notice">Duplicate-check health is not exposed by the API. Availability is reported when a user runs a check; detection events are shown in Detection logs.</Alert></div>}
    {!summary && !error ? <Loading label="Loading your reports" /> : summary && <>
      <section aria-label="Report totals" className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[["Total reports", summary.total], ["Pending", summary.pending], ["In progress", summary.in_progress], ["Resolved", summary.resolved]].map(([label, count]) =>
          <div key={label} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm"><p className="text-sm text-slate-600">{label}</p><p className="mt-3 text-3xl font-bold">{count}</p></div>)}
      </section>
      <section className="mt-8">
        <div className="mb-3 flex items-center justify-between"><h2 className="text-xl font-bold">{isAdmin ? "Recent campus reports" : "Recent reports"}</h2><Link to={isAdmin ? "/admin/reports" : "/reports"} className="text-sm font-semibold text-reportlink-primary underline">View all</Link></div>
        {summary.recent.length === 0 ? <EmptyState>{isAdmin ? "No campus reports are available." : <>You have not submitted a report yet. Use <span className="font-semibold">New report</span> when you are ready.</>}</EmptyState> :
          <div className="space-y-3">{summary.recent.map((report) => <Link key={report.id} to={`${isAdmin ? "/admin/reports" : "/reports"}/${report.id}`} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm hover:border-emerald-300">
            <span className="font-semibold">{report.title}</span><StatusBadge status={report.status} />
          </Link>)}</div>}
      </section>
    </>}
  </>;
}

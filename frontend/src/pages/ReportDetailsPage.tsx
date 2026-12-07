import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { Alert, Loading, StatusBadge } from "../components/Feedback";
import { userMessage } from "../components/errorMessages";
import { getHistory, getReport, listLocations, type HistoryItem, type Location, type Report } from "../lib/api";

export function ReportDetailsPage() {
  const { id = "" } = useParams();
  const { token, user } = useAuth();
  const locationState = useLocation().state as { saved?: boolean; logUnassociated?: boolean } | null;
  const [report, setReport] = useState<Report | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [locations, setLocations] = useState<Location[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [current, historyResult] = await Promise.all([
          getReport(id, token ?? undefined),
          getHistory(id, token ?? undefined),
        ]);
        if (active) { setReport(current); setHistory(historyResult.items); }
        void listLocations(token ?? undefined).then((result) => { if (active) setLocations(result.items); }).catch(() => undefined);
      } catch (cause) {
        if (active) setError(userMessage(cause));
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => { active = false; };
  }, [id, token]);

  if (loading) return <Loading label="Loading report" />;
  if (!report) return <div className="space-y-4"><Alert>{error || "This report could not be found."}</Alert><Link to="/reports" className="font-semibold text-reportlink-primary underline">Back to reports</Link></div>;
  const location = locations.find((item) => item.id === report.location_id);
  const canEdit = user?.role === "student" && report.user_id === user.id && report.status === "pending";

  return <>
    <div className="mb-5"><Link to="/reports" className="text-sm font-semibold text-reportlink-primary underline">← My reports</Link></div>
    {locationState?.saved && <div className="mb-4"><Alert tone="success">Your report was submitted.</Alert></div>}
    {locationState?.logUnassociated && <div className="mb-4"><Alert tone="notice">Your report was saved. Duplicate-check details could not be associated.</Alert></div>}
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-8">
      <div className="flex flex-wrap items-start justify-between gap-4"><div><p className="text-sm font-semibold text-reportlink-primary">Report #{report.id}</p><h1 className="mt-2 text-3xl font-bold">{report.title}</h1></div><StatusBadge status={report.status} /></div>
      <div className="mt-6 grid gap-4 border-y border-slate-100 py-5 sm:grid-cols-2">
        <div><p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Location</p><p className="mt-1 font-medium">{location ? `${location.building} · ${location.room}` : `Location ${report.location_id}`}</p></div>
        <div><p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Submitted</p><p className="mt-1 font-medium">{new Date(report.created_at).toLocaleString()}</p></div>
      </div>
      <section className="py-6"><h2 className="text-lg font-bold">Description</h2><p className="mt-2 whitespace-pre-wrap leading-relaxed text-slate-700">{report.description}</p></section>
      <section className="border-t border-slate-100 py-6"><h2 className="text-lg font-bold">Status history</h2>
        {history.length ? <ol className="mt-4 space-y-4">{history.map((item) => <li key={item.id} className="flex gap-3">
          <span aria-hidden="true" className="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full bg-reportlink-primary" />
          <div><div className="flex flex-wrap items-center gap-2"><StatusBadge status={item.status} />{item.previous_status && <span className="text-sm text-slate-600">Updated from {item.previous_status === "in_progress" ? "In progress" : item.previous_status}</span>}</div><p className="mt-1 text-sm text-slate-600">{new Date(item.timestamp).toLocaleString()}</p></div>
        </li>)}</ol> : <p className="mt-3 text-sm text-slate-600">No status history is available.</p>}
      </section>
      <div className="flex flex-wrap gap-3 border-t border-slate-100 pt-5">
        {canEdit && <Link to={`/reports/${report.id}/edit`} className="rounded-lg bg-reportlink-primary px-4 py-3 font-semibold text-white hover:bg-emerald-800">Edit report</Link>}
        <Link to="/reports" className="rounded-lg border border-slate-300 px-4 py-3 font-semibold hover:bg-slate-50">Back to reports</Link>
      </div>
    </article>
  </>;
}

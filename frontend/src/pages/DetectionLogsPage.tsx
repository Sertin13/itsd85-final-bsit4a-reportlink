import { FormEvent, useEffect, useState } from "react";
import { useAuth } from "../auth/useAuth";
import { Alert, EmptyState, Loading } from "../components/Feedback";
import { userMessage } from "../components/errorMessages";
import { listDetectionLogs, type DetectionLog, type DetectionLogPage, type DetectionLogQuery } from "../lib/api";

function candidateSummary(output: Record<string, unknown>[]) {
  return output.map((entry) => {
    const reportId = Number.isInteger(entry.report_id) ? `Report #${entry.report_id}` : "Candidate";
    const similarity = typeof entry.similarity === "number" && Number.isFinite(entry.similarity)
      ? ` (${Math.round(entry.similarity * 100)}%)` : "";
    return `${reportId}${similarity}`;
  }).join(", ") || "No candidates recorded";
}

function LogCard({ item }: { item: DetectionLog }) {
  return <article className="space-y-3 rounded-xl border border-slate-200 bg-white p-4">
    <div className="flex flex-wrap items-center justify-between gap-2"><h2 className="font-semibold">Detection #{item.id}</h2><span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold">{item.outcome}</span></div>
    <dl className="grid gap-3 text-sm sm:grid-cols-2 lg:grid-cols-3">
      <div><dt className="text-slate-500">Time</dt><dd>{new Date(item.timestamp).toLocaleString()}</dd></div>
      <div><dt className="text-slate-500">Account ID</dt><dd>{item.user_id}</dd></div>
      <div><dt className="text-slate-500">Associated report</dt><dd>{item.report_id ? `Report #${item.report_id}` : "Not associated"}</dd></div>
      <div><dt className="text-slate-500">Input reference</dt><dd className="break-all font-mono text-xs">{item.input_reference}</dd></div>
      <div><dt className="text-slate-500">Algorithm version</dt><dd>{item.version}</dd></div>
      <div><dt className="text-slate-500">Top score / threshold</dt><dd>{item.score === null ? "—" : `${(item.score * 100).toFixed(1)}%`} / {(item.threshold * 100).toFixed(1)}%</dd></div>
      <div><dt className="text-slate-500">Processing time</dt><dd>{item.processing_ms === null ? "—" : `${item.processing_ms.toFixed(1)} ms`}</dd></div>
      <div className="sm:col-span-2"><dt className="text-slate-500">Candidate summaries</dt><dd>{candidateSummary(item.output)}</dd></div>
    </dl>
  </article>;
}

export function DetectionLogsPage() {
  const { token } = useAuth();
  const [filters, setFilters] = useState({ user_id: "", report_id: "", outcome: "", date_from: "", date_to: "" });
  const [query, setQuery] = useState<DetectionLogQuery>({ page: 1, page_size: 20 });
  const [logs, setLogs] = useState<DetectionLogPage | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    void listDetectionLogs(token ?? undefined, query).then((result) => {
      if (active) { setLogs(result); setError(""); }
    }).catch((cause: unknown) => { if (active) setError(userMessage(cause)); });
    return () => { active = false; };
  }, [query, token]);

  function submit(event: FormEvent) {
    event.preventDefault();
    const start = filters.date_from ? new Date(filters.date_from).toISOString() : undefined;
    const end = filters.date_to ? new Date(filters.date_to).toISOString() : undefined;
    if (start && end && start > end) { setError("The start date must be before the end date."); return; }
    const next: DetectionLogQuery = {
      page: 1, page_size: 20,
      ...(filters.user_id ? { user_id: Number(filters.user_id) } : {}),
      ...(filters.report_id ? { report_id: Number(filters.report_id) } : {}),
      ...(filters.outcome.trim() ? { outcome: filters.outcome.trim() } : {}),
      ...(start ? { date_from: start } : {}),
      ...(end ? { date_to: end } : {}),
    };
    setLogs(null);
    setQuery(next);
  }

  const totalPages = logs ? Math.ceil(logs.total / logs.page_size) : 0;

  return <>
    <header className="mb-6"><p className="text-sm font-semibold text-reportlink-primary">Administration</p><h1 className="mt-1 text-3xl font-bold">Detection logs</h1><p className="mt-2 text-slate-600">Review minimized detection metadata and outcomes.</p></header>
    <div className="mb-5"><Alert tone="notice">NLP health is not exposed by the API. Duplicate-check availability is shown when a user runs a check. Real-data processing and log retention remain subject to approval.</Alert></div>
    <form onSubmit={submit} className="mb-5 grid gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-3">
      <div><label htmlFor="log-user-id" className="mb-1 block text-sm font-semibold">Account ID</label><input id="log-user-id" type="number" min="1" value={filters.user_id} onChange={(event) => setFilters({ ...filters, user_id: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2" /></div>
      <div><label htmlFor="log-report-id" className="mb-1 block text-sm font-semibold">Report ID</label><input id="log-report-id" type="number" min="1" value={filters.report_id} onChange={(event) => setFilters({ ...filters, report_id: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2" /></div>
      <div><label htmlFor="log-outcome" className="mb-1 block text-sm font-semibold">Outcome</label><input id="log-outcome" maxLength={30} value={filters.outcome} onChange={(event) => setFilters({ ...filters, outcome: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2" /></div>
      <div><label htmlFor="log-date-from" className="mb-1 block text-sm font-semibold">From</label><input id="log-date-from" type="datetime-local" value={filters.date_from} onChange={(event) => setFilters({ ...filters, date_from: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2" /></div>
      <div><label htmlFor="log-date-to" className="mb-1 block text-sm font-semibold">To</label><input id="log-date-to" type="datetime-local" value={filters.date_to} onChange={(event) => setFilters({ ...filters, date_to: event.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2" /></div>
      <button className="self-end rounded-lg border border-slate-300 px-4 py-2 font-semibold hover:bg-slate-50">Apply filters</button>
    </form>
    {error && <div className="mb-4"><Alert>{error}</Alert></div>}
    {!logs && !error ? <Loading label="Loading detection logs" /> : logs && logs.items.length === 0 ? <EmptyState>No detection logs match these filters.</EmptyState> : logs && <>
      <div className="space-y-3">{logs.items.map((item) => <LogCard key={item.id} item={item} />)}</div>
      <div className="mt-5 flex items-center justify-between gap-3"><p className="text-sm text-slate-600">{logs.total} log{logs.total === 1 ? "" : "s"} · Page {logs.page} of {Math.max(totalPages, 1)}</p><div className="flex gap-2"><button type="button" disabled={logs.page <= 1} onClick={() => { setLogs(null); setQuery({ ...query, page: logs.page - 1 }); }} className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40">Previous</button><button type="button" disabled={logs.page >= totalPages} onClick={() => { setLogs(null); setQuery({ ...query, page: logs.page + 1 }); }} className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40">Next</button></div></div>
    </>}
  </>;
}

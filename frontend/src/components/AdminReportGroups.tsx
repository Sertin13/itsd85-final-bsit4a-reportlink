import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { Alert, EmptyState, Loading, StatusBadge } from "./Feedback";
import { userMessage } from "./errorMessages";
import { listLocationCategoryReports, listLocations, listReportGroups, REPORT_CATEGORY_LABELS, type AdminGroupedReportPage, type Location, type ReportCategoryFilter, type ReportLocationGroupPage, type ReportStatus } from "../lib/api";

export function AdminReportGroups() {
  const { token } = useAuth();
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState<{ search?: string; status?: ReportStatus | ""; category?: ReportCategoryFilter | ""; location_id?: number | ""; sort_by: "created_at" | "updated_at" | "title" | "status"; sort_order: "asc" | "desc"; page: number }>({ page: 1, sort_by: "created_at", sort_order: "desc" });
  const [result, setResult] = useState<ReportLocationGroupPage | null>(null);
  const [locations, setLocations] = useState<Location[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    void listReportGroups({ ...query, page_size: 10 }, token ?? undefined).then((page) => { if (active) { setResult(page); setError(""); } }).catch((cause: unknown) => { if (active) setError(userMessage(cause)); });
    return () => { active = false; };
  }, [query, token]);
  useEffect(() => { let active = true; void listLocations(token ?? undefined).then((page) => { if (active) setLocations(page.items); }).catch(() => undefined); return () => { active = false; }; }, [token]);
  function searchSubmit(event: FormEvent) { event.preventDefault(); setQuery((current) => ({ ...current, page: 1, search })); }
  return <>
    <div className="mb-6 flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold text-reportlink-primary">Administration</p><h1 className="mt-1 text-3xl font-bold">Reports by location and concern</h1><p className="mt-2 text-slate-600">{result?.total_reports ?? 0} matching reports across {result?.total ?? 0} locations.</p></div></div>
    <section aria-label="Report group filters" className="mb-5 grid gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-3">
      <form onSubmit={searchSubmit} className="sm:col-span-2"><label htmlFor="group-search" className="mb-1 block text-sm font-semibold">Search report text</label><div className="flex gap-2"><input id="group-search" value={search} onChange={(event) => setSearch(event.target.value)} maxLength={2000} className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2" /><button className="rounded-lg border border-slate-300 px-3 py-2 font-semibold">Search</button></div></form>
      <div><label htmlFor="group-status" className="mb-1 block text-sm font-semibold">Status</label><select id="group-status" value={query.status ?? ""} onChange={(event) => setQuery((current) => ({ ...current, page: 1, status: event.target.value as ReportStatus | "" }))} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="">All statuses</option><option value="pending">Pending</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option></select></div>
      <div><label htmlFor="group-category" className="mb-1 block text-sm font-semibold">Concern category</label><select id="group-category" value={query.category ?? ""} onChange={(event) => setQuery((current) => ({ ...current, page: 1, category: event.target.value as ReportCategoryFilter | "" }))} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="">All categories</option>{Object.entries(REPORT_CATEGORY_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></div>
      <div><label htmlFor="group-location" className="mb-1 block text-sm font-semibold">Location</label><select id="group-location" value={query.location_id ?? ""} onChange={(event) => setQuery((current) => ({ ...current, page: 1, location_id: event.target.value ? Number(event.target.value) : "" }))} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="">All locations</option>{locations.map((location) => <option key={location.id} value={location.id}>{location.building} · {location.room}</option>)}</select></div>
      <div><label htmlFor="group-sort" className="mb-1 block text-sm font-semibold">Report order</label><select id="group-sort" value={`${query.sort_by}:${query.sort_order}`} onChange={(event) => { const [sort_by, sort_order] = event.target.value.split(":"); setQuery((current) => ({ ...current, page: 1, sort_by: sort_by as typeof current.sort_by, sort_order: sort_order as typeof current.sort_order })); }} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="created_at:desc">Newest first</option><option value="created_at:asc">Oldest first</option><option value="title:asc">Title A to Z</option><option value="title:desc">Title Z to A</option></select></div>
    </section>
    {error && <Alert>{error}</Alert>}{!result && !error ? <Loading label="Loading grouped reports" /> : result && !result.items.length ? <EmptyState>No reports match these filters.</EmptyState> : result && <>
      <div className="space-y-3">{result.items.map((group) => <details key={group.location_id} className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <summary className="cursor-pointer list-none p-4 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700"><span className="font-semibold">{group.building} · {group.room}</span><span className="ml-2 text-sm text-slate-600">Location ID {group.location_id} · {group.report_count} report{group.report_count === 1 ? "" : "s"}</span>
          <span className="mt-3 flex flex-wrap gap-2">{group.categories.map((entry) => <span key={entry.category} className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-900">{REPORT_CATEGORY_LABELS[entry.category]} · {entry.report_count}</span>)}</span>
        </summary>
        <div className="space-y-3 border-t border-slate-200 p-4">{group.categories.map((entry) => <CategoryGroup key={entry.category} locationId={group.location_id} category={entry.category} count={entry.report_count} search={query.search} status={query.status} sortBy={query.sort_by} sortOrder={query.sort_order} token={token ?? undefined} />)}</div>
      </details>)}</div>
      <div className="mt-5 flex items-center justify-between gap-3"><p className="text-sm text-slate-600">{result.total} location groups · Page {result.page} of {Math.max(result.total_pages, 1)}</p><div className="flex gap-2"><button disabled={result.page <= 1} onClick={() => setQuery((current) => ({ ...current, page: current.page - 1 }))} className="rounded-lg border px-3 py-2 text-sm disabled:opacity-40">Previous</button><button disabled={result.page >= result.total_pages} onClick={() => setQuery((current) => ({ ...current, page: current.page + 1 }))} className="rounded-lg border px-3 py-2 text-sm disabled:opacity-40">Next</button></div></div>
    </>}
  </>;
}

function CategoryGroup({ locationId, category, count, search, status, sortBy, sortOrder, token }: { locationId: number; category: ReportCategoryFilter; count: number; search?: string; status?: ReportStatus | ""; sortBy: "created_at" | "updated_at" | "title" | "status"; sortOrder: "asc" | "desc"; token?: string }) {
  const [pageNumber, setPageNumber] = useState(1);
  const [result, setResult] = useState<AdminGroupedReportPage | null>(null);
  const [error, setError] = useState("");
  const [open, setOpen] = useState(false);
  useEffect(() => {
    if (!open) return;
    let active = true;
    void listLocationCategoryReports(locationId, category, { page: pageNumber, page_size: 10, search, status, sort_by: sortBy, sort_order: sortOrder }, token).then((data) => { if (active) { setResult(data); setError(""); } }).catch((cause: unknown) => { if (active) setError(userMessage(cause)); });
    return () => { active = false; };
  }, [category, locationId, open, pageNumber, search, sortBy, sortOrder, status, token]);
  return <details onToggle={(event) => setOpen(event.currentTarget.open)} className="rounded-lg border border-slate-200"><summary className="cursor-pointer p-3 font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-emerald-700">{REPORT_CATEGORY_LABELS[category]} <span className="text-sm font-normal text-slate-600">({count})</span></summary><div className="space-y-3 p-3">{error && <Alert>{error}</Alert>}{!result && !error ? <Loading label="Loading category reports" /> : result && result.items.length === 0 ? <EmptyState>No reports in this category.</EmptyState> : result && result.items.map((report) => <article key={report.id} className="flex flex-col gap-2 rounded-lg bg-slate-50 p-3 sm:flex-row sm:items-center sm:justify-between"><div className="min-w-0"><Link className="font-semibold text-reportlink-primary underline" to={`/admin/reports/${report.id}`}>{report.title}</Link><p className="text-sm text-slate-600">{report.reporter_name} · {new Date(report.created_at).toLocaleDateString()}</p></div><StatusBadge status={report.status} /></article>)}{result && result.total_pages > 1 && <div className="flex items-center justify-between"><span className="text-xs text-slate-600">Page {result.page} of {result.total_pages}</span><div className="flex gap-2"><button disabled={pageNumber <= 1} onClick={() => setPageNumber((value) => value - 1)} className="rounded border px-2 py-1 text-sm disabled:opacity-40">Previous</button><button disabled={pageNumber >= result.total_pages} onClick={() => setPageNumber((value) => value + 1)} className="rounded border px-2 py-1 text-sm disabled:opacity-40">Next</button></div></div>}</div></details>;
}

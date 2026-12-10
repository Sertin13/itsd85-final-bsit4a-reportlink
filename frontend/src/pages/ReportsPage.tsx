import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { useLocation as useRouterLocation } from "react-router-dom";
import { Alert, EmptyState, Loading, StatusBadge } from "../components/Feedback";
import { userMessage } from "../components/errorMessages";
import { listLocations, listReports, REPORT_CATEGORIES, REPORT_CATEGORY_LABELS, type Location, type ReportPage, type ReportQuery, type ReportStatus } from "../lib/api";
import { AdminReportGroups } from "../components/AdminReportGroups";

export function ReportsPage() {
  const isAdmin = useRouterLocation().pathname.startsWith("/admin/");
  return isAdmin ? <AdminReportGroups /> : <StudentReportsPage />;
}

function StudentReportsPage() {
  const { token } = useAuth();
  const [query, setQuery] = useState<ReportQuery>({ page: 1, page_size: 10, sort_by: "created_at", sort_order: "desc" });
  const [search, setSearch] = useState("");
  const [reports, setReports] = useState<ReportPage | null>(null);
  const [locations, setLocations] = useState<Location[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    void listReports(query, token ?? undefined).then((result) => {
      if (active) { setReports(result); setError(""); }
    }).catch((cause: unknown) => { if (active) setError(userMessage(cause)); });
    return () => { active = false; };
  }, [query, token]);

  useEffect(() => {
    let active = true;
    void listLocations(token ?? undefined).then((result) => { if (active) setLocations(result.items); }).catch(() => undefined);
    return () => { active = false; };
  }, [token]);

  function submitSearch(event: FormEvent) {
    event.preventDefault();
    setQuery((current) => ({ ...current, page: 1, search }));
  }

  function updateFilter<K extends keyof ReportQuery>(key: K, value: ReportQuery[K]) {
    setQuery((current) => ({ ...current, page: 1, [key]: value }));
  }

  return <>
    <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div><p className="text-sm font-semibold text-reportlink-primary">Your submissions</p><h1 className="mt-1 text-3xl font-bold">My reports</h1></div>
      <Link to="/reports/new" className="rounded-lg bg-reportlink-primary px-4 py-3 font-semibold text-white hover:bg-emerald-800">Create report</Link>
    </div>
    <section aria-label="Report filters" className="mb-5 grid gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-4">
      <form onSubmit={submitSearch} className="sm:col-span-2"><label htmlFor="report-search" className="mb-1 block text-sm font-semibold">Search</label><div className="flex gap-2"><input id="report-search" value={search} onChange={(event) => setSearch(event.target.value)} maxLength={2000} placeholder="Search title or description" className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 focus:border-reportlink-primary focus:outline-none focus:ring-2 focus:ring-emerald-100" /><button className="rounded-lg border border-slate-300 px-3 py-2 font-semibold hover:bg-slate-50">Search</button></div></form>
      <div><label htmlFor="status-filter" className="mb-1 block text-sm font-semibold">Status</label><select id="status-filter" value={query.status ?? ""} onChange={(event) => updateFilter("status", event.target.value as ReportStatus | "")} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="">All statuses</option><option value="pending">Pending</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option></select></div>
      <div><label htmlFor="location-filter" className="mb-1 block text-sm font-semibold">Location</label><select id="location-filter" value={query.location_id ?? ""} onChange={(event) => updateFilter("location_id", event.target.value ? Number(event.target.value) : "")} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="">All locations</option>{locations.map((location) => <option key={location.id} value={location.id}>{location.building} · {location.room}</option>)}</select></div>
      <div><label htmlFor="category-filter" className="mb-1 block text-sm font-semibold">Category</label><select id="category-filter" value={query.category ?? ""} onChange={(event) => updateFilter("category", event.target.value as ReportQuery["category"])} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="">All categories</option>{REPORT_CATEGORIES.map((category) => <option key={category} value={category}>{REPORT_CATEGORY_LABELS[category]}</option>)}<option value="uncategorized">Uncategorized (legacy)</option></select></div>
      <div><label htmlFor="report-sort" className="mb-1 block text-sm font-semibold">Sort</label><select id="report-sort" value={query.sort_order} onChange={(event) => updateFilter("sort_order", event.target.value as "asc" | "desc")} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="desc">Newest first</option><option value="asc">Oldest first</option></select></div>
    </section>
    {error && <div className="mb-4"><Alert>{error}</Alert></div>}
    {!reports && !error ? <Loading label="Loading reports" /> : reports && reports.items.length === 0 ? <EmptyState>No reports match these filters.</EmptyState> : reports && <>
      <div className="space-y-3">
        {reports.items.map((report) => {
          const location = locations.find((item) => item.id === report.location_id);
          return <article key={report.id} className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:flex-row sm:items-center sm:justify-between">
            <div className="min-w-0"><h2 className="truncate font-semibold">{report.title}</h2><p className="mt-1 text-sm text-slate-600">{location ? `${location.building} · ${location.room}` : `Location ${report.location_id}`} · {REPORT_CATEGORY_LABELS[report.category]} · {new Date(report.created_at).toLocaleDateString()}</p></div>
            <div className="flex items-center justify-between gap-4 sm:justify-end"><StatusBadge status={report.status} /><Link to={`/reports/${report.id}`} className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold hover:bg-slate-50">View</Link></div>
          </article>;
        })}
      </div>
      <div className="mt-5 flex items-center justify-between gap-3">
        <p className="text-sm text-slate-600">{reports.total} report{reports.total === 1 ? "" : "s"} · Page {reports.page} of {Math.max(reports.total_pages, 1)}</p>
        <div className="flex gap-2"><button disabled={reports.page <= 1} onClick={() => updateFilter("page", reports.page - 1)} className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40">Previous</button><button disabled={reports.page >= reports.total_pages} onClick={() => updateFilter("page", reports.page + 1)} className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40">Next</button></div>
      </div>
    </>}
  </>;
}

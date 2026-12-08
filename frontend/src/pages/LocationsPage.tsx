import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { Alert, EmptyState, Loading } from "../components/Feedback";
import { ApiError, deleteLocation, listLocations, type LocationPage, type LocationQuery } from "../lib/api";
import { userMessage } from "../components/errorMessages";

export function LocationsPage() {
  const { token, user } = useAuth();
  const isAdmin = user?.role === "admin";
  const [query, setQuery] = useState<LocationQuery>({ page: 1, page_size: 10, sort_by: "building", sort_order: "asc" });
  const [search, setSearch] = useState("");
  const [locations, setLocations] = useState<LocationPage | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [deleting, setDeleting] = useState<number | null>(null);

  useEffect(() => {
    let active = true;
    void listLocations(token ?? undefined, query).then((result) => {
      if (active) { setLocations(result); setError(""); }
    }).catch((cause: unknown) => { if (active) setError(userMessage(cause)); });
    return () => { active = false; };
  }, [query, token]);

  function submitSearch(event: FormEvent) {
    event.preventDefault();
    setLocations(null);
    const next = { ...query, page: 1, search };
    setQuery(next);
  }

  async function removeLocation(id: number) {
    if (!window.confirm("Delete this location? A location used by a report cannot be deleted.")) return;
    setDeleting(id);
    setError("");
    setNotice("");
    try {
      await deleteLocation(id, token ?? undefined);
      setNotice("Location deleted.");
      const next = { ...query, page: locations && locations.items.length === 1 ? Math.max(1, (query.page ?? 1) - 1) : query.page };
      setLocations(null);
      setQuery(next);
    } catch (cause) {
      setError(cause instanceof ApiError && cause.status === 409
        ? "This location is referenced by a report and cannot be deleted."
        : userMessage(cause));
    } finally {
      setDeleting(null);
    }
  }

  return <>
    <header className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div><p className="text-sm font-semibold text-reportlink-primary">{isAdmin ? "Administration" : "Campus directory"}</p><h1 className="mt-1 text-3xl font-bold">Campus locations</h1><p className="mt-2 text-slate-600">{isAdmin ? "Manage the locations available for facility reports." : "Browse locations available for facility reports."}</p></div>
      {isAdmin && <Link to="/admin/locations/new" className="rounded-lg bg-reportlink-primary px-4 py-3 font-semibold text-white hover:bg-emerald-800">Add location</Link>}
    </header>
    <form onSubmit={submitSearch} className="mb-5 flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-end">
      <div className="min-w-0 flex-1"><label htmlFor="location-search" className="mb-1 block text-sm font-semibold">Search building or room</label><input id="location-search" value={search} maxLength={200} onChange={(event) => setSearch(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2" /></div>
      <div><label htmlFor="location-sort" className="mb-1 block text-sm font-semibold">Sort by</label><select id="location-sort" value={query.sort_by ?? "building"} onChange={(event) => { setLocations(null); setQuery({ ...query, page: 1, sort_by: event.target.value as LocationQuery["sort_by"] }); }} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="building">Building</option><option value="room">Room</option><option value="created_at">Created</option><option value="updated_at">Updated</option></select></div>
      <div><label htmlFor="location-order" className="mb-1 block text-sm font-semibold">Order</label><select id="location-order" value={query.sort_order ?? "asc"} onChange={(event) => { setLocations(null); setQuery({ ...query, page: 1, sort_order: event.target.value as "asc" | "desc" }); }} className="w-full rounded-lg border border-slate-300 px-3 py-2"><option value="asc">Ascending</option><option value="desc">Descending</option></select></div>
      <button className="rounded-lg border border-slate-300 px-4 py-2 font-semibold hover:bg-slate-50">Search</button>
    </form>
    {notice && <div className="mb-4"><Alert tone="success">{notice}</Alert></div>}
    {error && <div className="mb-4"><Alert>{error}</Alert></div>}
    {!locations && !error ? <Loading label="Loading locations" /> : locations && locations.items.length === 0 ? <EmptyState>No locations match this search.</EmptyState> : locations && <>
      <div className="space-y-3">{locations.items.map((location) => <article key={location.id} className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-center sm:justify-between">
        <div><h2 className="font-semibold">{location.building}</h2><p className="mt-1 text-sm text-slate-600">{location.room}</p></div>
        {isAdmin && <div className="flex flex-wrap gap-2"><Link to={`/admin/locations/${location.id}/edit`} className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold hover:bg-slate-50">Edit</Link><button type="button" disabled={deleting === location.id} onClick={() => void removeLocation(location.id)} className="rounded-lg border border-red-300 px-3 py-2 text-sm font-semibold text-red-800 hover:bg-red-50 disabled:opacity-50">{deleting === location.id ? "Deleting…" : "Delete"}</button></div>}
      </article>)}</div>
      <div className="mt-5 flex items-center justify-between gap-3"><p className="text-sm text-slate-600">{locations.total} location{locations.total === 1 ? "" : "s"} · Page {locations.page} of {Math.max(1, locations.total_pages)}</p><div className="flex gap-2"><button type="button" disabled={locations.page <= 1} onClick={() => { setLocations(null); setQuery({ ...query, page: locations.page - 1 }); }} className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40">Previous</button><button type="button" disabled={locations.page >= locations.total_pages} onClick={() => { setLocations(null); setQuery({ ...query, page: locations.page + 1 }); }} className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40">Next</button></div></div>
    </>}
  </>;
}

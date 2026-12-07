export function Alert({ children, tone = "error" }: { children: React.ReactNode; tone?: "error" | "notice" | "success" }) {
  const styles = {
    error: "border-red-200 bg-red-50 text-red-800",
    notice: "border-orange-200 bg-orange-50 text-orange-900",
    success: "border-emerald-200 bg-emerald-50 text-emerald-900",
  };
  return <div role={tone === "error" ? "alert" : "status"} className={`rounded-lg border p-4 text-sm ${styles[tone]}`}>{children}</div>;
}

export function Loading({ label = "Loading" }: { label?: string }) {
  return <p role="status" className="py-8 text-center text-sm text-slate-600">{label}…</p>;
}

export function EmptyState({ children }: { children: React.ReactNode }) {
  return <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-slate-600">{children}</div>;
}

export function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    pending: "bg-amber-100 text-amber-900",
    in_progress: "bg-blue-100 text-blue-900",
    resolved: "bg-emerald-100 text-emerald-900",
  };
  const label = status === "in_progress" ? "In progress" : status.charAt(0).toUpperCase() + status.slice(1);
  return <span className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${styles[status] ?? "bg-slate-100 text-slate-800"}`}>{label}</span>;
}

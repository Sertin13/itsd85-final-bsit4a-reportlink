import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/useAuth";

export function AppLayout() {
  const { user, logout } = useAuth();
  const links = user?.role === "admin" ? [
    { to: "/admin/dashboard", label: "Dashboard", icon: "D" },
    { to: "/admin/reports", label: "Report queue", icon: "R" },
    { to: "/locations", label: "Locations", icon: "L" },
    { to: "/admin/detection-logs", label: "Detection logs", icon: "N" },
  ] : [
    { to: "/dashboard", label: "Dashboard", icon: "D" },
    { to: "/reports", label: "My reports", icon: "R" },
    { to: "/locations", label: "Locations", icon: "L" },
  ];
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 md:flex">
      <aside className="hidden w-60 shrink-0 flex-col bg-reportlink-forest text-white md:flex">
        <div className="border-b border-white/10 px-6 py-6">
          <p className="text-2xl font-bold tracking-tight">ReportLink</p>
          <p className="mt-1 text-xs text-emerald-100">Campus facility reports</p>
        </div>
        <nav aria-label="Main navigation" className="flex-1 space-y-1 p-3">
          {links.map((link) => <NavLink key={link.to} to={link.to} className={({ isActive }) =>
            `flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium ${isActive ? "bg-white/15 text-white" : "text-emerald-50 hover:bg-white/10"}`
          }><span aria-hidden="true" className="w-5 text-center">{link.icon}</span>{link.label}</NavLink>)}
        </nav>
        <div className="border-t border-white/10 p-4">
          <p className="truncate text-sm font-semibold">{user?.name}</p>
          <p className="truncate text-xs text-emerald-100">{user?.email}</p>
          <button className="mt-4 w-full rounded-lg border border-white/30 px-3 py-2 text-sm hover:bg-white/10" onClick={logout}>Sign out</button>
          <p className="mt-3 text-xs text-emerald-100">Sign out clears this browser session. The API token expires on its own.</p>
        </div>
      </aside>

      <div className="flex min-h-screen min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between bg-reportlink-forest px-4 py-3 text-white md:hidden">
          <span className="text-lg font-bold">ReportLink</span>
          <button className="rounded-lg border border-white/40 px-3 py-2 text-sm" onClick={logout}>Sign out</button>
        </header>
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 pb-24 sm:px-6 md:px-8 md:py-8">
          <Outlet />
        </main>
        <nav aria-label="Mobile navigation" className={`fixed inset-x-0 bottom-0 z-10 grid grid-cols-2 gap-1 border-t border-slate-200 bg-white/95 p-2 shadow-lg backdrop-blur md:hidden ${links.length > 2 ? "grid-rows-2" : ""}`}>
          {links.map((link) => <NavLink key={link.to} to={link.to} className={({ isActive }) =>
            `rounded-lg px-3 py-2 text-center text-sm font-semibold ${isActive ? "text-reportlink-primary" : "text-slate-600"}`
          }>{link.label}</NavLink>)}
        </nav>
      </div>
    </div>
  );
}

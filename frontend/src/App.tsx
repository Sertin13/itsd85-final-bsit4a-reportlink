import { BrowserRouter, Navigate, Outlet, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./auth/AuthProvider";
import { useAuth } from "./auth/useAuth";
import { AppLayout } from "./components/AppLayout";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { ReportDetailsPage } from "./pages/ReportDetailsPage";
import { ReportFormPage } from "./pages/ReportFormPage";
import { ReportsPage } from "./pages/ReportsPage";
import { LocationsPage } from "./pages/LocationsPage";
import { LocationFormPage } from "./pages/LocationFormPage";
import { DetectionLogsPage } from "./pages/DetectionLogsPage";

function RoleRoute({ role }: { role: "student" | "admin" }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== role) return <Navigate to={user.role === "admin" ? "/admin/dashboard" : "/dashboard"} replace />;
  return <Outlet />;
}

function AuthenticatedRoute() {
  const { user } = useAuth();
  return user ? <Outlet /> : <Navigate to="/login" replace />;
}

export function AppRoutes() {
  return <Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route element={<AuthenticatedRoute />}>
      <Route element={<AppLayout />}>
        <Route path="/locations" element={<LocationsPage />} />
      </Route>
    </Route>
    <Route element={<RoleRoute role="student" />}>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/reports/new" element={<ReportFormPage mode="create" />} />
        <Route path="/reports/:id" element={<ReportDetailsPage />} />
        <Route path="/reports/:id/edit" element={<ReportFormPage mode="edit" />} />
      </Route>
    </Route>
    <Route element={<RoleRoute role="admin" />}>
      <Route element={<AppLayout />}>
        <Route path="/admin/dashboard" element={<DashboardPage />} />
        <Route path="/admin/reports" element={<ReportsPage />} />
        <Route path="/admin/reports/:id" element={<ReportDetailsPage />} />
        <Route path="/admin/reports/:id/edit" element={<ReportFormPage mode="edit" />} />
        <Route path="/admin/locations/new" element={<LocationFormPage mode="create" />} />
        <Route path="/admin/locations/:id/edit" element={<LocationFormPage mode="edit" />} />
        <Route path="/admin/detection-logs" element={<DetectionLogsPage />} />
      </Route>
    </Route>
    <Route path="*" element={<Navigate to="/dashboard" replace />} />
  </Routes>;
}

export function App() {
  return <BrowserRouter><AuthProvider><AppRoutes /></AuthProvider></BrowserRouter>;
}

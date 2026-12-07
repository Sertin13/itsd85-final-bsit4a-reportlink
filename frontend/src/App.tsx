import { BrowserRouter, Navigate, Outlet, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./auth/AuthProvider";
import { useAuth } from "./auth/useAuth";
import { AppLayout } from "./components/AppLayout";
import { Alert } from "./components/Feedback";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { ReportDetailsPage } from "./pages/ReportDetailsPage";
import { ReportFormPage } from "./pages/ReportFormPage";
import { ReportsPage } from "./pages/ReportsPage";

function StudentRoute() {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== "student") return <div className="p-6"><Alert>This workspace is for student accounts.</Alert></div>;
  return <Outlet />;
}

export function AppRoutes() {
  return <Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route element={<StudentRoute />}>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/reports/new" element={<ReportFormPage mode="create" />} />
        <Route path="/reports/:id" element={<ReportDetailsPage />} />
        <Route path="/reports/:id/edit" element={<ReportFormPage mode="edit" />} />
      </Route>
    </Route>
    <Route path="*" element={<Navigate to="/dashboard" replace />} />
  </Routes>;
}

export function App() {
  return <BrowserRouter><AuthProvider><AppRoutes /></AuthProvider></BrowserRouter>;
}

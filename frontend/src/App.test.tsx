import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AppRoutes } from "./App";
import { AuthProvider } from "./auth/AuthProvider";
import { ReportDetailsPage } from "./pages/ReportDetailsPage";

const student = { id: 5, name: "Synthetic Student", email: "student@example.test", role: "student" as const };
const report = {
  id: 12,
  user_id: 5,
  location_id: 2,
  category: "appliance" as const,
  title: "Broken classroom fan",
  description: "The ceiling fan has stopped working.",
  status: "pending" as const,
  created_at: "2026-12-01T12:00:00Z",
  updated_at: "2026-12-01T12:00:00Z",
};
const page = { items: [], page: 1, page_size: 5, total: 0, total_pages: 0 };
const respond = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status,
  headers: { "Content-Type": "application/json" },
});
function renderRoutes(path = "/login") {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider><AppRoutes /></AuthProvider>
    </MemoryRouter>,
  );
}

afterEach(() => vi.unstubAllGlobals());

describe("student application routes", () => {
  it("sends a direct protected-route visit to login without a stored token", async () => {
    renderRoutes("/reports");
    expect(await screen.findByRole("heading", { name: "Welcome back" })).toBeInTheDocument();
    expect(screen.getByLabelText(/email address/i)).toBeInTheDocument();
  });

  it("routes an administrator login to the administrator report queue", async () => {
    const admin = { ...student, role: "admin" as const };
    const fetchMock = vi.fn().mockImplementation((url: string) => {
      if (url.includes("/auth/login")) return respond({
        access_token: "synthetic-admin-token", token_type: "bearer", expires_in: 3600, user: admin,
      });
      if (url.includes("/reports/groups/2/categories/appliance")) return respond({ items: [{ id: 12, user_id: 5, reporter_name: student.name, location_id: 2, category: "appliance", title: report.title, status: report.status, created_at: report.created_at, updated_at: report.updated_at }], page: 1, page_size: 10, total: 1, total_pages: 1 });
      if (url.includes("/reports/groups")) return respond({ items: [{ location_id: 2, building: "Sample", room: "101", report_count: 1, categories: [{ category: "appliance", report_count: 1 }] }], page: 1, page_size: 10, total: 1, total_reports: 1, total_pages: 1 });
      return respond(page);
    });
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes();
    await userEvent.type(screen.getByLabelText(/email address/i), "admin@example.test");
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByRole("heading", { name: "Administrator dashboard" })).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: /report queue/i }).length).toBeGreaterThanOrEqual(2);
    await userEvent.click(screen.getAllByRole("link", { name: /report queue/i })[0]);
    expect(await screen.findByRole("heading", { name: "Reports by location and concern" })).toBeInTheDocument();
    await userEvent.click(screen.getByText(/Sample · 101/));
    await userEvent.click(screen.getByText("Appliance", { selector: "summary" }));
    expect(screen.getByText(report.title)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/v1/reports/groups?page=1&page_size=10", expect.any(Object));
  });

  it("keeps student sessions out of administrator routes and navigation", async () => {
    const fetchMock = vi.fn().mockImplementation((url: string) => {
      if (url.includes("/auth/login")) return respond({
        access_token: "synthetic-student-token", token_type: "bearer", expires_in: 3600, user: student,
      });
      if (url.includes("/reports?")) return respond(page);
      return respond(page);
    });
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes("/admin/reports");
    await userEvent.type(await screen.findByLabelText(/email address/i), student.email);
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByRole("heading", { name: "Your dashboard" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /report queue/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Reports by location and concern" })).not.toBeInTheDocument();
  });

  it("shows only allowed status transitions to administrators and refreshes history", async () => {
    const admin = { ...student, role: "admin" as const };
    let currentReport: Omit<typeof report, "status"> & { status: "pending" | "in_progress" | "resolved" } = { ...report };
    let history: { id: number; report_id: number; previous_status: "pending" | "in_progress" | "resolved" | null; status: "pending" | "in_progress" | "resolved"; timestamp: string }[] = [{ id: 1, report_id: 12, previous_status: null, status: "pending", timestamp: report.created_at }];
    const fetchMock = vi.fn().mockImplementation((url: string, init?: RequestInit) => {
      if (url.includes("/auth/login")) return respond({ access_token: "synthetic-admin-token", token_type: "bearer", expires_in: 3600, user: admin });
      if (url.includes("/reports/groups/2/categories/appliance")) return respond({ items: [{ id: 12, user_id: 5, reporter_name: student.name, location_id: 2, category: "appliance", title: currentReport.title, status: currentReport.status, created_at: report.created_at, updated_at: report.updated_at }], page: 1, page_size: 10, total: 1, total_pages: 1 });
      if (url.includes("/reports/groups")) return respond({ items: [{ location_id: 2, building: "Sample", room: "101", report_count: 1, categories: [{ category: "appliance", report_count: 1 }] }], page: 1, page_size: 10, total: 1, total_reports: 1, total_pages: 1 });
      if (url.includes("/reports/12/status") && init?.method === "PATCH") {
        const status = JSON.parse(String(init.body)).status as "pending" | "in_progress" | "resolved";
        history = [...history, { id: 2, report_id: 12, previous_status: currentReport.status, status, timestamp: report.updated_at }];
        currentReport = { ...currentReport, status };
        return respond(currentReport);
      }
      if (url.includes("/reports/12/history")) return respond({ items: history });
      if (url.includes("/reports/12")) return respond(currentReport);
      if (url.includes("/locations?")) return respond({ items: [], page: 1, page_size: 100, total: 0, total_pages: 0 });
      return respond(page);
    });
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes("/admin/reports");
    await userEvent.type(await screen.findByLabelText(/email address/i), admin.email);
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
    await screen.findByRole("heading", { name: "Administrator dashboard" });
    await userEvent.click(screen.getAllByRole("link", { name: /report queue/i })[0]);
    await userEvent.click(await screen.findByText(/Sample · 101/));
    await userEvent.click(screen.getByText("Appliance", { selector: "summary" }));
    await userEvent.click(await screen.findByRole("link", { name: report.title }));

    expect(await screen.findByRole("heading", { name: report.title })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /mark in progress/i })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /resolve report/i })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /mark in progress/i }));
    expect(await screen.findByText(/status and history were updated/i)).toBeInTheDocument();
    expect(screen.getAllByText("In progress").length).toBeGreaterThan(0);
    expect(fetchMock.mock.calls.some(([url]) => url === "/api/v1/reports/12/status")).toBe(true);
  });

  it("clears the in-memory session and redirects after a protected API returns 401", async () => {
    const fetchMock = vi.fn().mockImplementation((url: string) => {
      if (url.includes("/auth/login")) {
        return respond({ access_token: "synthetic-token", token_type: "bearer", expires_in: 3600, user: student });
      }
      if (url.includes("/reports?")) return respond({
        error: { code: "UNAUTHENTICATED", message: "Authentication is required.", details: [] },
      }, 401);
      return respond(page);
    });
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes();
    await userEvent.type(screen.getByLabelText(/email address/i), student.email);
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByText(/your session expired/i)).toBeInTheDocument();
    expect(await screen.findByRole("heading", { name: "Welcome back" })).toBeInTheDocument();
    expect(screen.queryByText("synthetic-token")).not.toBeInTheDocument();
  });

  it("allows a student to submit after the duplicate API reports NLP unavailable", async () => {
    const fetchMock = vi.fn().mockImplementation((url: string, init?: RequestInit) => {
      if (url.includes("/auth/login")) {
        return respond({ access_token: "synthetic-token", token_type: "bearer", expires_in: 3600, user: student });
      }
      if (url.includes("/locations?")) return respond({
        items: [{ id: 2, building: "Sample Building", room: "Room 101" }], page: 1, page_size: 100, total: 1, total_pages: 1,
      });
      if (url.includes("duplicate-check")) return respond({
        available: false,
        detection_log_id: null,
        message: "Duplicate checking is unavailable; report submission remains available.",
        candidates: [],
      });
      if (url === "/api/v1/reports" && init?.method === "POST") return respond(report, 201);
      if (url.includes("/reports/12/history")) return respond({ items: [{
        id: 1, report_id: 12, previous_status: null, status: "pending", timestamp: report.created_at,
      }] });
      if (url.includes("/reports/12")) return respond(report);
      if (url.includes("/reports/groups")) return respond({ items: [], page: 1, page_size: 10, total: 0, total_reports: 0, total_pages: 0 });
      if (url.includes("/reports?")) return respond(page);
      return respond({ items: [], page: 1, page_size: 100, total: 0, total_pages: 0 });
    });
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes();
    await userEvent.type(screen.getByLabelText(/email address/i), student.email);
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
    await screen.findByRole("heading", { name: "Your dashboard" });
    await userEvent.click(screen.getByRole("link", { name: /new report/i }));

    await userEvent.type(await screen.findByLabelText(/report title/i), "Broken classroom fan");
    await userEvent.type(screen.getByLabelText(/description/i), "The ceiling fan has stopped working.");
    await userEvent.selectOptions(screen.getByLabelText(/location/i), "2");
    await userEvent.selectOptions(screen.getByLabelText(/concern category/i), "appliance");
    await userEvent.click(screen.getByRole("button", { name: /check for similar reports/i }));
    expect(await screen.findByText(/you may continue submitting/i)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /submit report/i }));

    expect(await screen.findByRole("heading", { name: report.title })).toBeInTheDocument();
    const submit = fetchMock.mock.calls.find((call) => call[0] === "/api/v1/reports" && (call[1] as RequestInit)?.method === "POST");
    expect(JSON.parse(String((submit?.[1] as RequestInit).body))).not.toHaveProperty("detection_log_id");
  });

  it("shows only sanitized duplicate suggestions and keeps submission advisory", async () => {
    const fetchMock = vi.fn().mockImplementation((url: string, init?: RequestInit) => {
      if (url.includes("/auth/login")) return respond({ access_token: "synthetic-token", token_type: "bearer", expires_in: 3600, user: student });
      if (url.includes("/locations?")) return respond({ items: [{ id: 2, building: "Sample Building", room: "Room 101" }], page: 1, page_size: 100, total: 1, total_pages: 1 });
      if (url.includes("duplicate-check")) return respond({ available: true, detection_log_id: 88, message: "Duplicate suggestions are advisory; report submission remains available.", candidates: [{ report_id: 31, title: "Potentially similar report", status: "pending", similarity: 0.87 }] });
      if (url === "/api/v1/reports" && init?.method === "POST") return respond(report, 201);
      if (url.includes("/reports/12/history")) return respond({ items: [{ id: 1, report_id: 12, previous_status: null, status: "pending", timestamp: report.created_at }] });
      if (url.includes("/reports/12")) return respond(report);
      if (url.includes("/reports?")) return respond(page);
      return respond({ items: [], page: 1, page_size: 100, total: 0, total_pages: 0 });
    });
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes();
    await userEvent.type(screen.getByLabelText(/email address/i), student.email);
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
    await screen.findByRole("heading", { name: "Your dashboard" });
    await userEvent.click(screen.getByRole("link", { name: /new report/i }));
    await userEvent.type(await screen.findByLabelText(/report title/i), report.title);
    await userEvent.type(screen.getByLabelText(/description/i), report.description);
    await userEvent.selectOptions(screen.getByLabelText(/location/i), "2");
    await userEvent.selectOptions(screen.getByLabelText(/concern category/i), "appliance");
    await userEvent.click(screen.getByRole("button", { name: /check for similar reports/i }));

    expect(await screen.findByText("Potentially similar report")).toBeInTheDocument();
    expect(screen.getByText("Similarity: 87%")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Potentially similar report" })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /submit report/i }));

    const submit = fetchMock.mock.calls.find((call) => call[0] === "/api/v1/reports" && (call[1] as RequestInit)?.method === "POST");
    expect(JSON.parse(String((submit?.[1] as RequestInit).body))).toMatchObject({ detection_log_id: 88 });
  });

  it("renders markup-like report content as inert text", async () => {
    const markupTitle = '<img src=x onerror="alert(1)">';
    const markupDescription = "<script>window.reportLinkXss = true</script>";
    const hostileReport = { ...report, title: markupTitle, description: markupDescription };
    vi.stubGlobal("fetch", vi.fn().mockImplementation((url: string) => {
      if (url.includes("/reports/12/history")) return respond({ items: [] });
      if (url.includes("/reports/12")) return respond(hostileReport);
      return respond(page);
    }));
    const view = render(
      <MemoryRouter initialEntries={["/reports/12"]}>
        <AuthProvider>
          <Routes><Route path="/reports/:id" element={<ReportDetailsPage />} /></Routes>
        </AuthProvider>
      </MemoryRouter>,
    );

    expect(await screen.findByText(markupTitle)).toBeInTheDocument();
    expect(screen.getByText(markupDescription)).toBeInTheDocument();
    expect(view.container.querySelector("img, script")).toBeNull();
  });
});

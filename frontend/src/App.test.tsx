import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AppRoutes } from "./App";
import { AuthProvider } from "./auth/AuthProvider";

const student = { id: 5, name: "Synthetic Student", email: "student@example.test", role: "student" as const };
const report = {
  id: 12,
  user_id: 5,
  location_id: 2,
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

  it("refuses administrator login in the student workspace", async () => {
    const fetchMock = vi.fn().mockResolvedValue(respond({
      access_token: "admin-token",
      token_type: "bearer",
      expires_in: 3600,
      user: { ...student, role: "admin" },
    }));
    vi.stubGlobal("fetch", fetchMock);
    renderRoutes();
    await userEvent.type(screen.getByLabelText(/email address/i), "admin@example.test");
    await userEvent.type(screen.getByLabelText(/password/i), "synthetic-password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByText(/student accounts/i)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(screen.queryByText(/dashboard/i)).not.toBeInTheDocument();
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
    await userEvent.click(screen.getByRole("button", { name: /check for similar reports/i }));

    expect(await screen.findByText("Potentially similar report")).toBeInTheDocument();
    expect(screen.getByText("Similarity: 87%")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Potentially similar report" })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /submit report/i }));

    const submit = fetchMock.mock.calls.find((call) => call[0] === "/api/v1/reports" && (call[1] as RequestInit)?.method === "POST");
    expect(JSON.parse(String((submit?.[1] as RequestInit).body))).toMatchObject({ detection_log_id: 88 });
  });
});

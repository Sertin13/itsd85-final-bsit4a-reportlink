import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AuthContext } from "../auth/AuthContext";
import { ReportFormPage } from "./ReportFormPage";

const student = { id: 5, name: "Synthetic Student", email: "student@example.test", role: "student" as const };

describe("report editing permission state", () => {
  it("does not render an edit form for a resolved report", async () => {
    vi.stubGlobal("fetch", vi.fn().mockImplementation((url: string) => {
      if (url.includes("/locations?")) return Promise.resolve(new Response(JSON.stringify({ items: [], page: 1, page_size: 100, total: 0, total_pages: 0 }), { status: 200 }));
      if (url.includes("/reports/12")) return Promise.resolve(new Response(JSON.stringify({
        id: 12, user_id: 5, location_id: 2, category: "facility", title: "Resolved issue", description: "A resolved synthetic report.",
        status: "resolved", created_at: "2026-12-01T12:00:00Z", updated_at: "2026-12-01T12:00:00Z",
      }), { status: 200 }));
      throw new Error("Unexpected request");
    }));
    const auth = {
      user: student,
      token: "synthetic-token",
      sessionExpired: false,
      login: async () => student,
      logout: vi.fn(),
      clearSessionMessage: vi.fn(),
    };
    render(
      <MemoryRouter initialEntries={["/reports/12/edit"]}>
        <AuthContext.Provider value={auth}>
          <Routes><Route path="/reports/:id/edit" element={<ReportFormPage mode="edit" />} /><Route path="/reports/:id" element={<p>Updated report view</p>} /></Routes>
        </AuthContext.Provider>
      </MemoryRouter>,
    );

    expect((await screen.findAllByText(/only your own pending reports can be edited/i)).length).toBeGreaterThan(0);
    expect(screen.queryByLabelText("Report title")).not.toBeInTheDocument();
    expect(screen.getByRole("link", { name: /back to report/i })).toBeInTheDocument();
  });

  it("submits edits for the current student's pending report", async () => {
    const currentReport = {
      id: 12, user_id: 5, location_id: 2, category: "facility", title: "Pending issue", description: "A pending synthetic report.",
      status: "pending", created_at: "2026-12-01T12:00:00Z", updated_at: "2026-12-01T12:00:00Z",
    };
    const fetchMock = vi.fn().mockImplementation((url: string, init?: RequestInit) => {
      if (url.includes("/locations?")) return Promise.resolve(new Response(JSON.stringify({ items: [{ id: 2, building: "Sample Building", room: "Room 101" }], page: 1, page_size: 100, total: 1, total_pages: 1 }), { status: 200 }));
      if (url.includes("/reports/12") && init?.method === "PATCH") return Promise.resolve(new Response(JSON.stringify({ ...currentReport, title: "Updated pending issue" }), { status: 200 }));
      if (url.includes("/reports/12")) return Promise.resolve(new Response(JSON.stringify(currentReport), { status: 200 }));
      throw new Error("Unexpected request");
    });
    vi.stubGlobal("fetch", fetchMock);
    const auth = {
      user: student,
      token: "synthetic-token",
      sessionExpired: false,
      login: async () => student,
      logout: vi.fn(),
      clearSessionMessage: vi.fn(),
    };
    render(
      <MemoryRouter initialEntries={["/reports/12/edit"]}>
        <AuthContext.Provider value={auth}>
          <Routes><Route path="/reports/:id/edit" element={<ReportFormPage mode="edit" />} /><Route path="/reports/:id" element={<p>Updated report view</p>} /></Routes>
        </AuthContext.Provider>
      </MemoryRouter>,
    );
    const title = await screen.findByLabelText("Report title");
    await userEvent.clear(title);
    await userEvent.type(title, "Updated pending issue");
    await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

    await waitFor(() => {
      const update = fetchMock.mock.calls.find((call) => call[0].includes("/reports/12") && (call[1] as RequestInit)?.method === "PATCH");
      expect(update).toBeDefined();
      expect(JSON.parse(String((update?.[1] as RequestInit).body))).toMatchObject({ title: "Updated pending issue", location_id: 2 });
      expect(JSON.parse(String((update?.[1] as RequestInit).body)).category).toBe("facility");
    });
    expect(await screen.findByText("Updated report view")).toBeInTheDocument();
  });
});

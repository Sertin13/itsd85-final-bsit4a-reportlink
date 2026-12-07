import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiRequest, checkDuplicates, createReport, listReports, resolveApiOrigin } from "./api";

const json = (payload: unknown, status = 200) =>
  new Response(JSON.stringify(payload), {
    status,
    headers: { "Content-Type": "application/json" },
  });

describe("API client", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("sends bearer tokens without persisting credentials or sending cookies", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json({ id: 4 }));
    vi.stubGlobal("fetch", fetchMock);

    await apiRequest("/api/v1/auth/me", { token: "session-token" });

    expect(fetchMock).toHaveBeenCalledWith("/api/v1/auth/me", expect.any(Object));
    const options = fetchMock.mock.calls[0]?.[1] as RequestInit;
    expect(options.credentials).toBe("omit");
    expect(options.cache).toBe("no-store");
    expect(new Headers(options.headers).get("Authorization")).toBe("Bearer session-token");
  });

  it("normalizes validation and authorization failures without exposing response bodies", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        json({ error: { code: "FORBIDDEN", message: "You are not allowed.", details: [] } }, 403),
      ),
    );

    await expect(apiRequest("/api/v1/reports", { token: "x" })).rejects.toMatchObject({
      name: "ApiError",
      status: 403,
      message: "You are not allowed.",
    } satisfies Partial<ApiError>);
  });

  it("builds API query parameters using contract field names", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json({ items: [], total: 0, page: 1, page_size: 20 }));
    vi.stubGlobal("fetch", fetchMock);

    await listReports({ search: "fan issue", status: "pending", page: 2, page_size: 10 });

    expect(fetchMock.mock.calls[0]?.[0]).toBe(
      "/api/v1/reports?page=2&page_size=10&search=fan+issue&status=pending&sort_by=created_at&sort_order=desc",
    );
  });

  it("omits a detection log association when duplicate checking is unavailable", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json({ id: 6 }));
    vi.stubGlobal("fetch", fetchMock);

    await createReport({ title: "Broken fan", description: "The classroom fan stopped working.", location_id: 2 }, undefined);

    expect(fetchMock.mock.calls[0]?.[0]).toBe("/api/v1/reports");
    expect(JSON.parse(String(fetchMock.mock.calls[0]?.[1]?.body))).toEqual({
      title: "Broken fan",
      description: "The classroom fan stopped working.",
      location_id: 2,
    });
  });

  it("accepts only a public HTTP or HTTPS API origin", () => {
    expect(resolveApiOrigin("https://api.example.test/")).toBe("https://api.example.test");
    expect(resolveApiOrigin("")).toBe("");
    expect(resolveApiOrigin("http://127.0.0.1:8000")).toBe("http://127.0.0.1:8000");
    expect(() => resolveApiOrigin("https://user:password@api.example.test")).toThrow(/without credentials/i);
    expect(() => resolveApiOrigin("https://api.example.test/api")).toThrow(/without credentials or a path/i);
    expect(() => resolveApiOrigin("http://api.example.test")).toThrow(/HTTPS/i);
    expect(() => resolveApiOrigin("http://127.0.0.1:8000", true)).toThrow(/HTTPS/i);
  });

  it("turns malformed successful duplicate responses into an advisory fallback", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json({ available: true, candidates: [{ report_id: 1, title: "x", status: "pending", similarity: 4 }] })));

    await expect(checkDuplicates({ title: "Broken fan", description: "The classroom fan stopped working.", location_id: 1 }))
      .resolves.toMatchObject({ available: false, detection_log_id: null, candidates: [] });
  });
});

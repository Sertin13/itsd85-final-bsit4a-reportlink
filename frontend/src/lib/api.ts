export type User = { id: number; name: string; email: string; role: "student" | "admin" };
export type LoginResult = { access_token: string; token_type: "bearer"; expires_in: number; user: User };
export type Location = { id: number; building: string; room: string; created_at: string; updated_at: string };
export type LocationPage = { items: Location[]; page: number; page_size: number; total: number; total_pages: number };
export type LocationQuery = {
  page?: number; page_size?: number; search?: string;
  sort_by?: "building" | "room" | "created_at" | "updated_at"; sort_order?: "asc" | "desc";
};
export type DetectionLog = {
  id: number; user_id: number; report_id: number | null; input_reference: string;
  output: Record<string, unknown>[]; score: number | null; version: string;
  threshold: number; outcome: string; processing_ms: number | null; timestamp: string;
};
export type DetectionLogQuery = {
  page?: number; page_size?: number; user_id?: number | ""; report_id?: number | "";
  outcome?: string; date_from?: string; date_to?: string;
};
export type DetectionLogPage = { items: DetectionLog[]; page: number; page_size: number; total: number };
export type ReportStatus = "pending" | "in_progress" | "resolved";
export const REPORT_CATEGORIES = ["appliance", "electrical", "plumbing", "furniture", "facility", "connectivity", "sanitation", "others"] as const;
export type ReportCategory = typeof REPORT_CATEGORIES[number];
export type ReportCategoryFilter = ReportCategory | "uncategorized";
export const REPORT_CATEGORY_LABELS: Record<ReportCategoryFilter, string> = {
  appliance: "Appliance", electrical: "Electrical", plumbing: "Plumbing", furniture: "Furniture",
  facility: "Facility", connectivity: "Connectivity", sanitation: "Sanitation", others: "Other", uncategorized: "Uncategorized",
};
export type Report = {
  id: number;
  user_id: number;
  location_id: number;
  category: ReportCategoryFilter;
  title: string;
  description: string;
  status: ReportStatus;
  created_at: string;
  updated_at: string;
};
export type ReportPage = {
  items: Report[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
};
export type ReportLocationGroup = {
  location_id: number; building: string; room: string; report_count: number;
  categories: { category: ReportCategoryFilter; report_count: number }[];
};
export type ReportLocationGroupPage = {
  items: ReportLocationGroup[]; page: number; page_size: number; total: number; total_reports: number; total_pages: number;
};
export type AdminGroupedReport = {
  id: number; user_id: number; reporter_name: string; location_id: number; category: ReportCategoryFilter;
  title: string; status: ReportStatus; created_at: string; updated_at: string;
};
export type AdminGroupedReportPage = { items: AdminGroupedReport[]; page: number; page_size: number; total: number; total_pages: number };
export type HistoryItem = {
  id: number;
  report_id: number;
  previous_status: ReportStatus | null;
  status: ReportStatus;
  timestamp: string;
};
export type DuplicateResult = {
  available: boolean;
  detection_log_id: number | null;
  message: string;
  candidates: { report_id: number; title: string; status: ReportStatus; similarity: number }[];
};

export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    readonly details: { field: string; message: string }[] = [],
  ) {
    super(message);
    this.name = "ApiError";
  }
}

let unauthorizedHandler: (() => void) | undefined;

export function setUnauthorizedHandler(handler: (() => void) | undefined) {
  unauthorizedHandler = handler;
}

export function resolveApiOrigin(value: string, production = false) {
  const configured = value.trim();
  if (!configured) return "";
  let url: URL;
  try { url = new URL(configured); } catch { throw new Error("VITE_API_BASE_URL must be an HTTP or HTTPS API origin."); }
  if (!(url.protocol === "http:" || url.protocol === "https:") || url.username || url.password ||
      url.pathname !== "/" || url.search || url.hash) {
    throw new Error("VITE_API_BASE_URL must be an HTTP or HTTPS API origin without credentials or a path.");
  }
  const loopbackHosts = ["localhost", "127.0.0.1", "[::1]"];
  if (url.protocol === "http:" && (production || !loopbackHosts.includes(url.hostname))) {
    throw new Error("Use HTTPS for remote APIs and all production builds.");
  }
  return url.origin;
}

const apiBase = resolveApiOrigin(import.meta.env.VITE_API_BASE_URL ?? "", import.meta.env.PROD);

export async function apiRequest<T>(
  path: string,
  options: RequestInit & { token?: string } = {},
): Promise<T> {
  const { token, headers: suppliedHeaders, ...init } = options;
  const headers = new Headers(suppliedHeaders);
  headers.set("Accept", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");

  let response: Response;
  try {
    response = await fetch(`${apiBase}${path}`, {
      ...init,
      headers,
      credentials: "omit",
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, "The service could not be reached. Check your connection and try again.");
  }

  const body: unknown = await response.json().catch(() => undefined);
  if (!response.ok) {
    const envelope = body && typeof body === "object" ? (body as Record<string, unknown>) : {};
    const error = envelope.error && typeof envelope.error === "object"
      ? (envelope.error as Record<string, unknown>)
      : {};
    const details = Array.isArray(error.details)
      ? error.details.filter(
          (item): item is { field: string; message: string } =>
            !!item && typeof item === "object" &&
            typeof (item as Record<string, unknown>).field === "string" &&
            typeof (item as Record<string, unknown>).message === "string",
        )
      : [];
    const message = typeof error.message === "string" ? error.message : "The request could not be completed.";
    if (response.status === 401 && token) unauthorizedHandler?.();
    throw new ApiError(response.status, message, details);
  }
  if (response.status === 204) return undefined as T;
  return body as T;
}

export function login(email: string, password: string) {
  return apiRequest<LoginResult>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function getMe(token: string) {
  return apiRequest<User>("/api/v1/auth/me", { token });
}

export type ReportQuery = {
  page?: number;
  page_size?: number;
  search?: string;
  status?: ReportStatus | "";
  location_id?: number | "";
  category?: ReportCategoryFilter | "";
  sort_by?: "created_at" | "updated_at" | "title" | "status";
  sort_order?: "asc" | "desc";
};

export function listReports(query: ReportQuery = {}, token?: string) {
  const params = new URLSearchParams();
  params.set("page", String(query.page ?? 1));
  params.set("page_size", String(query.page_size ?? 20));
  if (query.search?.trim()) params.set("search", query.search.trim());
  if (query.status) params.set("status", query.status);
  if (query.location_id) params.set("location_id", String(query.location_id));
  if (query.category) params.set("category", query.category);
  params.set("sort_by", query.sort_by ?? "created_at");
  params.set("sort_order", query.sort_order ?? "desc");
  return apiRequest<ReportPage>(`/api/v1/reports?${params.toString()}`, { token });
}

export function listReportGroups(query: { page?: number; page_size?: number; search?: string; status?: ReportStatus | ""; category?: ReportCategoryFilter | ""; location_id?: number | "" } = {}, token?: string) {
  const params = new URLSearchParams();
  params.set("page", String(query.page ?? 1));
  params.set("page_size", String(query.page_size ?? 10));
  if (query.search?.trim()) params.set("search", query.search.trim());
  if (query.status) params.set("status", query.status);
  if (query.category) params.set("category", query.category);
  if (query.location_id) params.set("location_id", String(query.location_id));
  return apiRequest<ReportLocationGroupPage>(`/api/v1/reports/groups?${params}`, { token });
}

export function listLocationCategoryReports(locationId: number, category: ReportCategoryFilter, query: { page?: number; page_size?: number; search?: string; status?: ReportStatus | ""; sort_by?: "created_at" | "updated_at" | "title" | "status"; sort_order?: "asc" | "desc" } = {}, token?: string) {
  const params = new URLSearchParams();
  params.set("page", String(query.page ?? 1));
  params.set("page_size", String(query.page_size ?? 10));
  if (query.search?.trim()) params.set("search", query.search.trim());
  if (query.status) params.set("status", query.status);
  params.set("sort_by", query.sort_by ?? "created_at");
  params.set("sort_order", query.sort_order ?? "desc");
  return apiRequest<AdminGroupedReportPage>(`/api/v1/reports/groups/${locationId}/categories/${category}?${params}`, { token });
}

export function listLocations(
  token?: string,
  query: LocationQuery = { page: 1, page_size: 100, sort_by: "building", sort_order: "asc" },
) {
  const params = new URLSearchParams();
  params.set("page", String(query.page ?? 1));
  params.set("page_size", String(query.page_size ?? 20));
  if (query.search?.trim()) params.set("search", query.search.trim());
  params.set("sort_by", query.sort_by ?? "building");
  params.set("sort_order", query.sort_order ?? "asc");
  return apiRequest<LocationPage>(`/api/v1/locations?${params.toString()}`, { token });
}

export function createLocation(input: { building: string; room: string }, token?: string) {
  return apiRequest<Location>("/api/v1/locations", { method: "POST", token, body: JSON.stringify(input) });
}

export function getLocation(id: number, token?: string) {
  return apiRequest<Location>(`/api/v1/locations/${id}`, { token });
}

export function updateLocation(id: number, input: { building?: string; room?: string }, token?: string) {
  return apiRequest<Location>(`/api/v1/locations/${id}`, { method: "PATCH", token, body: JSON.stringify(input) });
}

export function deleteLocation(id: number, token?: string) {
  return apiRequest<void>(`/api/v1/locations/${id}`, { method: "DELETE", token });
}

export function changeReportStatus(id: number, status: ReportStatus, token?: string) {
  return apiRequest<Report>(`/api/v1/reports/${id}/status`, {
    method: "PATCH", token, body: JSON.stringify({ status }),
  });
}

export function listDetectionLogs(token?: string, query: DetectionLogQuery = {}) {
  const params = new URLSearchParams();
  params.set("page", String(query.page ?? 1));
  params.set("page_size", String(query.page_size ?? 20));
  if (query.user_id) params.set("user_id", String(query.user_id));
  if (query.outcome?.trim()) params.set("outcome", query.outcome.trim());
  if (query.report_id) params.set("report_id", String(query.report_id));
  if (query.date_from) params.set("date_from", query.date_from);
  if (query.date_to) params.set("date_to", query.date_to);
  return apiRequest<DetectionLogPage>(`/api/v1/detection-logs?${params.toString()}`, { token });
}

export function getReport(id: string, token?: string) {
  return apiRequest<Report>(`/api/v1/reports/${encodeURIComponent(id)}`, { token });
}

export function getHistory(id: string, token?: string) {
  return apiRequest<{ items: HistoryItem[] }>(`/api/v1/reports/${encodeURIComponent(id)}/history`, { token });
}

export async function checkDuplicates(
  input: { title: string; description: string; location_id: number },
  token?: string,
) {
  const result = await apiRequest<unknown>("/api/v1/reports/duplicate-check", {
    method: "POST",
    token,
    body: JSON.stringify(input),
  });
  if (!result || typeof result !== "object") return unavailableDuplicates();
  const value = result as Record<string, unknown>;
  const candidates = value.candidates;
  if (typeof value.available !== "boolean" ||
      !(value.detection_log_id === null || (Number.isInteger(value.detection_log_id) && Number(value.detection_log_id) > 0)) ||
      typeof value.message !== "string" || !Array.isArray(candidates) || candidates.length > 5 ||
      !candidates.every((candidate) => {
        if (!candidate || typeof candidate !== "object") return false;
        const item = candidate as Record<string, unknown>;
        return Number.isInteger(item.report_id) && Number(item.report_id) > 0 &&
          typeof item.title === "string" &&
          ["pending", "in_progress", "resolved"].includes(String(item.status)) &&
          typeof item.similarity === "number" && Number.isFinite(item.similarity) &&
          item.similarity >= 0 && item.similarity <= 1;
      })) return unavailableDuplicates();
  return value as unknown as DuplicateResult;
}

function unavailableDuplicates(): DuplicateResult {
  return {
    available: false,
    detection_log_id: null,
    message: "Duplicate checking is unavailable; report submission remains available.",
    candidates: [],
  };
}

export function createReport(
  input: { title: string; description: string; location_id: number; category: ReportCategory },
  token?: string,
  detectionLogId?: number | null,
) {
  return apiRequest<Report>("/api/v1/reports", {
    method: "POST",
    token,
    body: JSON.stringify({ ...input, ...(detectionLogId ? { detection_log_id: detectionLogId } : {}) }),
  });
}

export function updateReport(
  id: string,
  input: { title: string; description: string; location_id: number; category?: ReportCategory },
  token?: string,
) {
  return apiRequest<Report>(`/api/v1/reports/${encodeURIComponent(id)}`, {
    method: "PATCH",
    token,
    body: JSON.stringify(input),
  });
}

export function userMessage(error: unknown) {
  if (error instanceof Error && !("status" in error)) return error.message;
  const status = error && typeof error === "object" && "status" in error ? Number(error.status) : 0;
  if (status === 400) return "Check the highlighted fields and try again.";
  if (status === 401) return "Your sign-in details could not be verified.";
  if (status === 403) return "You do not have permission to do that.";
  if (status === 404) return "This report could not be found or you cannot view it.";
  if (status === 409) return "This report is no longer editable. Refresh its current status.";
  if (status === 422) return "The requested change does not match the current report rules.";
  if (status === 429) return "Too many sign-in attempts. Wait a moment and try again.";
  if (status === 503) return "The service is temporarily unavailable. Try again shortly.";
  if (status === 0) return "The service could not be reached. Check your connection and try again.";
  return "The request could not be completed. Please try again.";
}

export function errorFields(error: unknown): Record<string, string> {
  if (!error || typeof error !== "object" || !("details" in error) || !Array.isArray(error.details)) return {};
  return Object.fromEntries(error.details.map((item: { field?: string; message?: string }) => {
    const field = item.field?.split(".").at(-1) ?? "";
    return [field, item.message ?? "Invalid value."];
  }));
}

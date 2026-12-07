export type ReportInput = { title: string; description: string; location_id: number | "" };
export type ValidationErrors = Partial<Record<keyof ReportInput, string>>;

export function validateReport(input: ReportInput): ValidationErrors {
  const title = input.title.trim();
  const description = input.description.trim();
  const errors: ValidationErrors = {};
  if (title.length < 5 || title.length > 150) errors.title = "Use 5 to 150 characters.";
  if (description.length < 10 || description.length > 2000) {
    errors.description = "Use 10 to 2,000 characters.";
  }
  if (!input.location_id || Number(input.location_id) <= 0) errors.location_id = "Choose a location.";
  return errors;
}

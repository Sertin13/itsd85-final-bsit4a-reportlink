import { FormEvent, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { Alert, Loading } from "../components/Feedback";
import { errorFields, userMessage } from "../components/errorMessages";
import {
  ApiError,
  checkDuplicates,
  createReport,
  getReport,
  listLocations,
  updateReport,
  type DuplicateResult,
  type Location,
  REPORT_CATEGORIES,
  REPORT_CATEGORY_LABELS,
  type ReportCategory,
  type Report,
} from "../lib/api";
import { validateReport, type ReportInput, type ValidationErrors } from "../lib/validation";

type Props = { mode: "create" | "edit" };

export function ReportFormPage({ mode }: Props) {
  const { id = "" } = useParams();
  const isEdit = mode === "edit";
  const { token, user } = useAuth();
  const isAdmin = user?.role === "admin";
  const reportPath = isAdmin ? "/admin/reports" : "/reports";
  const navigate = useNavigate();
  const [locations, setLocations] = useState<Location[]>([]);
  const [report, setReport] = useState<Report | null>(null);
  const [loading, setLoading] = useState(true);
  const [input, setInput] = useState<ReportInput>({ title: "", description: "", location_id: "", category: "" });
  const [errors, setErrors] = useState<ValidationErrors>({});
  const [serverError, setServerError] = useState("");
  const [duplicate, setDuplicate] = useState<DuplicateResult | null>(null);
  const [duplicateError, setDuplicateError] = useState("");
  const [checking, setChecking] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const locationsResult = await listLocations(token ?? undefined);
        if (!active) return;
        setLocations(locationsResult.items);
        if (isEdit) {
          const current = await getReport(id, token ?? undefined);
          if (!active) return;
          setReport(current);
          setInput({ title: current.title, description: current.description, location_id: current.location_id, category: current.category });
          if (!isAdmin && (current.user_id !== user?.id || current.status !== "pending")) {
            setServerError("Only your own pending reports can be edited.");
          }
        }
      } catch (cause) {
        if (active) setServerError(userMessage(cause));
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => { active = false; };
  }, [id, isAdmin, isEdit, token, user?.id]);

  function change<K extends keyof ReportInput>(key: K, value: ReportInput[K]) {
    setInput((current) => ({ ...current, [key]: value }));
    setErrors((current) => ({ ...current, [key]: undefined }));
    setDuplicate(null);
    setDuplicateError("");
  }

  function validate() {
    const next = validateReport(input, isEdit);
    setErrors(next);
    return Object.keys(next).length === 0;
  }

  async function runDuplicateCheck() {
    if (!validate()) return;
    setChecking(true);
    setDuplicate(null);
    setDuplicateError("");
    try {
      const result = await checkDuplicates({
        title: input.title.trim(),
        description: input.description.trim(),
        location_id: Number(input.location_id),
      }, token ?? undefined);
      setDuplicate(result);
      if (!result.available) setDuplicateError("Duplicate checking is unavailable. You may continue submitting your report.");
      else if (!result.candidates.length) setDuplicateError("No similar reports were found. You may submit your report.");
    } catch (cause) {
      if (cause instanceof ApiError && (cause.status === 0 || cause.status === 503 || cause.status >= 500)) {
        setDuplicate({ available: false, detection_log_id: null, message: "Duplicate checking is unavailable.", candidates: [] });
        setDuplicateError("Duplicate checking is unavailable. You may continue submitting your report.");
      } else {
        setServerError(userMessage(cause));
      }
    } finally {
      setChecking(false);
    }
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setServerError("");
    if (!validate()) return;
    if (!isEdit && !duplicate) {
      setDuplicateError("Check for similar reports before submitting. You can continue if duplicate checking is unavailable.");
      return;
    }
    setSaving(true);
    const body = {
      title: input.title.trim(),
      description: input.description.trim(),
      location_id: Number(input.location_id),
    };
    const editableBody = { ...body, ...(input.category !== "uncategorized" ? { category: input.category as ReportCategory } : {}) };
    const createBody = { ...body, category: input.category as ReportCategory };
    try {
      const saved = isEdit
        ? await updateReport(id, editableBody, token ?? undefined)
        : await createReport(createBody, token ?? undefined, duplicate?.detection_log_id);
      navigate(`${reportPath}/${saved.id}`, { replace: true, state: { saved: !isEdit } });
    } catch (cause) {
      if (!isEdit && duplicate?.detection_log_id && cause instanceof ApiError && cause.status === 409) {
        try {
          const saved = await createReport(createBody, token ?? undefined);
          navigate(`/reports/${saved.id}`, { replace: true, state: { saved: true, logUnassociated: true } });
          return;
        } catch (retryCause) {
          setServerError(userMessage(retryCause));
        }
      } else {
        setServerError(userMessage(cause));
        const fields = errorFields(cause);
        setErrors((current) => ({ ...current, ...fields }));
      }
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <Loading label={isEdit ? "Loading report" : "Loading locations"} />;
  if (isEdit && !report) return <div className="space-y-4"><Alert>{serverError || "Report not found."}</Alert><Link to="/reports" className="font-semibold text-reportlink-primary underline">Back to reports</Link></div>;
  if (isEdit && report && !isAdmin && (report.user_id !== user?.id || report.status !== "pending")) {
    return <div className="space-y-4"><Alert>Only your own pending reports can be edited.</Alert><Link to={`/reports/${id}`} className="font-semibold text-reportlink-primary underline">Back to report</Link></div>;
  }

  return <>
    <div className="mb-6"><Link to={isEdit ? `${reportPath}/${id}` : "/reports"} className="text-sm font-semibold text-reportlink-primary underline">← {isEdit ? "Back to report" : "My reports"}</Link>
      <h1 className="mt-3 text-3xl font-bold">{isEdit ? "Edit report" : "Create report"}</h1>
      <p className="mt-2 text-slate-600">{isEdit ? "You can update your own report while it is pending." : "Tell us what needs attention. Similar reports are suggestions only."}</p></div>
    {serverError && <div className="mb-4"><Alert>{serverError}</Alert></div>}
    {locations.length === 0 && <div className="mb-4"><Alert>No campus locations are available yet. Please try again later.</Alert></div>}
    <form onSubmit={submit} noValidate className="max-w-3xl space-y-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
      <div>
        <label htmlFor="report-title" className="mb-1 block text-sm font-semibold">Report title</label>
        <input id="report-title" value={input.title} maxLength={150} aria-invalid={Boolean(errors.title)} aria-describedby={errors.title ? "title-error" : undefined} onChange={(event) => change("title", event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-3 focus:border-reportlink-primary focus:outline-none focus:ring-2 focus:ring-emerald-100" />
        {errors.title && <p id="title-error" className="mt-1 text-sm text-red-700">{errors.title}</p>}
      </div>
      <div>
        <label htmlFor="report-location" className="mb-1 block text-sm font-semibold">Location</label>
        <select id="report-location" value={input.location_id} aria-invalid={Boolean(errors.location_id)} aria-describedby={errors.location_id ? "location-error" : undefined} onChange={(event) => change("location_id", event.target.value ? Number(event.target.value) : "")} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-3 focus:border-reportlink-primary focus:outline-none focus:ring-2 focus:ring-emerald-100">
          <option value="">Choose a campus location</option>{locations.map((location) => <option key={location.id} value={location.id}>{location.building} · {location.room}</option>)}
        </select>
        {errors.location_id && <p id="location-error" className="mt-1 text-sm text-red-700">{errors.location_id}</p>}
      </div>
      <div>
        <label htmlFor="report-category" className="mb-1 block text-sm font-semibold">Concern category</label>
        <select id="report-category" value={input.category} aria-invalid={Boolean(errors.category)} aria-describedby={errors.category ? "category-error" : undefined} onChange={(event) => change("category", event.target.value as ReportInput["category"])} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-3 focus:border-reportlink-primary focus:outline-none focus:ring-2 focus:ring-emerald-100">
          <option value="">Choose a category</option>{input.category === "uncategorized" && <option value="uncategorized">Uncategorized (legacy)</option>}{REPORT_CATEGORIES.map((category) => <option key={category} value={category}>{REPORT_CATEGORY_LABELS[category]}</option>)}
        </select>
        {errors.category && <p id="category-error" className="mt-1 text-sm text-red-700">{errors.category}</p>}
      </div>
      <div>
        <label htmlFor="report-description" className="mb-1 block text-sm font-semibold">Description</label>
        <textarea id="report-description" value={input.description} maxLength={2000} rows={6} aria-invalid={Boolean(errors.description)} aria-describedby={errors.description ? "description-error" : undefined} onChange={(event) => change("description", event.target.value)} className="w-full resize-y rounded-lg border border-slate-300 px-3 py-3 focus:border-reportlink-primary focus:outline-none focus:ring-2 focus:ring-emerald-100" />
        <div className="mt-1 flex justify-between gap-3"><span id="description-error" className="text-sm text-red-700">{errors.description}</span><span className="text-xs text-slate-500">{input.description.length}/2,000</span></div>
      </div>
      {!isEdit && <section aria-label="Duplicate check" className="rounded-xl border border-slate-200 bg-slate-50 p-4">
        <div className="flex flex-wrap items-center justify-between gap-3"><div><h2 className="font-semibold">Check for similar reports</h2><p className="mt-1 text-sm text-slate-600">Suggestions are automated and do not prevent you from submitting.</p></div>
          <button type="button" disabled={checking || !locations.length} onClick={() => void runDuplicateCheck()} className="rounded-lg border border-reportlink-primary px-4 py-2 font-semibold text-reportlink-primary hover:bg-emerald-50 disabled:opacity-50">{checking ? "Checking…" : "Check for similar reports"}</button>
        </div>
        {duplicateError && <div className="mt-4"><Alert tone="notice">{duplicateError}</Alert></div>}
        {duplicate?.available && duplicate.candidates.length > 0 && <div className="mt-4 space-y-3" aria-live="polite">
          <Alert tone="notice">Possible matches · review these sanitized suggestions. You can still submit your report.</Alert>
          {duplicate.candidates.map((candidate, index) => <article key={`${candidate.report_id}-${index}`} className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="flex flex-wrap items-center justify-between gap-2"><h3 className="font-semibold">{candidate.title}</h3><StatusText status={candidate.status} /></div>
            <p className="mt-2 text-sm text-slate-600">Similarity: {(candidate.similarity * 100).toFixed(0)}%</p>
          </article>)}
        </div>}
      </section>}
      {serverError && <Alert>{serverError}</Alert>}
      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <Link to={isEdit ? `${reportPath}/${id}` : "/reports"} className="rounded-lg border border-slate-300 px-4 py-3 text-center font-semibold hover:bg-slate-50">Cancel</Link>
        <button type="submit" disabled={saving || checking || (!isEdit && !duplicate)} className="rounded-lg bg-reportlink-primary px-5 py-3 font-semibold text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50">{saving ? "Saving…" : isEdit ? "Save changes" : "Submit report"}</button>
      </div>
    </form>
  </>;
}

function StatusText({ status }: { status: string }) {
  const label = status === "in_progress" ? "In progress" : status.charAt(0).toUpperCase() + status.slice(1);
  return <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">{label}</span>;
}

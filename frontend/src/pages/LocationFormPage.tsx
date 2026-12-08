import { FormEvent, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { Alert, Loading } from "../components/Feedback";
import { ApiError, createLocation, getLocation, updateLocation } from "../lib/api";
import { userMessage } from "../components/errorMessages";

type Props = { mode: "create" | "edit" };

export function LocationFormPage({ mode }: Props) {
  const { id = "" } = useParams();
  const isEdit = mode === "edit";
  const { token } = useAuth();
  const navigate = useNavigate();
  const [building, setBuilding] = useState("");
  const [room, setRoom] = useState("");
  const [loading, setLoading] = useState(isEdit);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [fieldError, setFieldError] = useState("");

  useEffect(() => {
    if (!isEdit) return;
    let active = true;
    void getLocation(Number(id), token ?? undefined).then((location) => {
      if (active) { setBuilding(location.building); setRoom(location.room); }
    }).catch((cause: unknown) => {
      if (active) setError(userMessage(cause));
    }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id, isEdit, token]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    const cleanBuilding = building.trim();
    const cleanRoom = room.trim();
    if (!cleanBuilding || cleanBuilding.length > 150 || !cleanRoom || cleanRoom.length > 100) {
      setFieldError("Enter a building (1–150 characters) and room (1–100 characters).");
      return;
    }
    setFieldError("");
    setSaving(true);
    try {
      if (isEdit) await updateLocation(Number(id), { building: cleanBuilding, room: cleanRoom }, token ?? undefined);
      else await createLocation({ building: cleanBuilding, room: cleanRoom }, token ?? undefined);
      navigate("/locations", { replace: true });
    } catch (cause) {
      setError(cause instanceof ApiError && cause.status === 409
        ? "A location with this building and room already exists."
        : userMessage(cause));
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <Loading label="Loading location" />;

  return <>
    <div className="mb-6"><Link to="/locations" className="text-sm font-semibold text-reportlink-primary underline">← Campus locations</Link><h1 className="mt-3 text-3xl font-bold">{isEdit ? "Edit location" : "Add location"}</h1><p className="mt-2 text-slate-600">Building and room must form a unique pair.</p></div>
    {error && <div className="mb-4"><Alert>{error}</Alert></div>}
    <form onSubmit={submit} noValidate className="max-w-2xl space-y-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
      <div><label htmlFor="building" className="mb-1 block text-sm font-semibold">Building</label><input id="building" value={building} maxLength={150} aria-invalid={Boolean(fieldError)} onChange={(event) => setBuilding(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-3" /></div>
      <div><label htmlFor="room" className="mb-1 block text-sm font-semibold">Room</label><input id="room" value={room} maxLength={100} aria-invalid={Boolean(fieldError)} onChange={(event) => setRoom(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-3" /></div>
      {fieldError && <p role="alert" className="text-sm text-red-700">{fieldError}</p>}
      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end"><Link to="/locations" className="rounded-lg border border-slate-300 px-4 py-3 text-center font-semibold">Cancel</Link><button disabled={saving} className="rounded-lg bg-reportlink-primary px-5 py-3 font-semibold text-white disabled:opacity-50">{saving ? "Saving…" : isEdit ? "Save changes" : "Add location"}</button></div>
    </form>
  </>;
}

import { useState, type FormEvent } from "react";

import { CATEGORIES, type Category, type EventInput, type EventItem } from "../api/types";
import { CATEGORY_LABEL } from "../lib/categories";
import { toLocalInputValue } from "../lib/format";
import { FormError } from "./AuthCard";

interface EventFormProps {
  /** When given, the form edits this event (seat count is changed via "Add seats" instead). */
  initial?: EventItem;
  onSubmit: (values: EventInput | Omit<EventInput, "seats_available">) => Promise<void>;
  onCancel: () => void;
}

type Values = Record<"event_code" | "name" | "venue" | "category" | "description" | "starts_at" | "ticket_price" | "seats_available", string>;
type Errors = Partial<Record<keyof Values, string>>;

function initialValues(event?: EventItem): Values {
  return {
    event_code: event?.event_code ?? "",
    name: event?.name ?? "",
    venue: event?.venue ?? "",
    category: event?.category ?? "",
    description: event?.description ?? "",
    starts_at: event ? toLocalInputValue(event.starts_at) : "",
    ticket_price: event ? String(event.ticket_price) : "",
    seats_available: event ? String(event.seats_available) : "",
  };
}

function validate(values: Values, isEdit: boolean): Errors {
  const errors: Errors = {};
  if (!values.event_code.trim()) errors.event_code = "Enter an event code.";
  if (!values.name.trim()) errors.name = "Enter a name.";
  if (!values.venue.trim()) errors.venue = "Enter a venue.";
  if (!values.category) errors.category = "Choose a category.";
  if (!values.starts_at) errors.starts_at = "Choose a date and time.";
  else if (new Date(values.starts_at).getTime() <= Date.now()) errors.starts_at = "Choose a time in the future.";
  const price = Number(values.ticket_price);
  if (values.ticket_price.trim() === "" || !Number.isFinite(price) || price < 0) errors.ticket_price = "Enter a price of 0 or more.";
  if (!isEdit) {
    const seats = Number(values.seats_available);
    if (values.seats_available.trim() === "" || !Number.isInteger(seats) || seats < 0) {
      errors.seats_available = "Enter a seat count of 0 or more.";
    }
  }
  return errors;
}

export function EventForm({ initial, onSubmit, onCancel }: EventFormProps) {
  const isEdit = initial !== undefined;
  const [values, setValues] = useState<Values>(() => initialValues(initial));
  const [errors, setErrors] = useState<Errors>({});
  const [serverError, setServerError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const set = (field: keyof Values) => (e: { target: { value: string } }) =>
    setValues((current) => ({ ...current, [field]: e.target.value }));

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const found = validate(values, isEdit);
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    const payload = {
      event_code: values.event_code.trim(),
      name: values.name.trim(),
      venue: values.venue.trim(),
      category: values.category as Category,
      description: values.description.trim() || null,
      starts_at: new Date(values.starts_at).toISOString(),
      ticket_price: Number(values.ticket_price),
      ...(isEdit ? {} : { seats_available: Number(values.seats_available) }),
    };
    setBusy(true);
    setServerError(null);
    try {
      await onSubmit(payload as EventInput);
    } catch (err) {
      setServerError(err instanceof Error ? err.message : "Saving failed.");
      setBusy(false);
    }
  };

  const field = (id: keyof Values, label: string, input: React.ReactNode, className = "") => (
    <div className={className}>
      <label htmlFor={`ev-${id}`} className="field-label">{label}</label>
      {input}
      {errors[id] && <p className="mt-1 text-sm text-danger">{errors[id]}</p>}
    </div>
  );

  return (
    <form onSubmit={submit} noValidate className="grid gap-4 sm:grid-cols-2">
      {field("event_code", "Event code",
        <input id="ev-event_code" className="field-input font-mono uppercase" value={values.event_code} onChange={set("event_code")} />)}
      {field("category", "Category",
        <select id="ev-category" className="field-input" value={values.category} onChange={set("category")}>
          <option value="">Choose…</option>
          {CATEGORIES.map((c) => <option key={c} value={c}>{CATEGORY_LABEL[c]}</option>)}
        </select>)}
      {field("name", "Name",
        <input id="ev-name" className="field-input" value={values.name} onChange={set("name")} />, "sm:col-span-2")}
      {field("venue", "Venue",
        <input id="ev-venue" className="field-input" value={values.venue} onChange={set("venue")} />, "sm:col-span-2")}
      {field("starts_at", "Date and time",
        <input id="ev-starts_at" type="datetime-local" className="field-input" value={values.starts_at} onChange={set("starts_at")} />)}
      {field("ticket_price", "Ticket price (₹)",
        <input id="ev-ticket_price" type="number" min={0} step="0.01" inputMode="decimal" className="field-input" value={values.ticket_price} onChange={set("ticket_price")} />)}
      {!isEdit && field("seats_available", "Seats available",
        <input id="ev-seats_available" type="number" min={0} step={1} inputMode="numeric" className="field-input" value={values.seats_available} onChange={set("seats_available")} />)}
      {field("description", "Description (optional)",
        <textarea id="ev-description" rows={3} className="field-input" value={values.description} onChange={set("description")} />, "sm:col-span-2")}

      <div className="sm:col-span-2"><FormError message={serverError} /></div>
      <div className="flex flex-col-reverse gap-2 sm:col-span-2 sm:flex-row sm:justify-end">
        <button type="button" className="btn btn-quiet" onClick={onCancel}>Discard</button>
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? "Saving…" : isEdit ? "Save changes" : "Create event"}
        </button>
      </div>
    </form>
  );
}

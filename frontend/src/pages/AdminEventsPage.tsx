import { useCallback, useEffect, useState, type FormEvent } from "react";

import { api } from "../api/endpoints";
import type { EventInput, EventItem } from "../api/types";
import { FormError } from "../components/AuthCard";
import { EventForm } from "../components/EventForm";
import { Modal } from "../components/Modal";
import { useToast } from "../components/Toast";
import { CATEGORY_LABEL, CATEGORY_TEXT } from "../lib/categories";
import { formatDateTime, formatPrice } from "../lib/format";

type Dialog =
  | { kind: "create" }
  | { kind: "edit"; event: EventItem }
  | { kind: "seats"; event: EventItem }
  | { kind: "delete"; event: EventItem };

function AddSeatsForm({ event, onDone, onCancel }: { event: EventItem; onDone: (e: EventItem) => void; onCancel: () => void }) {
  const [raw, setRaw] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const seats = Number(raw);
    if (!Number.isInteger(seats) || seats < 1) {
      setError("Enter a whole number of at least 1.");
      return;
    }
    setBusy(true);
    try {
      onDone(await api.addSeats(event.id, seats));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Adding seats failed.");
      setBusy(false);
    }
  };

  return (
    <form onSubmit={submit} noValidate className="space-y-4">
      <p className="text-muted">{event.seats_available} seats are available now.</p>
      <div>
        <label htmlFor="add-seats" className="field-label">Seats to add</label>
        <input id="add-seats" type="number" min={1} step={1} inputMode="numeric" className="field-input"
          value={raw} onChange={(e) => { setRaw(e.target.value); setError(null); }} />
      </div>
      <FormError message={error} />
      <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <button type="button" className="btn btn-quiet" onClick={onCancel}>Discard</button>
        <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? "Adding…" : "Add seats"}</button>
      </div>
    </form>
  );
}

export function AdminEventsPage() {
  const notify = useToast();
  const [events, setEvents] = useState<EventItem[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [dialog, setDialog] = useState<Dialog | null>(null);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const load = useCallback(() => {
    api.listEvents().then(setEvents).catch((err: Error) => setLoadError(err.message));
  }, []);
  useEffect(load, [load]);

  const close = () => { setDialog(null); setDeleteError(null); };

  const replace = (updated: EventItem) =>
    setEvents((current) => current?.map((e) => (e.id === updated.id ? updated : e)) ?? null);

  const create = async (values: EventInput | Omit<EventInput, "seats_available">) => {
    const created = await api.createEvent(values as EventInput);
    notify(`Created ${created.name}.`);
    close();
    load();
  };

  const save = async (event: EventItem, values: Partial<EventInput>) => {
    replace(await api.updateEvent(event.id, values));
    notify(`Saved changes to ${values.name ?? event.name}.`);
    close();
  };

  const remove = async (event: EventItem) => {
    try {
      await api.deleteEvent(event.id);
      setEvents((current) => current?.filter((e) => e.id !== event.id) ?? null);
      notify(`Deleted ${event.name}.`);
      close();
    } catch (err) {
      setDeleteError(err instanceof Error ? err.message : "Deleting failed.");
    }
  };

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-4xl font-semibold sm:text-5xl">Manage events</h1>
          <p className="mt-2 text-muted">Upcoming events, their prices and remaining seats.</p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setDialog({ kind: "create" })}>New event</button>
      </div>

      {loadError && <p role="alert" className="text-danger">{loadError}</p>}
      {events === null && !loadError && <p className="text-muted">Loading events…</p>}
      {events?.length === 0 && <p className="rounded-xl border-2 border-dashed border-line p-8 text-center">No upcoming events. Create the first one.</p>}

      {events && events.length > 0 && (
        <div className="overflow-x-auto rounded-xl bg-ticket shadow-[0_1px_0_var(--color-line)]">
          <table className="w-full min-w-[720px] text-left">
            <thead className="border-b-2 border-line text-sm text-muted">
              <tr>
                <th scope="col" className="px-4 py-3 font-semibold">Event</th>
                <th scope="col" className="px-4 py-3 font-semibold">Starts</th>
                <th scope="col" className="px-4 py-3 text-right font-semibold">Price</th>
                <th scope="col" className="px-4 py-3 text-right font-semibold">Seats left</th>
                <th scope="col" className="px-4 py-3"><span className="sr-only">Actions</span></th>
              </tr>
            </thead>
            <tbody>
              {events.map((event) => (
                <tr key={event.id} className="border-b border-line/70 last:border-0">
                  <td className="px-4 py-3">
                    <p className="font-semibold">{event.name}</p>
                    <p className="text-sm text-muted">
                      <span className="font-mono">{event.event_code}</span>{", "}
                      <span className={CATEGORY_TEXT[event.category]}>{CATEGORY_LABEL[event.category]}</span>
                    </p>
                  </td>
                  <td className="px-4 py-3 text-sm">{formatDateTime(event.starts_at)}</td>
                  <td className="px-4 py-3 text-right">{formatPrice(event.ticket_price)}</td>
                  <td className={`px-4 py-3 text-right font-semibold ${event.seats_available === 0 ? "text-danger" : ""}`}>
                    {event.seats_available}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex justify-end gap-1">
                      <button type="button" className="btn btn-quiet px-2.5 py-1.5 text-sm" aria-label={`Edit ${event.name}`}
                        onClick={() => setDialog({ kind: "edit", event })}>Edit</button>
                      <button type="button" className="btn btn-quiet px-2.5 py-1.5 text-sm" aria-label={`Add seats to ${event.name}`}
                        onClick={() => setDialog({ kind: "seats", event })}>Add seats</button>
                      <button type="button" className="btn btn-danger px-2.5 py-1.5 text-sm" aria-label={`Delete ${event.name}`}
                        onClick={() => setDialog({ kind: "delete", event })}>Delete</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {dialog?.kind === "create" && (
        <Modal title="New event" onClose={close} wide>
          <EventForm onSubmit={create} onCancel={close} />
        </Modal>
      )}
      {dialog?.kind === "edit" && (
        <Modal title={`Edit ${dialog.event.name}`} onClose={close} wide>
          <EventForm initial={dialog.event} onSubmit={(values) => save(dialog.event, values)} onCancel={close} />
        </Modal>
      )}
      {dialog?.kind === "seats" && (
        <Modal title={`Add seats to ${dialog.event.name}`} onClose={close}>
          <AddSeatsForm event={dialog.event} onCancel={close}
            onDone={(updated) => { replace(updated); notify(`${updated.name} now has ${updated.seats_available} seats available.`); close(); }} />
        </Modal>
      )}
      {dialog?.kind === "delete" && (
        <Modal title={`Delete ${dialog.event.name}?`} onClose={close}>
          <p>This removes the event for everyone. Events with confirmed bookings can't be deleted.</p>
          <div className="mt-4"><FormError message={deleteError} /></div>
          <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
            <button type="button" className="btn btn-quiet" onClick={close}>Keep event</button>
            <button type="button" className="btn btn-primary bg-danger" onClick={() => remove(dialog.event)}>Delete event</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

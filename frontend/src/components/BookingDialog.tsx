import { useState, type FormEvent } from "react";

import type { EventItem } from "../api/types";
import { formatDateTime, formatPrice } from "../lib/format";
import { Modal } from "./Modal";

interface BookingDialogProps {
  event: EventItem;
  onClose: () => void;
  /** Should reject with an Error whose message is shown to the user. */
  onConfirm: (tickets: number) => Promise<void>;
}

function validate(raw: string, seats: number): string | null {
  const count = Number(raw);
  if (raw.trim() === "" || !Number.isInteger(count) || count < 1) return "Choose at least 1 ticket.";
  if (count > seats) return `Only ${seats} ${seats === 1 ? "seat" : "seats"} available.`;
  return null;
}

export function BookingDialog({ event, onClose, onConfirm }: BookingDialogProps) {
  const [raw, setRaw] = useState("1");
  const [serverError, setServerError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const seats = event.seats_available;
  const count = Number(raw);
  const validationError = validate(raw, seats);
  const error = validationError ?? serverError;
  const total = validationError ? 0 : count * event.ticket_price;

  const submitLabel = submitting
    ? "Booking…"
    : validationError
      ? "Book tickets"
      : `Book ${count} ${count === 1 ? "ticket" : "tickets"}`;

  const change = (value: string) => {
    setRaw(value);
    setServerError(null);
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (validationError) return;
    setSubmitting(true);
    try {
      await onConfirm(count);
    } catch (err) {
      setServerError(err instanceof Error ? err.message : "Booking failed. Try again.");
      setSubmitting(false);
    }
  };

  return (
    <Modal title={event.name} onClose={onClose}>
      <p className="text-muted">
        {event.venue}
        <br />
        {formatDateTime(event.starts_at)}
      </p>

      <form onSubmit={submit} className="mt-6 space-y-5" noValidate>
        <div>
          <label htmlFor="ticket-count" className="field-label">
            Number of tickets
          </label>
          <div className="flex items-center gap-2">
            <button
              type="button"
              className="btn btn-quiet h-11 w-11 border border-line p-0 text-xl"
              aria-label="Remove a ticket"
              disabled={!Number.isInteger(count) || count <= 1}
              onClick={() => change(String(count - 1))}
            >
              −
            </button>
            <input
              id="ticket-count"
              type="number"
              inputMode="numeric"
              min={1}
              max={seats}
              step={1}
              value={raw}
              onChange={(e) => change(e.target.value)}
              className="field-input h-11 w-24 text-center text-lg font-semibold"
              aria-invalid={validationError !== null}
              aria-describedby="ticket-help"
            />
            <button
              type="button"
              className="btn btn-quiet h-11 w-11 border border-line p-0 text-xl"
              aria-label="Add a ticket"
              disabled={!Number.isInteger(count) || count >= seats}
              onClick={() => change(String(count + 1))}
            >
              +
            </button>
          </div>
          <p id="ticket-help" className="mt-2 text-sm text-muted">
            {formatPrice(event.ticket_price)} each, {seats} available
          </p>
        </div>

        <div className="flex items-baseline justify-between border-t border-dashed border-line pt-4">
          <span className="font-semibold">Total</span>
          <span data-testid="booking-total" className="font-display text-3xl font-semibold">
            {formatPrice(total)}
          </span>
        </div>

        {error && (
          <p role="alert" className="rounded-lg bg-danger/10 px-3 py-2 text-sm font-medium text-danger">
            {error}
          </p>
        )}

        <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" className="btn btn-quiet" onClick={onClose}>
            Keep browsing
          </button>
          <button type="submit" className="btn btn-primary" disabled={validationError !== null || submitting}>
            {submitLabel}
          </button>
        </div>
      </form>
    </Modal>
  );
}

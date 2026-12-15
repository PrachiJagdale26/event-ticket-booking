import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api } from "../api/endpoints";
import type { Booking } from "../api/types";
import { Modal } from "../components/Modal";
import { useToast } from "../components/Toast";
import { CATEGORY_STUB } from "../lib/categories";
import { formatDateTime, formatPrice, stubDate } from "../lib/format";

function isUpcoming(booking: Booking) {
  return booking.status === "confirmed" && new Date(booking.event.starts_at).getTime() > Date.now();
}

function BookingTicket({ booking, onCancel }: { booking: Booking; onCancel: (b: Booking) => void }) {
  const cancelled = booking.status === "cancelled";
  const date = stubDate(booking.event.starts_at);

  return (
    <article className={`relative flex rounded-xl bg-ticket shadow-[0_1px_0_var(--color-line)] ${cancelled ? "text-muted" : ""}`}>
      <div
        className={`flex w-20 shrink-0 flex-col items-center justify-center rounded-l-xl py-4 text-white sm:w-24 ${cancelled ? "bg-muted/60" : CATEGORY_STUB[booking.event.category]}`}
      >
        <span className="font-display text-4xl leading-none font-bold">{date.day}</span>
        <span className="font-display font-semibold">{date.month}</span>
      </div>
      <div className="flex min-w-0 flex-1 flex-col gap-3 border-l-2 border-dashed border-line p-4 sm:flex-row sm:items-center sm:p-5">
        <div className="min-w-0 flex-1">
          <h3 className="text-lg leading-tight font-semibold">{booking.event.name}</h3>
          <p className="text-sm">{booking.event.venue}</p>
          <p className="text-sm">{formatDateTime(booking.event.starts_at)}</p>
        </div>
        <div className="flex items-end justify-between gap-4 sm:flex-col sm:items-end">
          <div className="sm:text-right">
            <p className="font-display text-xl font-semibold">{formatPrice(booking.total_price)}</p>
            <p className="text-sm">{booking.tickets === 1 ? "1 ticket" : `${booking.tickets} tickets`}</p>
          </div>
          {cancelled ? (
            <span className="-rotate-6 rounded border-2 border-danger px-2 py-0.5 font-display font-bold text-danger">
              Cancelled
            </span>
          ) : booking.can_cancel ? (
            <button
              type="button"
              className="btn btn-danger px-3 py-1.5 text-sm"
              aria-label={`Cancel booking for ${booking.event.name}`}
              onClick={() => onCancel(booking)}
            >
              Cancel
            </button>
          ) : (
            <span className="text-sm font-semibold text-success">Confirmed</span>
          )}
        </div>
      </div>
    </article>
  );
}

export function MyBookingsPage() {
  const notify = useToast();
  const [bookings, setBookings] = useState<Booking[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [confirming, setConfirming] = useState<Booking | null>(null);
  const [cancelError, setCancelError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.myBookings().then(setBookings).catch((err: Error) => setLoadError(err.message));
  }, []);

  const confirmCancel = async () => {
    if (!confirming) return;
    setBusy(true);
    setCancelError(null);
    try {
      const updated = await api.cancelBooking(confirming.id);
      setBookings((current) => current?.map((b) => (b.id === updated.id ? updated : b)) ?? null);
      notify(`Cancelled your booking for ${updated.event.name}. The seats have been released.`);
      setConfirming(null);
    } catch (err) {
      setCancelError(err instanceof Error ? err.message : "Cancelling failed.");
    } finally {
      setBusy(false);
    }
  };

  const upcoming = bookings?.filter(isUpcoming) ?? [];
  const past = bookings?.filter((b) => !isUpcoming(b)) ?? [];

  return (
    <div className="mx-auto max-w-4xl">
      <h1 className="text-4xl font-semibold sm:text-5xl">My bookings</h1>

      {loadError && <p role="alert" className="mt-6 text-danger">{loadError}</p>}
      {bookings === null && !loadError && <p className="mt-6 text-muted">Loading your bookings…</p>}

      {bookings?.length === 0 && (
        <div className="mt-10 rounded-xl border-2 border-dashed border-line p-10 text-center">
          <p className="text-lg">You haven't booked anything yet.</p>
          <Link to="/events" className="btn btn-primary mt-4">Find an event</Link>
        </div>
      )}

      {upcoming.length > 0 && (
        <section className="mt-8">
          <h2 className="mb-3 text-xl font-semibold">Coming up</h2>
          <div className="space-y-3">
            {upcoming.map((b) => <BookingTicket key={b.id} booking={b} onCancel={setConfirming} />)}
          </div>
        </section>
      )}

      {past.length > 0 && (
        <section className="mt-10">
          <h2 className="mb-3 text-xl font-semibold">Past and cancelled</h2>
          <div className="space-y-3">
            {past.map((b) => <BookingTicket key={b.id} booking={b} onCancel={setConfirming} />)}
          </div>
        </section>
      )}

      {confirming && (
        <Modal title="Cancel this booking?" onClose={() => !busy && setConfirming(null)}>
          <p>
            {confirming.tickets === 1 ? "1 ticket" : `${confirming.tickets} tickets`} for{" "}
            <strong>{confirming.event.name}</strong> on {formatDateTime(confirming.event.starts_at)}. The seats go back on
            sale straight away.
          </p>
          {cancelError && <p role="alert" className="mt-4 text-sm font-medium text-danger">{cancelError}</p>}
          <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
            <button type="button" className="btn btn-quiet" onClick={() => setConfirming(null)} disabled={busy}>
              Keep booking
            </button>
            <button type="button" className="btn btn-primary bg-danger" onClick={confirmCancel} disabled={busy}>
              {busy ? "Cancelling…" : "Cancel booking"}
            </button>
          </div>
        </Modal>
      )}
    </div>
  );
}

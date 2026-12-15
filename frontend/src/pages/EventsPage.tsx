import { useCallback, useEffect, useState } from "react";

import { api } from "../api/endpoints";
import type { EventFilters, EventItem } from "../api/types";
import { BookingDialog } from "../components/BookingDialog";
import { FilterBar, hasActiveFilters } from "../components/FilterBar";
import { TicketStub } from "../components/TicketStub";
import { useToast } from "../components/Toast";
import { useDebounced } from "../lib/useDebounced";

function resultLabel(count: number, filtered: boolean) {
  if (filtered) return count === 1 ? "1 event matches" : `${count} events match`;
  return count === 1 ? "1 upcoming event" : `${count} upcoming events`;
}

export function EventsPage() {
  const notify = useToast();
  const [filters, setFilters] = useState<EventFilters>({});
  const debouncedFilters = useDebounced(filters, 300);
  const [events, setEvents] = useState<EventItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [booking, setBooking] = useState<EventItem | null>(null);
  const filtered = hasActiveFilters(debouncedFilters);

  const load = useCallback(async () => {
    setError(null);
    try {
      setEvents(filtered ? await api.searchEvents(debouncedFilters) : await api.listEvents());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Couldn't load events.");
    }
  }, [debouncedFilters, filtered]);

  useEffect(() => {
    load();
  }, [load]);

  const confirmBooking = async (tickets: number) => {
    if (!booking) return;
    await api.bookTickets(booking.id, tickets);
    notify(`Booked ${tickets} ${tickets === 1 ? "ticket" : "tickets"} for ${booking.name}. Find them in My bookings.`);
    setBooking(null);
    await load();
  };

  return (
    <div>
      <div className="mb-8 max-w-2xl">
        <h1 className="text-5xl font-semibold sm:text-6xl">What's on</h1>
        <p className="mt-3 text-lg text-muted">Concerts, conferences, matches and plays. Pick a date, choose your seats, and you're in.</p>
      </div>

      <FilterBar filters={filters} onChange={setFilters} onClear={() => setFilters({})} />

      <div className="mt-8">
        {error && (
          <div role="alert" className="rounded-xl bg-danger/10 p-5 text-danger">
            <p className="font-semibold">{error}</p>
            <button type="button" className="btn btn-quiet mt-2 px-0 underline" onClick={load}>Try again</button>
          </div>
        )}
        {events === null && !error && <p className="text-muted">Loading events…</p>}

        {events !== null && !error && (
          <>
            <p className="mb-4 font-semibold text-ink-soft">{resultLabel(events.length, filtered)}</p>
            {events.length === 0 ? (
              <div className="rounded-xl border-2 border-dashed border-line p-10 text-center">
                <p className="text-lg">{filtered ? "No events match these filters." : "Nothing is on sale right now."}</p>
                {filtered && (
                  <button type="button" className="btn btn-primary mt-4" onClick={() => setFilters({})}>Clear filters</button>
                )}
              </div>
            ) : (
              <div className="grid gap-5 lg:grid-cols-2 2xl:grid-cols-3">
                {events.map((event) => <TicketStub key={event.id} event={event} onBook={setBooking} />)}
              </div>
            )}
          </>
        )}
      </div>

      {booking && <BookingDialog event={booking} onClose={() => setBooking(null)} onConfirm={confirmBooking} />}
    </div>
  );
}

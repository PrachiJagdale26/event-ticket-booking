import type { Booking, EventItem } from "../api/types";

export const NOW = new Date("2027-03-01T10:00:00Z");

export function makeEvent(overrides: Partial<EventItem> = {}): EventItem {
  return {
    id: 1,
    event_code: "ROCK-27",
    name: "Rock Night",
    venue: "Arena Hall, Mumbai",
    category: "concert",
    description: "Loud.",
    starts_at: "2027-03-20T14:00:00Z",
    ticket_price: 499,
    seats_available: 40,
    ...overrides,
  };
}

export function makeBooking(overrides: Partial<Booking> = {}): Booking {
  const event = makeEvent();
  return {
    id: 10,
    tickets: 2,
    unit_price: 499,
    total_price: 998,
    status: "confirmed",
    booked_at: "2027-02-20T09:00:00Z",
    cancelled_at: null,
    can_cancel: true,
    event: {
      id: event.id, event_code: event.event_code, name: event.name,
      venue: event.venue, category: event.category, starts_at: event.starts_at,
    },
    ...overrides,
  };
}

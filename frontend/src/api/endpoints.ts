/** One function per backend endpoint. Components call these, never fetch directly. */
import { apiRequest } from "./client";
import type { Booking, EventFilters, EventInput, EventItem, TokenResponse, User } from "./types";

function toQuery(filters: EventFilters): string {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== null && String(value).trim() !== "") params.set(key, String(value).trim());
  }
  return params.toString();
}

export const api = {
  register: (name: string, email: string, password: string) =>
    apiRequest<User>("/api/auth/register", { method: "POST", body: { name, email, password } }),
  login: (email: string, password: string) =>
    apiRequest<TokenResponse>("/api/auth/login", { method: "POST", body: { email, password } }),
  me: () => apiRequest<User>("/api/auth/me"),

  listEvents: () => apiRequest<EventItem[]>("/api/events"),
  searchEvents: (filters: EventFilters) => apiRequest<EventItem[]>(`/api/events/search?${toQuery(filters)}`),
  createEvent: (input: EventInput) => apiRequest<EventItem>("/api/events", { method: "POST", body: input }),
  updateEvent: (id: number, changes: Partial<EventInput>) =>
    apiRequest<EventItem>(`/api/events/${id}`, { method: "PUT", body: changes }),
  deleteEvent: (id: number) => apiRequest<void>(`/api/events/${id}`, { method: "DELETE" }),
  addSeats: (id: number, seats: number) =>
    apiRequest<EventItem>(`/api/events/${id}/add-seats`, { method: "POST", body: { seats } }),

  bookTickets: (eventId: number, tickets: number) =>
    apiRequest<Booking>(`/api/events/${eventId}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => apiRequest<Booking[]>("/api/bookings/me"),
  cancelBooking: (bookingId: number) => apiRequest<Booking>(`/api/bookings/${bookingId}/cancel`, { method: "POST" }),
};

export { toQuery };

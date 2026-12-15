/** Shapes returned by the backend API (see backend/app/schemas). */

export type Role = "user" | "admin";
export type Category = "concert" | "conference" | "sports" | "theatre" | "other";
export type BookingStatus = "confirmed" | "cancelled";

export const CATEGORIES: Category[] = ["concert", "conference", "sports", "theatre", "other"];

export interface User {
  id: number;
  name: string;
  email: string;
  role: Role;
}

export interface TokenResponse {
  access_token: string;
  token_type: "bearer";
  user: User;
}

export interface EventItem {
  id: number;
  event_code: string;
  name: string;
  venue: string;
  category: Category;
  description: string | null;
  starts_at: string; // ISO 8601, UTC
  ticket_price: number;
  seats_available: number;
}

export interface EventInput {
  event_code: string;
  name: string;
  venue: string;
  category: Category;
  description: string | null;
  starts_at: string;
  ticket_price: number;
  seats_available: number;
}

export interface Booking {
  id: number;
  tickets: number;
  unit_price: number;
  total_price: number;
  status: BookingStatus;
  booked_at: string;
  cancelled_at: string | null;
  can_cancel: boolean;
  event: Pick<EventItem, "id" | "event_code" | "name" | "venue" | "category" | "starts_at">;
}

export interface EventFilters {
  name?: string;
  venue?: string;
  category?: Category | "";
  date_from?: string;
  date_to?: string;
  min_price?: string;
  max_price?: string;
}

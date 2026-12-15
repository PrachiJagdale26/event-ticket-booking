import type { EventItem } from "../api/types";

export type UnavailableReason = "sold-out" | "started";

export interface Availability {
  canBook: boolean;
  reason: UnavailableReason | null;
}

/** Mirrors the backend rules: no booking once started, none when no seats remain. */
export function bookingAvailability(event: EventItem, now: Date = new Date()): Availability {
  if (new Date(event.starts_at).getTime() <= now.getTime()) return { canBook: false, reason: "started" };
  if (event.seats_available <= 0) return { canBook: false, reason: "sold-out" };
  return { canBook: true, reason: null };
}

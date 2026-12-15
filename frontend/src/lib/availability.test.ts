import { bookingAvailability } from "./availability";
import { makeEvent, NOW } from "../test/fixtures";

describe("bookingAvailability", () => {
  it("is bookable when seats remain and the event is in the future", () => {
    expect(bookingAvailability(makeEvent({ seats_available: 3 }), NOW)).toEqual({ canBook: true, reason: null });
  });

  it("is sold out when no seats remain", () => {
    expect(bookingAvailability(makeEvent({ seats_available: 0 }), NOW)).toEqual({ canBook: false, reason: "sold-out" });
  });

  it("is closed once the event has started, even with seats left", () => {
    const started = makeEvent({ starts_at: "2027-03-01T09:59:00Z", seats_available: 10 });
    expect(bookingAvailability(started, NOW)).toEqual({ canBook: false, reason: "started" });
  });

  it("treats the exact start time as started", () => {
    const now = makeEvent({ starts_at: NOW.toISOString() });
    expect(bookingAvailability(now, NOW).reason).toBe("started");
  });
});

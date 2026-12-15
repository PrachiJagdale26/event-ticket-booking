import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { api } from "../api/endpoints";
import { makeBooking } from "../test/fixtures";
import { renderWithProviders } from "../test/render";
import { MyBookingsPage } from "./MyBookingsPage";

vi.mock("../api/endpoints");

beforeEach(() => {
  vi.mocked(api.me).mockRejectedValue(new Error("not logged in"));
});

describe("MyBookingsPage", () => {
  it("lists bookings with their totals and status", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([
      makeBooking({ id: 1 }),
      makeBooking({ id: 2, status: "cancelled", can_cancel: false, cancelled_at: "2027-02-21T09:00:00Z" }),
    ]);

    renderWithProviders(<MyBookingsPage />);

    const items = await screen.findAllByRole("article");
    expect(items).toHaveLength(2);
    expect(within(items[0]).getByText("₹998.00")).toBeInTheDocument();
    expect(within(items[0]).getByText("2 tickets")).toBeInTheDocument();
    expect(within(items[1]).getByText("Cancelled")).toBeInTheDocument();
  });

  it("only offers Cancel on bookings that can still be cancelled", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([
      makeBooking({ id: 1 }),
      makeBooking({ id: 2, can_cancel: false }),
    ]);

    renderWithProviders(<MyBookingsPage />);

    const items = await screen.findAllByRole("article");
    expect(within(items[0]).getByRole("button", { name: /cancel booking/i })).toBeInTheDocument();
    expect(within(items[1]).queryByRole("button", { name: /cancel booking/i })).not.toBeInTheDocument();
  });

  it("cancels after confirmation and shows the booking as cancelled", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([makeBooking({ id: 7 })]);
    vi.mocked(api.cancelBooking).mockResolvedValue(
      makeBooking({ id: 7, status: "cancelled", can_cancel: false, cancelled_at: "2027-03-01T10:00:00Z" }),
    );

    renderWithProviders(<MyBookingsPage />);
    await userEvent.click(await screen.findByRole("button", { name: /cancel booking/i }));
    const dialog = screen.getByRole("dialog");
    await userEvent.click(within(dialog).getByRole("button", { name: "Cancel booking" }));

    expect(api.cancelBooking).toHaveBeenCalledWith(7);
    const item = await screen.findByRole("article");
    expect(within(item).getByText("Cancelled")).toBeInTheDocument();
  });

  it("invites the user to browse when there are no bookings", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([]);

    renderWithProviders(<MyBookingsPage />);

    expect(await screen.findByText("You haven't booked anything yet.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Find an event" })).toHaveAttribute("href", "/events");
  });
});

import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { api } from "../api/endpoints";
import { makeEvent } from "../test/fixtures";
import { renderWithProviders } from "../test/render";
import { AdminEventsPage } from "./AdminEventsPage";

vi.mock("../api/endpoints");

beforeEach(() => {
  vi.mocked(api.me).mockRejectedValue(new Error("not logged in"));
  vi.mocked(api.listEvents).mockResolvedValue([makeEvent({ id: 5, name: "Rock Night", seats_available: 40 })]);
});

describe("AdminEventsPage", () => {
  it("adds seats to an event", async () => {
    vi.mocked(api.addSeats).mockResolvedValue(makeEvent({ id: 5, seats_available: 90 }));
    renderWithProviders(<AdminEventsPage />);

    await userEvent.click(await screen.findByRole("button", { name: "Add seats to Rock Night" }));
    const dialog = screen.getByRole("dialog");
    await userEvent.type(within(dialog).getByLabelText("Seats to add"), "50");
    await userEvent.click(within(dialog).getByRole("button", { name: "Add seats" }));

    expect(api.addSeats).toHaveBeenCalledWith(5, 50);
    expect(await screen.findByText("90")).toBeInTheDocument();
  });

  it("deletes an event after confirmation and reports refusals", async () => {
    vi.mocked(api.deleteEvent).mockRejectedValueOnce(new Error("Cannot delete an event that has confirmed bookings"));
    renderWithProviders(<AdminEventsPage />);

    await userEvent.click(await screen.findByRole("button", { name: "Delete Rock Night" }));
    await userEvent.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Delete event" }));

    expect(api.deleteEvent).toHaveBeenCalledWith(5);
    expect(await screen.findByRole("alert")).toHaveTextContent("confirmed bookings");
  });
});

import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { api } from "../api/endpoints";
import { makeEvent } from "../test/fixtures";
import { renderWithProviders } from "../test/render";
import { EventsPage } from "./EventsPage";

vi.mock("../api/endpoints");

beforeEach(() => {
  vi.mocked(api.me).mockRejectedValue(new Error("not logged in"));
  vi.mocked(api.listEvents).mockResolvedValue([
    makeEvent({ id: 1, name: "Rock Night" }),
    makeEvent({ id: 2, name: "PyCon India", category: "conference", event_code: "PYCON" }),
  ]);
});

describe("EventsPage", () => {
  it("shows all upcoming events", async () => {
    renderWithProviders(<EventsPage />);

    expect(await screen.findByRole("heading", { name: "Rock Night" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "PyCon India" })).toBeInTheDocument();
    expect(screen.getByText("2 upcoming events")).toBeInTheDocument();
  });

  it("searches with the chosen filters", async () => {
    vi.mocked(api.searchEvents).mockResolvedValue([makeEvent({ id: 2, name: "PyCon India", category: "conference" })]);
    renderWithProviders(<EventsPage />);
    await screen.findByRole("heading", { name: "Rock Night" });

    await userEvent.click(screen.getByRole("button", { name: "Conference" }));
    await userEvent.type(screen.getByLabelText("Event name"), "py");

    await waitFor(() =>
      expect(api.searchEvents).toHaveBeenLastCalledWith(expect.objectContaining({ category: "conference", name: "py" })),
    );
    expect(await screen.findByText("1 event matches")).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Rock Night" })).not.toBeInTheDocument();
  });

  it("books tickets and refreshes the list", async () => {
    vi.mocked(api.bookTickets).mockResolvedValue({} as never);
    renderWithProviders(<EventsPage />);

    await userEvent.click(await screen.findByRole("button", { name: "Book tickets for Rock Night" }));
    await userEvent.click(screen.getByRole("button", { name: "Book 1 ticket" }));

    expect(api.bookTickets).toHaveBeenCalledWith(1, 1);
    expect(await screen.findByText(/Booked 1 ticket for Rock Night/)).toBeInTheDocument();
    expect(api.listEvents).toHaveBeenCalledTimes(2);
  });

  it("offers to clear filters when nothing matches", async () => {
    vi.mocked(api.searchEvents).mockResolvedValue([]);
    renderWithProviders(<EventsPage />);
    await screen.findByRole("heading", { name: "Rock Night" });

    await userEvent.type(screen.getByLabelText("Event name"), "opera");

    expect(await screen.findByText("No events match these filters.")).toBeInTheDocument();
    await userEvent.click(screen.getAllByRole("button", { name: "Clear filters" })[0]);
    expect(await screen.findByRole("heading", { name: "Rock Night" })).toBeInTheDocument();
  });
});

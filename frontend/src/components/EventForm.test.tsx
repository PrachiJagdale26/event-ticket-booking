import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { makeEvent } from "../test/fixtures";
import { EventForm } from "./EventForm";

async function fillNewEvent() {
  await userEvent.type(screen.getByLabelText("Event code"), "jazz-01");
  await userEvent.type(screen.getByLabelText("Name"), "Jazz Evening");
  await userEvent.type(screen.getByLabelText("Venue"), "Blue Room");
  await userEvent.selectOptions(screen.getByLabelText("Category"), "concert");
  await userEvent.type(screen.getByLabelText("Date and time"), "2030-05-01T19:30");
  await userEvent.type(screen.getByLabelText("Ticket price (₹)"), "350");
  await userEvent.type(screen.getByLabelText("Seats available"), "80");
}

describe("EventForm", () => {
  it("submits a new event with an ISO date and numeric values", async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    render(<EventForm onSubmit={onSubmit} onCancel={() => {}} />);

    await fillNewEvent();
    await userEvent.click(screen.getByRole("button", { name: "Create event" }));

    expect(onSubmit).toHaveBeenCalledWith({
      event_code: "jazz-01",
      name: "Jazz Evening",
      venue: "Blue Room",
      category: "concert",
      description: null,
      starts_at: new Date("2030-05-01T19:30").toISOString(),
      ticket_price: 350,
      seats_available: 80,
    });
  });

  it("explains missing fields instead of submitting", async () => {
    const onSubmit = vi.fn();
    render(<EventForm onSubmit={onSubmit} onCancel={() => {}} />);

    await userEvent.click(screen.getByRole("button", { name: "Create event" }));

    expect(onSubmit).not.toHaveBeenCalled();
    expect(screen.getByText("Enter an event code.")).toBeInTheDocument();
    expect(screen.getByText("Enter a seat count of 0 or more.")).toBeInTheDocument();
  });

  it("edits an existing event without a seats field", async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    render(<EventForm initial={makeEvent()} onSubmit={onSubmit} onCancel={() => {}} />);

    expect(screen.queryByLabelText("Seats available")).not.toBeInTheDocument();
    await userEvent.clear(screen.getByLabelText("Name"));
    await userEvent.type(screen.getByLabelText("Name"), "Rock Night II");
    await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

    const sent = onSubmit.mock.calls[0][0];
    expect(sent.name).toBe("Rock Night II");
    expect(sent).not.toHaveProperty("seats_available");
  });

  it("shows the server's error, e.g. a duplicate code", async () => {
    const onSubmit = vi.fn().mockRejectedValue(new Error("An event with code 'JAZZ-01' already exists"));
    render(<EventForm onSubmit={onSubmit} onCancel={() => {}} />);

    await fillNewEvent();
    await userEvent.click(screen.getByRole("button", { name: "Create event" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("already exists");
  });
});

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { TicketStub } from "./TicketStub";
import { makeEvent, NOW } from "../test/fixtures";

describe("TicketStub", () => {
  it("shows the event's details", () => {
    render(<TicketStub event={makeEvent()} now={NOW} onBook={() => {}} />);

    expect(screen.getByRole("heading", { name: "Rock Night" })).toBeInTheDocument();
    expect(screen.getByText("Arena Hall, Mumbai")).toBeInTheDocument();
    expect(screen.getByText("₹499.00")).toBeInTheDocument();
    expect(screen.getByText("40 seats left")).toBeInTheDocument();
    expect(screen.getByText("ROCK-27")).toBeInTheDocument();
  });

  it("calls onBook with the event when Book is pressed", async () => {
    const onBook = vi.fn();
    const event = makeEvent();
    render(<TicketStub event={event} now={NOW} onBook={onBook} />);

    await userEvent.click(screen.getByRole("button", { name: "Book tickets for Rock Night" }));

    expect(onBook).toHaveBeenCalledWith(event);
  });

  it("disables booking when sold out", () => {
    render(<TicketStub event={makeEvent({ seats_available: 0 })} now={NOW} onBook={() => {}} />);

    expect(screen.getByRole("button", { name: /sold out/i })).toBeDisabled();
  });

  it("disables booking once the event has started", () => {
    render(<TicketStub event={makeEvent({ starts_at: "2027-02-28T10:00:00Z" })} now={NOW} onBook={() => {}} />);

    expect(screen.getByRole("button", { name: /started/i })).toBeDisabled();
  });
});

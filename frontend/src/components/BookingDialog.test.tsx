import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { BookingDialog } from "./BookingDialog";
import { makeEvent } from "../test/fixtures";

function setup(overrides = {}, onConfirm = vi.fn().mockResolvedValue(undefined)) {
  const onClose = vi.fn();
  render(<BookingDialog event={makeEvent({ ticket_price: 250, seats_available: 3, ...overrides })} onClose={onClose} onConfirm={onConfirm} />);
  return { onConfirm, onClose, input: screen.getByLabelText("Number of tickets") as HTMLInputElement };
}

describe("BookingDialog", () => {
  it("starts with one ticket and shows the total", () => {
    const { input } = setup();

    expect(input.value).toBe("1");
    expect(screen.getByTestId("booking-total")).toHaveTextContent("₹250.00");
  });

  it("steps the count up to the seats available and no further", async () => {
    const { input } = setup();
    const more = screen.getByRole("button", { name: "Add a ticket" });

    await userEvent.click(more);
    await userEvent.click(more);

    expect(input.value).toBe("3");
    expect(more).toBeDisabled();
    expect(screen.getByTestId("booking-total")).toHaveTextContent("₹750.00");
  });

  it("does not go below one ticket", () => {
    setup();

    expect(screen.getByRole("button", { name: "Remove a ticket" })).toBeDisabled();
  });

  it("explains and blocks counts that are out of range", async () => {
    const { input } = setup();

    await userEvent.clear(input);
    await userEvent.type(input, "9");

    expect(screen.getByRole("alert")).toHaveTextContent("Only 3 seats available");
    expect(screen.getByRole("button", { name: /^Book/ })).toBeDisabled();
  });

  it("confirms with the chosen number of tickets", async () => {
    const { onConfirm } = setup();

    await userEvent.click(screen.getByRole("button", { name: "Add a ticket" }));
    await userEvent.click(screen.getByRole("button", { name: "Book 2 tickets" }));

    expect(onConfirm).toHaveBeenCalledWith(2);
  });

  it("shows the server's message when booking fails", async () => {
    setup({}, vi.fn().mockRejectedValue(new Error("This event is sold out")));

    await userEvent.click(screen.getByRole("button", { name: "Book 1 ticket" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("This event is sold out");
  });

  it("closes from the Cancel button", async () => {
    const { onClose } = setup();

    await userEvent.click(screen.getByRole("button", { name: "Keep browsing" }));

    expect(onClose).toHaveBeenCalled();
  });
});

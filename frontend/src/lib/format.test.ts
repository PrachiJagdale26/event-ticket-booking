import { formatPrice, seatsLeftLabel } from "./format";

describe("formatPrice", () => {
  it("formats rupees with two decimals", () => {
    expect(formatPrice(49.5)).toBe("₹49.50");
    expect(formatPrice(2499)).toBe("₹2,499.00");
  });
});

describe("seatsLeftLabel", () => {
  it("describes remaining seats in plain words", () => {
    expect(seatsLeftLabel(0)).toBe("Sold out");
    expect(seatsLeftLabel(1)).toBe("1 seat left");
    expect(seatsLeftLabel(25)).toBe("25 seats left");
  });
});

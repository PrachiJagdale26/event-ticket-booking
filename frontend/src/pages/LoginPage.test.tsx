import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { api } from "../api/endpoints";
import { ApiError, tokenStore } from "../api/client";
import { renderWithProviders } from "../test/render";
import { LoginPage } from "./LoginPage";

vi.mock("../api/endpoints");

beforeEach(() => {
  vi.mocked(api.me).mockRejectedValue(new Error("not logged in"));
});

describe("LoginPage", () => {
  it("logs in, stores the token and goes to the events page", async () => {
    vi.mocked(api.login).mockResolvedValue({
      access_token: "tok",
      token_type: "bearer",
      user: { id: 1, name: "Asha", email: "asha@example.com", role: "user" },
    });
    renderWithProviders(<LoginPage />, { route: "/signin", path: "/signin" });

    await userEvent.type(screen.getByLabelText("Email"), "asha@example.com");
    await userEvent.type(screen.getByLabelText("Password"), "password123");
    await userEvent.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByText("Events screen")).toBeInTheDocument();
    expect(api.login).toHaveBeenCalledWith("asha@example.com", "password123");
    expect(tokenStore.get()).toBe("tok");
  });

  it("shows why login failed", async () => {
    vi.mocked(api.login).mockRejectedValue(new ApiError(401, "Invalid email or password"));
    renderWithProviders(<LoginPage />, { route: "/signin", path: "/signin" });

    await userEvent.type(screen.getByLabelText("Email"), "asha@example.com");
    await userEvent.type(screen.getByLabelText("Password"), "wrong-pass");
    await userEvent.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Invalid email or password");
  });
});

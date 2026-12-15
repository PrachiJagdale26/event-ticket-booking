import { screen } from "@testing-library/react";

import { api } from "../api/endpoints";
import { tokenStore } from "../api/client";
import { renderWithProviders } from "../test/render";
import { RequireAdmin, RequireAuth } from "./RouteGuards";

vi.mock("../api/endpoints");

describe("route guards", () => {
  it("sends logged-out visitors to the login page", async () => {
    renderWithProviders(<RequireAuth><p>Secret</p></RequireAuth>);

    expect(await screen.findByText("Login screen")).toBeInTheDocument();
    expect(screen.queryByText("Secret")).not.toBeInTheDocument();
  });

  it("shows protected content to a logged-in user", async () => {
    tokenStore.set("tok");
    vi.mocked(api.me).mockResolvedValue({ id: 1, name: "Asha", email: "a@example.com", role: "user" });

    renderWithProviders(<RequireAuth><p>Secret</p></RequireAuth>);

    expect(await screen.findByText("Secret")).toBeInTheDocument();
  });

  it("keeps non-admins out of admin pages", async () => {
    tokenStore.set("tok");
    vi.mocked(api.me).mockResolvedValue({ id: 1, name: "Asha", email: "a@example.com", role: "user" });

    renderWithProviders(<RequireAdmin><p>Admin tools</p></RequireAdmin>);

    expect(await screen.findByText("Only admins can manage events.")).toBeInTheDocument();
    expect(screen.queryByText("Admin tools")).not.toBeInTheDocument();
  });

  it("lets admins in", async () => {
    tokenStore.set("tok");
    vi.mocked(api.me).mockResolvedValue({ id: 2, name: "Root", email: "r@example.com", role: "admin" });

    renderWithProviders(<RequireAdmin><p>Admin tools</p></RequireAdmin>);

    expect(await screen.findByText("Admin tools")).toBeInTheDocument();
  });
});

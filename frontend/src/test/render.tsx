import { render } from "@testing-library/react";
import type { ReactElement } from "react";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import { AuthProvider } from "../auth/AuthContext";
import { ToastProvider } from "../components/Toast";

/** Render a page inside the app's providers, at a given URL. */
export function renderWithProviders(ui: ReactElement, { route = "/", path = "*" } = {}) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <AuthProvider>
        <ToastProvider>
          <Routes>
            <Route path={path} element={ui} />
            <Route path="/login" element={<p>Login screen</p>} />
            <Route path="/events" element={<p>Events screen</p>} />
          </Routes>
        </ToastProvider>
      </AuthProvider>
    </MemoryRouter>,
  );
}

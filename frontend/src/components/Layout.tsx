import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-md px-3 py-2 font-semibold transition-colors ${
    isActive ? "bg-ink text-white" : "text-ink hover:bg-ink/8"
  }`;

export function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen">
      <header className="border-b-2 border-dashed border-line bg-paper/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3 sm:px-6">
          <NavLink to="/events" className="flex items-center gap-2 font-display text-2xl font-bold">
            <img src="/favicon.svg" alt="" className="h-7 w-7" />
            Turnstile
          </NavLink>
          <nav aria-label="Main" className="order-last flex w-full gap-1 overflow-x-auto sm:order-none sm:w-auto">
            <NavLink to="/events" className={linkClass}>Events</NavLink>
            <NavLink to="/bookings" className={linkClass}>My bookings</NavLink>
            {user?.role === "admin" && <NavLink to="/admin" className={linkClass}>Manage events</NavLink>}
          </nav>
          <div className="ml-auto flex items-center gap-3">
            <span className="hidden text-sm text-muted sm:inline">
              {user?.name}
              {user?.role === "admin" && " (admin)"}
            </span>
            <button type="button" className="btn btn-quiet px-3 py-1.5" onClick={logout}>Log out</button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-12">
        <Outlet />
      </main>
    </div>
  );
}

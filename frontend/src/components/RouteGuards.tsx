import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";

function Checking() {
  return <p className="p-10 text-center text-muted">Checking your session…</p>;
}

export function RequireAuth({ children }: { children: ReactNode }) {
  const { user, checking } = useAuth();
  const location = useLocation();
  if (checking) return <Checking />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <>{children}</>;
}

export function RequireAdmin({ children }: { children: ReactNode }) {
  const { user, checking } = useAuth();
  if (checking) return <Checking />;
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== "admin") {
    return <p className="mx-auto max-w-xl p-10 text-center text-lg">Only admins can manage events.</p>;
  }
  return <>{children}</>;
}

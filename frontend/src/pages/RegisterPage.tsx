import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { AuthCard, FormError } from "../components/AuthCard";

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (password.length < 8) {
      setError("Use at least 8 characters for your password.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await register(name, email, password);
      navigate("/events", { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign-up failed.");
      setBusy(false);
    }
  };

  return (
    <AuthCard title="Create an account" intro="One account for every concert, match, talk and play you book.">
      <form onSubmit={submit} className="space-y-4">
        <div>
          <label htmlFor="name" className="field-label">Your name</label>
          <input id="name" autoComplete="name" required className="field-input"
            value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label htmlFor="email" className="field-label">Email</label>
          <input id="email" type="email" autoComplete="email" required className="field-input"
            value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div>
          <label htmlFor="password" className="field-label">Password</label>
          <input id="password" type="password" autoComplete="new-password" required minLength={8}
            aria-describedby="password-help" className="field-input"
            value={password} onChange={(e) => setPassword(e.target.value)} />
          <p id="password-help" className="mt-1 text-sm text-muted">At least 8 characters.</p>
        </div>
        <FormError message={error} />
        <button type="submit" className="btn btn-primary w-full" disabled={busy}>
          {busy ? "Creating account…" : "Create account"}
        </button>
      </form>
      <p className="mt-6 text-sm text-muted">
        Already have an account?{" "}
        <Link to="/login" className="font-semibold text-ink underline underline-offset-4">Log in</Link>
      </p>
    </AuthCard>
  );
}

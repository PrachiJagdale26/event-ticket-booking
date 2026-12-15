import type { ReactNode } from "react";

/** Login and sign-up forms are printed on a large ticket, the stub carrying the brand. */
export function AuthCard({ title, intro, children }: { title: string; intro: string; children: ReactNode }) {
  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-10">
      <div className="flex w-full max-w-3xl rounded-2xl bg-ticket shadow-[0_24px_48px_-28px_rgb(27_35_64/0.55)]">
        <div className="flex-1 p-7 sm:p-10">
          <p className="font-display text-lg font-bold">Turnstile</p>
          <h1 className="mt-6 text-4xl font-semibold">{title}</h1>
          <p className="mt-2 max-w-sm text-muted">{intro}</p>
          <div className="mt-8">{children}</div>
        </div>
        <div
          aria-hidden="true"
          className="perforation hidden w-40 shrink-0 flex-col items-center justify-center gap-3 rounded-r-2xl bg-ink text-white sm:flex"
        >
          <span className="font-display text-3xl font-bold [writing-mode:vertical-rl] rotate-180">Admit one</span>
          <span className="h-10 w-10 rounded-full border-4 border-marigold" />
        </div>
      </div>
    </main>
  );
}

export function FormError({ message }: { message: string | null }) {
  if (!message) return null;
  return (
    <p role="alert" className="rounded-lg bg-danger/10 px-3 py-2 text-sm font-medium text-danger">
      {message}
    </p>
  );
}

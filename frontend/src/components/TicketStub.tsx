import type { EventItem } from "../api/types";
import { bookingAvailability } from "../lib/availability";
import { CATEGORY_LABEL, CATEGORY_STUB, CATEGORY_TEXT } from "../lib/categories";
import { formatPrice, seatsLeftLabel, stubDate } from "../lib/format";

interface TicketStubProps {
  event: EventItem;
  onBook: (event: EventItem) => void;
  now?: Date;
}

const BUTTON_TEXT = { "sold-out": "Sold out", started: "Already started" } as const;

/** An event drawn as a paper ticket: details on the body, the date on the tear-off stub. */
export function TicketStub({ event, onBook, now }: TicketStubProps) {
  const { canBook, reason } = bookingAvailability(event, now);
  const date = stubDate(event.starts_at);
  const fewLeft = event.seats_available > 0 && event.seats_available <= 10;

  return (
    <article className="flex min-h-52 rounded-xl bg-ticket shadow-[0_1px_0_var(--color-line),0_12px_24px_-18px_rgb(27_35_64/0.45)]">
      <div className="flex min-w-0 flex-1 flex-col gap-3 p-5">
        <p className={`text-sm font-semibold ${CATEGORY_TEXT[event.category]}`}>{CATEGORY_LABEL[event.category]}</p>
        <div>
          <h3 className="text-xl leading-tight font-semibold text-balance">{event.name}</h3>
          <p className="mt-1 text-muted">{event.venue}</p>
        </div>

        <div className="mt-auto flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="font-display text-2xl font-semibold">{formatPrice(event.ticket_price)}</p>
            <p className={`text-sm ${fewLeft ? "font-semibold text-danger" : "text-muted"}`}>
              {seatsLeftLabel(event.seats_available)}
            </p>
          </div>
          <button
            type="button"
            className="btn btn-primary"
            disabled={!canBook}
            aria-label={canBook ? `Book tickets for ${event.name}` : `${BUTTON_TEXT[reason!]}: ${event.name}`}
            onClick={() => onBook(event)}
          >
            {canBook ? "Book" : BUTTON_TEXT[reason!]}
          </button>
        </div>
        <p className="font-mono text-xs text-muted">{event.event_code}</p>
      </div>

      <div
        className={`perforation flex w-24 shrink-0 flex-col items-center justify-center rounded-r-xl px-2 text-center text-white sm:w-28 ${CATEGORY_STUB[event.category]}`}
      >
        <span className="text-sm opacity-90">{date.weekday}</span>
        <span className="font-display text-5xl leading-none font-bold">{date.day}</span>
        <span className="font-display text-lg font-semibold">{date.month}</span>
        <span className="mt-2 text-sm opacity-90">{date.time}</span>
      </div>
    </article>
  );
}

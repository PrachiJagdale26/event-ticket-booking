import { useState } from "react";

import { CATEGORIES, type EventFilters } from "../api/types";
import { CATEGORY_LABEL } from "../lib/categories";

interface FilterBarProps {
  filters: EventFilters;
  onChange: (filters: EventFilters) => void;
  onClear: () => void;
}

export function hasActiveFilters(filters: EventFilters): boolean {
  return Object.values(filters).some((value) => value !== undefined && String(value).trim() !== "");
}

export function FilterBar({ filters, onChange, onClear }: FilterBarProps) {
  const [showMore, setShowMore] = useState(false);
  const set = (key: keyof EventFilters) => (e: { target: { value: string } }) =>
    onChange({ ...filters, [key]: e.target.value });

  const chip = (value: string, label: string) => {
    const active = (filters.category ?? "") === value;
    return (
      <button
        key={value || "all"}
        type="button"
        aria-pressed={active}
        onClick={() => onChange({ ...filters, category: value as EventFilters["category"] })}
        className={`rounded-full border-2 px-3.5 py-1.5 text-sm font-semibold transition-colors ${
          active ? "border-ink bg-ink text-white" : "border-line bg-ticket text-ink hover:border-ink"
        }`}
      >
        {label}
      </button>
    );
  };

  return (
    <section aria-label="Search and filter events" className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2">
        <div>
          <label htmlFor="f-name" className="field-label">Event name</label>
          <input id="f-name" type="search" className="field-input" placeholder="Jazz, PyCon, derby…"
            value={filters.name ?? ""} onChange={set("name")} />
        </div>
        <div>
          <label htmlFor="f-venue" className="field-label">Venue or city</label>
          <input id="f-venue" type="search" className="field-input" placeholder="Mumbai, Arena…"
            value={filters.venue ?? ""} onChange={set("venue")} />
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {chip("", "All")}
        {CATEGORIES.map((c) => chip(c, CATEGORY_LABEL[c]))}
        <button type="button" className="btn btn-quiet ml-auto px-3 py-1.5 text-sm" aria-expanded={showMore}
          aria-controls="more-filters" onClick={() => setShowMore((v) => !v)}>
          {showMore ? "Fewer filters" : "Dates and prices"}
        </button>
        {hasActiveFilters(filters) && (
          <button type="button" className="btn btn-quiet px-3 py-1.5 text-sm underline underline-offset-4" onClick={onClear}>
            Clear filters
          </button>
        )}
      </div>

      {showMore && (
        <div id="more-filters" className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <div>
            <label htmlFor="f-from" className="field-label">From date</label>
            <input id="f-from" type="date" className="field-input" value={filters.date_from ?? ""} onChange={set("date_from")} />
          </div>
          <div>
            <label htmlFor="f-to" className="field-label">To date</label>
            <input id="f-to" type="date" className="field-input" value={filters.date_to ?? ""} onChange={set("date_to")} />
          </div>
          <div>
            <label htmlFor="f-min" className="field-label">Min price (₹)</label>
            <input id="f-min" type="number" min={0} className="field-input" value={filters.min_price ?? ""} onChange={set("min_price")} />
          </div>
          <div>
            <label htmlFor="f-max" className="field-label">Max price (₹)</label>
            <input id="f-max" type="number" min={0} className="field-input" value={filters.max_price ?? ""} onChange={set("max_price")} />
          </div>
        </div>
      )}
    </section>
  );
}

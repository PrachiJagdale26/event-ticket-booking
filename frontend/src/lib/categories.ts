import type { Category } from "../api/types";

export const CATEGORY_LABEL: Record<Category, string> = {
  concert: "Concert",
  conference: "Conference",
  sports: "Sports",
  theatre: "Theatre",
  other: "Other",
};

/** Tailwind classes for each category's stub colour. */
export const CATEGORY_STUB: Record<Category, string> = {
  concert: "bg-concert",
  conference: "bg-conference",
  sports: "bg-sports",
  theatre: "bg-theatre",
  other: "bg-other",
};

export const CATEGORY_TEXT: Record<Category, string> = {
  concert: "text-concert",
  conference: "text-conference",
  sports: "text-sports",
  theatre: "text-theatre",
  other: "text-other",
};

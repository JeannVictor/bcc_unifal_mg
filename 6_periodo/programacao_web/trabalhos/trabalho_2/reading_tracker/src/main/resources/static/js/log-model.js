// Reading log model (FR-05, FR-08): joins readings with their books, filters and sorts. No DOM here.

import { attentionFlags } from "./domain.js";
import { compareText, normalize } from "./utils.js";

/** One row per reading, with what the table and the filters need. */
export function buildRows(readings, books) {
  const booksById = new Map(books.map((book) => [book.id, book]));
  return readings.map((reading) => {
    const book = booksById.get(reading.bookId) ?? null;
    return {
      id: reading.id,
      reading,
      book,
      title: reading.bookTitle,
      authors: reading.authorNames,
      authorIds: book?.authorIds ?? [],
      themeIds: book?.themeIds ?? [],
      form: book?.form ?? null,
      status: reading.status,
      yearRead: reading.yearRead,
      grade: reading.grade,
      flags: attentionFlags(reading, book),
      search: normalize([reading.bookTitle, ...reading.authorNames].join(" ")),
    };
  });
}

export const EMPTY_FILTERS = Object.freeze({
  q: "", status: "", yearRead: "", authorId: "", form: "", themeId: "", attention: false,
});

/** Every filter that is set must match (combinable filters). */
export function applyFilters(rows, filters) {
  const q = normalize(filters.q);
  return rows.filter((row) =>
    (!q || row.search.includes(q))
    && (!filters.status || row.status === filters.status)
    && (!filters.yearRead || String(row.yearRead) === String(filters.yearRead))
    && (!filters.authorId || row.authorIds.includes(Number(filters.authorId)))
    && (!filters.form || row.form === filters.form)
    && (!filters.themeId || row.themeIds.includes(Number(filters.themeId)))
    && (!filters.attention || row.flags.length > 0));
}

export const hasActiveFilters = (filters) =>
  Object.entries(filters).some(([key, value]) => value !== EMPTY_FILTERS[key]);

export const SORT_KEYS = ["title", "authors", "status", "yearRead", "grade"];

/** Default order: year read, most recent first, then id ascending (order of entry). */
export const DEFAULT_SORT = Object.freeze({ key: "yearRead", direction: "descending" });

const valueOf = {
  title: (row) => row.title,
  authors: (row) => (row.authors.length ? row.authors.join(", ") : null),
  status: (row) => row.status,
  yearRead: (row) => row.yearRead,
  grade: (row) => row.grade,
};

/** Missing values always go after the filled ones, in both directions; ties keep the order of entry (id). */
export function sortRows(rows, { key, direction }) {
  const get = valueOf[key];
  const sign = direction === "descending" ? -1 : 1;
  return [...rows].sort((a, b) => {
    const va = get(a);
    const vb = get(b);
    const missingA = va === null || va === undefined || va === "";
    const missingB = vb === null || vb === undefined || vb === "";
    if (missingA !== missingB) return missingA ? 1 : -1;
    if (!missingA) {
      const order = typeof va === "number" ? va - vb : compareText(va, vb);
      if (order !== 0) return order * sign;
    }
    return a.id - b.id;
  });
}

/** Distinct years read, most recent first, for the year filter. */
export function yearsRead(rows) {
  return [...new Set(rows.map((row) => row.yearRead).filter((year) => year !== null))].sort((a, b) => b - a);
}

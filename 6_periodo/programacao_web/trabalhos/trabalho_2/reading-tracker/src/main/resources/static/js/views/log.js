// Reading log (FR-05) with filters and search (FR-08) and the "Needs attention" filter.

import { clear, h, icon, uid } from "../dom.js";
import { t } from "../strings.js";
import { FORMS, STATUSES } from "../domain.js";
import { getAuthors, getBooks, getReadings, getThemes } from "../store.js";
import { DEFAULT_SORT, EMPTY_FILTERS, applyFilters, buildRows, hasActiveFilters, sortRows, yearsRead } from "../log-model.js";
import { compareText, debounce, dash, formatGrade, joinNames } from "../utils.js";
import { field, input, select } from "../ui/form.js";
import { attentionMarks, emptyState, errorState, pageHead, ribbon, skeleton } from "../ui/page.js";
import { cover } from "../ui/cover.js";
import { openReadingForm } from "../forms/reading-form.js";
import { openBookDetails } from "../forms/book-details.js";

// kept while the app is open (not in localStorage), so going back to the log keeps the view
let filters = { ...EMPTY_FILTERS };
let sort = { ...DEFAULT_SORT };

const COLUMNS = [
  { key: "title", label: () => t.log.colTitle },
  { key: "authors", label: () => t.log.colAuthors },
  { key: "status", label: () => t.log.colStatus },
  { key: "yearRead", label: () => t.log.colYear, numeric: true },
  { key: "grade", label: () => t.log.colGrade, numeric: true },
];

export async function renderLog(container, { refresh }) {
  const head = pageHead({ eyebrow: t.log.eyebrow, title: t.log.title, addBook: true });
  const body = h("div", {}, skeleton(8));
  clear(container).append(head, body);

  let readings;
  let books;
  let authors;
  let themes;
  try {
    [readings, books, authors, themes] = await Promise.all([getReadings(), getBooks(), getAuthors(), getThemes()]);
  } catch (error) {
    body.replaceChildren(errorState(error, refresh));
    return;
  }

  const rows = buildRows(readings, books);
  if (!rows.length) {
    head.setMeta(t.log.meta(0, 0));
    body.replaceChildren(emptyState({ title: t.log.emptyTitle, text: t.log.emptyText }));
    return;
  }

  const tbody = h("tbody", { class: "stagger" });
  const headerCells = COLUMNS.map((column) => {
    const button = h("button", { class: "sort-btn", type: "button", on: { click: () => toggleSort(column.key) } },
      h("span", { text: column.label() }), icon("sort"));
    const th = h("th", { scope: "col", class: column.numeric ? "col-num" : null }, button);
    th.button = button;
    th.column = column;
    return th;
  });
  const table = h("table", { class: "table" },
    h("caption", { class: "visually-hidden", text: t.log.caption }),
    h("thead", {}, h("tr", {}, headerCells, h("th", { scope: "col", class: "col-actions" }, h("span", { class: "visually-hidden", text: t.log.colActions })))),
    tbody);

  const empty = h("div", { hidden: true });
  const count = h("p", { class: "result-count", role: "status" });
  const toolbar = buildToolbar({ rows, authors, themes, onChange: update });

  body.replaceChildren(toolbar, h("div", { class: "table-wrap" }, table), empty);

  function toggleSort(key) {
    sort = sort.key === key
      ? { key, direction: sort.direction === "ascending" ? "descending" : "ascending" }
      : { key, direction: key === "yearRead" || key === "grade" ? "descending" : "ascending" };
    update();
  }

  function update() {
    const visible = sortRows(applyFilters(rows, filters), sort);
    head.setMeta(t.log.meta(visible.length, rows.length));
    count.textContent = t.log.meta(visible.length, rows.length);

    headerCells.forEach((th) => {
      const active = th.column.key === sort.key;
      if (active) th.setAttribute("aria-sort", sort.direction);
      else th.removeAttribute("aria-sort");
      th.button.setAttribute("aria-label", t.log.sortBy(th.column.label()));
    });

    tbody.replaceChildren(...visible.map((row) => rowElement(row, refresh)));
    table.closest(".table-wrap").hidden = visible.length === 0;
    empty.hidden = visible.length > 0;
    empty.replaceChildren(emptyState({
      title: t.log.noMatchTitle,
      text: t.log.noMatchText,
      action: h("button", { class: "btn btn--secondary", type: "button", text: t.log.clear, on: { click: () => { filters = { ...EMPTY_FILTERS }; refresh(); } } }),
    }));
  }

  toolbar.append(count);
  update();
}

function rowElement(row, refresh) {
  const book = row.book ?? { id: row.reading.bookId, title: row.title };
  return h("tr", {},
    h("td", { class: "cell-main cell-with-cover", "data-label": t.log.colTitle },
      cover({ title: row.title, coverUrl: row.reading.coverUrl, size: "xs" }),
      h("span", {},
        h("span", { class: "cell-title", text: row.title }),
        attentionMarks(row.flags))),
    h("td", { "data-label": t.log.colAuthors, text: joinNames(row.authors) }),
    h("td", { "data-label": t.log.colStatus }, ribbon(row.status)),
    h("td", { class: "col-num", "data-label": t.log.colYear, text: dash(row.yearRead) }),
    h("td", { class: "col-num", "data-label": t.log.colGrade, text: formatGrade(row.grade) }),
    h("td", { class: "col-actions" },
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.log.editReading(row.title), on: {
        click: () => openReadingForm({ book, reading: row.reading, onSaved: refresh }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.log.openBook(row.title), on: {
        click: () => openBookDetails({ bookId: book.id, onChanged: refresh }),
      } }, icon("open"))),
  );
}

function buildToolbar({ rows, authors, themes, onChange }) {
  const set = (key) => (event) => {
    filters = { ...filters, [key]: event.target.type === "checkbox" ? event.target.checked : event.target.value };
    syncClear();
    onChange();
  };

  const search = input({ type: "search", placeholder: t.log.searchPlaceholder, value: filters.q, autocomplete: "off" });
  search.addEventListener("input", debounce(set("q"), 150));

  const status = select({ options: STATUSES.map((s) => ({ value: s, label: t.status[s] })), empty: t.log.any, value: filters.status, on: { change: set("status") } });
  const year = select({ options: yearsRead(rows).map(String), empty: t.log.any, value: filters.yearRead, on: { change: set("yearRead") } });
  const author = select({
    options: [...authors].sort((a, b) => compareText(a.name, b.name)).map((a) => ({ value: a.id, label: a.name })),
    empty: t.log.any, value: filters.authorId, on: { change: set("authorId") },
  });
  const form = select({ options: FORMS, empty: t.log.any, value: filters.form, on: { change: set("form") } });
  const theme = select({
    options: [...themes].sort((a, b) => compareText(a.name, b.name)).map((x) => ({ value: x.id, label: x.name })),
    empty: t.log.any, value: filters.themeId, on: { change: set("themeId") },
  });
  const attention = h("input", { type: "checkbox", checked: filters.attention, on: { change: set("attention") } });

  const clearButton = h("button", { class: "btn btn--ghost", type: "button", text: t.log.clear, on: {
    click: () => {
      filters = { ...EMPTY_FILTERS };
      search.value = "";
      [status, year, author, form, theme].forEach((s) => { s.value = ""; });
      attention.checked = false;
      syncClear();
      onChange();
      search.focus();
    },
  } });
  // on narrow screens the filters fold behind a button that shows how many are active
  const filterRow = h("div", { class: "toolbar__row toolbar__filters", id: uid("log-filters") });
  const filtersToggle = h("button", { class: "btn btn--secondary toolbar__filters-toggle", type: "button", "aria-expanded": "false", "aria-controls": filterRow.id });
  filtersToggle.addEventListener("click", () => {
    const open = filterRow.classList.toggle("is-open");
    filtersToggle.setAttribute("aria-expanded", String(open));
  });

  const syncClear = () => {
    clearButton.hidden = !hasActiveFilters(filters);
    const selects = ["status", "yearRead", "authorId", "form", "themeId"].filter((key) => filters[key]).length;
    filtersToggle.replaceChildren(icon("chevron"), t.log.filtersActive(selects));
  };
  syncClear();

  filterRow.append(
      field({ name: "status", label: t.log.status, control: status }),
      field({ name: "yearRead", label: t.log.yearRead, control: year }),
      field({ name: "authorId", label: t.log.author, control: author }),
      field({ name: "form", label: t.log.form, control: form }),
      field({ name: "themeId", label: t.log.theme, control: theme }),
      clearButton);

  return h("div", { class: "toolbar" },
    h("div", { class: "toolbar__row" },
      h("div", { class: "toolbar__search" }, field({ name: "q", label: t.log.search, control: search })),
      filtersToggle,
      h("label", { class: "toolbar__toggle" }, attention, t.attention.filter)),
    filterRow,
  );
}

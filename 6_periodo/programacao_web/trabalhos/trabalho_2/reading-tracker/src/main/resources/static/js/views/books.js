// Books (FR-02, FR-03): a grid of covers (or a list) with search, details with readings, edit and delete.

import { clear, h, icon } from "../dom.js";
import { t } from "../strings.js";
import { STATUSES, bookAttentionFlags } from "../domain.js";
import { getAuthors, getBooks, getReadings } from "../store.js";
import { compareText, dash, debounce, formatYear, joinNames, normalize } from "../utils.js";
import { field, input } from "../ui/form.js";
import { attentionMarks, emptyState, errorState, pageHead, ribbon, skeleton } from "../ui/page.js";
import { cover } from "../ui/cover.js";
import { openBookForm } from "../forms/book-form.js";
import { deleteBookWithConfirmation, openBookDetails } from "../forms/book-details.js";

let query = "";
let layout = "grid";   // "grid" (covers) or "list"; kept while the app is open
let statusFilter = "";  // "" = all, a status, or NO_READINGS
const NO_READINGS = "none";

export async function renderBooks(container, { refresh }) {
  const head = pageHead({ eyebrow: t.books.eyebrow, title: t.books.title, addBook: true });
  const body = h("div", {}, skeleton(8));
  clear(container).append(head, body);

  let books;
  let authors;
  let readings;
  try {
    [books, authors, readings] = await Promise.all([getBooks(), getAuthors(), getReadings()]);
  } catch (error) {
    body.replaceChildren(errorState(error, refresh));
    return;
  }

  head.setMeta(t.books.meta(books.length));
  if (!books.length) {
    body.replaceChildren(emptyState({ title: t.books.emptyTitle, text: t.books.emptyText }));
    return;
  }

  const authorName = new Map(authors.map((a) => [a.id, a.name]));
  const readingsPerBook = readings.reduce((map, r) => map.set(r.bookId, (map.get(r.bookId) ?? 0) + 1), new Map());
  // status of a book = status of its most recent reading
  const latestStatus = new Map();
  [...readings].sort((a, b) => a.id - b.id).forEach((r) => latestStatus.set(r.bookId, r.status));
  const items = books
    .map((book) => {
      const names = book.authorIds.map((id) => authorName.get(id)).filter(Boolean);
      return {
        book, names, readings: readingsPerBook.get(book.id) ?? 0, status: latestStatus.get(book.id) ?? null,
        search: normalize([book.title, ...names].join(" ")),
      };
    })
    .sort((a, b) => compareText(a.book.title, b.book.title));

  const search = input({ type: "search", placeholder: t.books.searchPlaceholder, value: query, autocomplete: "off" });
  const tbody = h("tbody", { class: "stagger" });
  const tableWrap = h("div", { class: "table-wrap" }, h("table", { class: "table" },
    h("thead", {}, h("tr", {},
      h("th", { scope: "col", text: t.books.colTitle }),
      h("th", { scope: "col", class: "col-num", text: t.books.colYear }),
      h("th", { scope: "col", text: t.books.colForm }),
      h("th", { scope: "col", class: "col-num", text: t.books.colReadings }),
      h("th", { scope: "col", text: t.books.colStatus }),
      h("th", { scope: "col", class: "col-actions" }, h("span", { class: "visually-hidden", text: t.log.colActions })))),
    tbody));
  const grid = h("ul", { class: "book-grid list-plain stagger" });
  const noMatch = emptyState({ title: t.books.noMatchTitle });
  const count = h("p", { class: "result-count", role: "status" });

  // grid / list switch (two toggle buttons)
  const toggles = [["grid", "grid", t.books.viewGrid], ["list", "list", t.books.viewList]].map(([value, iconName, label]) => {
    const button = h("button", { class: "segmented__option", type: "button", "aria-pressed": String(layout === value) }, icon(iconName), label);
    button.addEventListener("click", () => {
      layout = value;
      toggles.forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
      update();
    });
    return button;
  });

  function update() {
    const q = normalize(query);
    const visible = items.filter((item) => (!q || item.search.includes(q))
      && (!statusFilter || (statusFilter === NO_READINGS ? item.status === null : item.status === statusFilter)));
    const asGrid = layout === "grid";
    if (asGrid) grid.replaceChildren(...visible.map((item) => bookCard(item, refresh)));
    else tbody.replaceChildren(...visible.map((item) => bookRow(item, refresh)));
    grid.hidden = !asGrid || !visible.length;
    tableWrap.hidden = asGrid || !visible.length;
    noMatch.hidden = Boolean(visible.length);
    count.textContent = t.books.meta(visible.length);
  }

  // status pills (one pressed at a time)
  const pills = [["", t.books.all], ...STATUSES.map((s) => [s, t.status[s]]), [NO_READINGS, t.books.noReadings]].map(([value, label]) => {
    const pill = h("button", { class: "pill", type: "button", "aria-pressed": String(statusFilter === value), text: label });
    pill.addEventListener("click", () => {
      statusFilter = value;
      pills.forEach((p) => p.setAttribute("aria-pressed", String(p === pill)));
      update();
    });
    return pill;
  });

  search.addEventListener("input", debounce(() => { query = search.value; update(); }, 150));
  body.replaceChildren(
    h("div", { class: "toolbar" },
      h("div", { class: "toolbar__row" },
        h("div", { class: "toolbar__search" }, field({ name: "q", label: t.books.search, control: search })),
        h("div", { class: "segmented", role: "group", "aria-label": t.books.viewAs }, toggles)),
      h("div", { class: "pills", role: "group", "aria-label": t.books.statusFilter }, pills)),
    count, grid, tableWrap, noMatch);
  update();
}

function bookCard({ book, names, readings, status }, refresh) {
  const flags = bookAttentionFlags(book);
  return h("li", { class: "book-card" },
    h("button", { class: "book-card__open", type: "button", on: { click: () => openBookDetails({ bookId: book.id, onChanged: refresh }) } },
      cover({ title: book.title, authors: names, coverUrl: book.coverUrl, size: "md", status }),
      h("span", { class: "book-card__title", text: book.title }),
      h("span", { class: "book-card__author", text: joinNames(names) }),
      h("span", { class: "book-card__year num", text: formatYear(book.publicationYear) }),
      status ? h("span", { class: "visually-hidden", text: t.status[status] }) : null),
    h("div", { class: "book-card__foot" },
      attentionMarks(flags),
      h("div", { class: "book-card__actions" },
        h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.edit}: ${book.title}`, on: {
          click: () => openBookForm({ book, onSaved: refresh }),
        } }, icon("edit")),
        h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.delete}: ${book.title}`, on: {
          click: async () => { if (await deleteBookWithConfirmation(book, readings)) refresh(); },
        } }, icon("trash")))),
  );
}

function bookRow({ book, names, readings, status }, refresh) {
  return h("tr", {},
    h("td", { class: "cell-main cell-with-cover", "data-label": t.books.colTitle },
      cover({ title: book.title, coverUrl: book.coverUrl, size: "xs" }),
      h("span", {},
        h("button", { class: "link-button cell-title", type: "button", text: book.title, on: {
          click: () => openBookDetails({ bookId: book.id, onChanged: refresh }),
        } }),
        h("span", { class: "cell-sub", text: joinNames(names) }),
        attentionMarks(bookAttentionFlags(book)))),
    h("td", { class: "col-num", "data-label": t.books.colYear, text: formatYear(book.publicationYear) }),
    h("td", { "data-label": t.books.colForm, text: dash(book.form) }),
    h("td", { class: "col-num", "data-label": t.books.colReadings, text: String(readings) }),
    h("td", { "data-label": t.books.colStatus }, status ? ribbon(status) : h("span", { class: "muted", text: t.app.missing })),
    h("td", { class: "col-actions" },
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.edit}: ${book.title}`, on: {
        click: () => openBookForm({ book, onSaved: refresh }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.delete}: ${book.title}`, on: {
        click: async () => { if (await deleteBookWithConfirmation(book, readings)) refresh(); },
      } }, icon("trash"))),
  );
}

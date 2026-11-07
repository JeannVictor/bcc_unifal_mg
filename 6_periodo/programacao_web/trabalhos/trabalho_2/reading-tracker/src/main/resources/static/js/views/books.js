// Books (FR-02, FR-03): list with search, details with readings, edit and delete.

import { clear, h, icon } from "../dom.js";
import { t } from "../strings.js";
import { bookAttentionFlags } from "../domain.js";
import { getAuthors, getBooks, getReadings } from "../store.js";
import { compareText, dash, debounce, formatYear, joinNames, normalize } from "../utils.js";
import { field, input } from "../ui/form.js";
import { attentionMarks, emptyState, errorState, pageHead, skeleton } from "../ui/page.js";
import { openBookForm } from "../forms/book-form.js";
import { deleteBookWithConfirmation, openBookDetails } from "../forms/book-details.js";

let query = "";

export async function renderBooks(container, { refresh }) {
  const head = pageHead({ title: t.books.title });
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
  const items = books
    .map((book) => {
      const names = book.authorIds.map((id) => authorName.get(id)).filter(Boolean);
      return { book, names, readings: readingsPerBook.get(book.id) ?? 0, search: normalize([book.title, ...names].join(" ")) };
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
      h("th", { scope: "col", class: "col-actions" }, h("span", { class: "visually-hidden", text: t.log.colActions })))),
    tbody));
  const noMatch = emptyState({ title: t.books.noMatchTitle });
  const count = h("p", { class: "result-count", role: "status" });

  function update() {
    const q = normalize(query);
    const visible = items.filter((item) => !q || item.search.includes(q));
    tbody.replaceChildren(...visible.map((item) => bookRow(item, refresh)));
    tableWrap.hidden = !visible.length;
    noMatch.hidden = Boolean(visible.length);
    count.textContent = t.books.meta(visible.length);
  }

  search.addEventListener("input", debounce(() => { query = search.value; update(); }, 150));
  body.replaceChildren(
    h("div", { class: "toolbar" }, h("div", { class: "toolbar__row" },
      h("div", { class: "toolbar__search" }, field({ name: "q", label: t.books.search, control: search })), count)),
    tableWrap, noMatch);
  update();
}

function bookRow({ book, names, readings }, refresh) {
  return h("tr", {},
    h("td", { class: "cell-main", "data-label": t.books.colTitle },
      h("button", { class: "link-button cell-title", type: "button", text: book.title, on: {
        click: () => openBookDetails({ bookId: book.id, onChanged: refresh }),
      } }),
      h("span", { class: "cell-sub", text: joinNames(names) }),
      attentionMarks(bookAttentionFlags(book))),
    h("td", { class: "col-num", "data-label": t.books.colYear, text: formatYear(book.publicationYear) }),
    h("td", { "data-label": t.books.colForm, text: dash(book.form) }),
    h("td", { class: "col-num", "data-label": t.books.colReadings, text: String(readings) }),
    h("td", { class: "col-actions" },
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.edit}: ${book.title}`, on: {
        click: () => openBookForm({ book, onSaved: refresh }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.delete}: ${book.title}`, on: {
        click: async () => { if (await deleteBookWithConfirmation(book, readings)) refresh(); },
      } }, icon("trash"))),
  );
}

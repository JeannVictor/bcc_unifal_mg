// Authors (FR-01): list with search, add, edit and delete (an author linked to books cannot be deleted).

import { clear, h, icon } from "../dom.js";
import { t } from "../strings.js";
import { deleteAuthor, getAuthors, getBooks, getCountries } from "../store.js";
import { compareText, debounce, formatDate, normalize } from "../utils.js";
import { alertDialog, confirmDialog } from "../ui/dialog.js";
import { field, input } from "../ui/form.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";
import { toast, toastError } from "../ui/toast.js";
import { openAuthorForm } from "../forms/author-form.js";

let query = "";

export async function renderAuthors(container, { refresh }) {
  const add = h("button", { class: "btn btn--secondary", type: "button", on: { click: () => openAuthorForm({ onSaved: refresh }) } },
    icon("plus"), t.authors.add);
  const head = pageHead({ title: t.authors.title, actions: [add] });
  const body = h("div", {}, skeleton(8));
  clear(container).append(head, body);

  let authors;
  let countries;
  let books;
  try {
    [authors, countries, books] = await Promise.all([getAuthors(), getCountries(), getBooks()]);
  } catch (error) {
    body.replaceChildren(errorState(error, refresh));
    return;
  }

  head.setMeta(t.authors.meta(authors.length));
  if (!authors.length) {
    body.replaceChildren(emptyState({ title: t.authors.emptyTitle, text: t.authors.emptyText }));
    return;
  }

  const countryName = new Map(countries.map((c) => [c.id, c.name]));
  const booksPerAuthor = new Map();
  books.forEach((book) => book.authorIds.forEach((id) => booksPerAuthor.set(id, (booksPerAuthor.get(id) ?? 0) + 1)));
  const items = [...authors].sort((a, b) => compareText(a.name, b.name));

  const search = input({ type: "search", placeholder: t.authors.searchPlaceholder, value: query, autocomplete: "off" });
  const tbody = h("tbody", { class: "stagger" });
  const tableWrap = h("div", { class: "table-wrap" }, h("table", { class: "table" },
    h("thead", {}, h("tr", {},
      h("th", { scope: "col", text: t.authors.colName }),
      h("th", { scope: "col", text: t.authors.colCountry }),
      h("th", { scope: "col", text: t.authors.colBorn }),
      h("th", { scope: "col", text: t.authors.colDied }),
      h("th", { scope: "col", class: "col-num", text: t.authors.colBooks }),
      h("th", { scope: "col", class: "col-actions" }, h("span", { class: "visually-hidden", text: t.log.colActions })))),
    tbody));
  const noMatch = emptyState({ title: t.authors.noMatchTitle });
  const count = h("p", { class: "result-count", role: "status" });

  function update() {
    const q = normalize(query);
    const visible = items.filter((author) => !q || normalize(author.name).includes(q));
    tbody.replaceChildren(...visible.map((author) => authorRow(author, {
      country: countryName.get(author.countryId) ?? t.app.missing,
      books: booksPerAuthor.get(author.id) ?? 0,
      refresh,
    })));
    tableWrap.hidden = !visible.length;
    noMatch.hidden = Boolean(visible.length);
    count.textContent = t.authors.meta(visible.length);
  }

  search.addEventListener("input", debounce(() => { query = search.value; update(); }, 150));
  body.replaceChildren(
    h("div", { class: "toolbar" }, h("div", { class: "toolbar__row" },
      h("div", { class: "toolbar__search" }, field({ name: "q", label: t.authors.search, control: search })), count)),
    tableWrap, noMatch);
  update();
}

function authorRow(author, { country, books, refresh }) {
  async function remove() {
    const ok = await confirmDialog({
      title: t.authors.deleteTitle,
      message: t.authors.deleteMessage(author.name),
      confirmLabel: t.authors.deleteConfirm,
      danger: true,
    });
    if (!ok) return;
    try {
      await deleteAuthor(author.id);
    } catch (error) {
      // 409: the API names the books linked to this author
      if (error.status === 409) await alertDialog({ title: t.authors.cannotDelete, message: error.message });
      else toastError(error.message);
      return;
    }
    toast(t.authors.deleted);
    refresh();
  }

  return h("tr", {},
    h("td", { class: "cell-main", "data-label": t.authors.colName }, h("span", { class: "cell-title", text: author.name })),
    h("td", { "data-label": t.authors.colCountry, text: country }),
    h("td", { class: "num", "data-label": t.authors.colBorn, text: formatDate(author.birthDate) }),
    h("td", { class: "num", "data-label": t.authors.colDied, text: formatDate(author.deathDate) }),
    h("td", { class: "col-num", "data-label": t.authors.colBooks, text: String(books) }),
    h("td", { class: "col-actions" },
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.edit}: ${author.name}`, on: {
        click: () => openAuthorForm({ author, onSaved: refresh }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.delete}: ${author.name}`, on: { click: remove } }, icon("trash"))),
  );
}

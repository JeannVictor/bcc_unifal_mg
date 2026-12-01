// Authors (FR-01): cards with search, add, edit and delete (an author linked to books cannot be deleted).

import { clear, h, icon } from "../dom.js";
import { t } from "../strings.js";
import { deleteAuthor, getAuthors, getBooks, getCountries } from "../store.js";
import { compareText, debounce, normalize } from "../utils.js";
import { alertDialog, confirmDialog } from "../ui/dialog.js";
import { field, input } from "../ui/form.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";
import { toast, toastError } from "../ui/toast.js";
import { openAuthorForm } from "../forms/author-form.js";

let query = "";

const TONES = 6;

/** "Machado de Assis" -> "MA" (first and last name, skipping "de", "da"...). */
export function initials(name) {
  const parts = String(name).split(/\s+/).filter((p) => p && p[0] === p[0].toUpperCase());
  const chosen = parts.length > 1 ? [parts[0], parts[parts.length - 1]] : [parts[0] ?? name];
  return chosen.map((p) => p[0]).join("").toUpperCase();
}

function toneOf(name) {
  let hash = 0;
  for (const char of String(name)) hash = (hash * 31 + char.codePointAt(0)) >>> 0;
  return String((hash % TONES) + 1);
}

/** "1839–1908", "1979–" (alive) or "—" without dates. */
function lifespan(author) {
  const year = (iso) => (iso ? iso.slice(0, 4) : null);
  const born = year(author.birthDate);
  const died = year(author.deathDate);
  if (!born && !died) return t.app.missing;
  return `${born ?? "?"}–${died ?? ""}`;
}

export async function renderAuthors(container, { refresh }) {
  const add = h("button", { class: "btn btn--secondary", type: "button", on: { click: () => openAuthorForm({ onSaved: refresh }) } },
    icon("plus"), t.authors.add);
  const head = pageHead({ eyebrow: t.books.eyebrow, title: t.authors.title, actions: [add] });
  const body = h("div", {}, skeleton(6));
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
  const grid = h("ul", { class: "author-grid list-plain stagger" });
  const noMatch = emptyState({ title: t.authors.noMatchTitle });
  const count = h("p", { class: "result-count", role: "status" });

  function update() {
    const q = normalize(query);
    const visible = items.filter((author) => !q || normalize(author.name).includes(q));
    grid.replaceChildren(...visible.map((author) => authorCard(author, {
      country: countryName.get(author.countryId) ?? null,
      books: booksPerAuthor.get(author.id) ?? 0,
      refresh,
    })));
    grid.hidden = !visible.length;
    noMatch.hidden = Boolean(visible.length);
    count.textContent = t.authors.meta(visible.length);
  }

  search.addEventListener("input", debounce(() => { query = search.value; update(); }, 150));
  body.replaceChildren(
    h("div", { class: "toolbar" }, h("div", { class: "toolbar__row" },
      h("div", { class: "toolbar__search" }, field({ name: "q", label: t.authors.search, control: search })), count)),
    grid, noMatch);
  update();
}

function authorCard(author, { country, books, refresh }) {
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

  return h("li", { class: "author-card" },
    h("span", { class: "author-card__avatar", dataset: { tone: toneOf(author.name) }, "aria-hidden": "true", text: initials(author.name) }),
    h("div", { class: "author-card__text" },
      h("h2", { class: "author-card__name", text: author.name }),
      h("p", { class: "author-card__meta", text: [lifespan(author), t.authors.booksCount(books)].join(" · ") }),
      h("p", { class: "author-card__country", text: country ?? t.authors.noCountry })),
    h("div", { class: "author-card__actions" },
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.edit}: ${author.name}`, on: {
        click: () => openAuthorForm({ author, onSaved: refresh }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": `${t.app.delete}: ${author.name}`, on: { click: remove } }, icon("trash"))),
  );
}

// Wishlist (FR-09): readings with status Want to read, by priority, with who recommended each book.

import { clear, h, icon } from "../dom.js";
import { t } from "../strings.js";
import { STATUS } from "../domain.js";
import { getWishlist, saveReading } from "../store.js";
import { dash, joinNames } from "../utils.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";
import { cover } from "../ui/cover.js";
import { toast, toastError } from "../ui/toast.js";
import { openReadingForm } from "../forms/reading-form.js";
import { openBookDetails } from "../forms/book-details.js";

export async function renderWishlist(container, { refresh }) {
  const head = pageHead({ eyebrow: t.wishlist.eyebrow, title: t.wishlist.title, addBook: true });
  const body = h("div", {}, skeleton(5));
  clear(container).append(head, body);

  let wishlist;
  try {
    wishlist = await getWishlist();   // already sorted by the API: High, Medium, Low, none; then title
  } catch (error) {
    body.replaceChildren(errorState(error, refresh));
    return;
  }

  head.setMeta(t.wishlist.meta(wishlist.length));
  if (!wishlist.length) {
    body.replaceChildren(emptyState({ title: t.wishlist.emptyTitle, text: t.wishlist.emptyText }));
    return;
  }

  body.replaceChildren(h("ol", { class: "wish-list list-plain stagger" }, wishlist.map((reading) => wishItem(reading, refresh))));
}

function wishItem(reading, refresh) {
  const book = { id: reading.bookId, title: reading.bookTitle };

  // FR-04: leaving Want to read keeps recommendation and notes and clears the priority
  async function startReading() {
    try {
      await saveReading(book.id, {
        id: reading.id,
        status: STATUS.READING,
        yearRead: null,
        grade: null,
        recommendedBy: reading.recommendedBy,
        priority: null,
        notes: reading.notes,
      });
    } catch (error) {
      toastError(error.message);
      return;
    }
    toast(t.wishlist.started);
    refresh();
  }

  return h("li", { class: "wish-card", dataset: { priority: reading.priority ?? "none" } },
    cover({ title: reading.bookTitle, authors: reading.authorNames, coverUrl: reading.coverUrl, size: "sm" }),
    h("div", { class: "wish-card__priority" },
      h("span", { class: "wish-card__priority-label", text: t.wishlist.priority }),
      h("strong", { text: reading.priority ? t.priority[reading.priority] : t.wishlist.noPriority })),
    h("div", { class: "wish-card__main" },
      h("h2", { class: "wish-card__title", text: reading.bookTitle }),
      h("p", { class: "muted", text: joinNames(reading.authorNames) }),
      h("p", { class: "wish-card__rec" },
        h("span", { class: "muted", text: `${t.wishlist.recommendedBy}: ` }),
        h("span", { text: dash(reading.recommendedBy) })),
      reading.notes ? h("p", { class: "reading-item__notes", text: reading.notes }) : null),
    h("div", { class: "btn-row wish-card__actions" },
      h("button", { class: "btn btn--secondary", type: "button", on: { click: startReading } }, icon("play"), t.wishlist.startReading),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.log.editReading(reading.bookTitle), on: {
        click: () => openReadingForm({ book, reading, onSaved: refresh }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.log.openBook(reading.bookTitle), on: {
        click: () => openBookDetails({ bookId: book.id, onChanged: refresh }),
      } }, icon("open"))),
  );
}

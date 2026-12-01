// Book details with its readings (FR-03): add, edit, delete readings, read again, edit or delete the book.

import { h, icon } from "../dom.js";
import { t } from "../strings.js";
import { STATUS } from "../domain.js";
import { deleteBook, deleteReading, getAuthors, getBook, getBookReadings, getThemes } from "../store.js";
import { dash, formatGrade, formatYear, joinNames } from "../utils.js";
import { confirmDialog, openDialog } from "../ui/dialog.js";
import { attentionMarks, ribbon } from "../ui/page.js";
import { cover } from "../ui/cover.js";
import { toast, toastError } from "../ui/toast.js";
import { bookAttentionFlags } from "../domain.js";
import { openBookForm } from "./book-form.js";
import { openReadingForm } from "./reading-form.js";

/** Asks for confirmation (saying how many readings go too) and deletes the book. Resolves true when deleted. */
export async function deleteBookWithConfirmation(book, readingsCount) {
  const ok = await confirmDialog({
    title: t.books.deleteTitle,
    message: t.books.deleteMessage(book.title, readingsCount),
    confirmLabel: t.books.deleteConfirm,
    danger: true,
  });
  if (!ok) return false;
  try {
    await deleteBook(book.id);
  } catch (error) {
    toastError(error.message);
    return false;
  }
  toast(t.books.deleted);
  return true;
}

export async function deleteReadingWithConfirmation(reading, bookTitle) {
  const ok = await confirmDialog({
    title: t.reading.deleteTitle,
    message: t.reading.deleteMessage(bookTitle),
    confirmLabel: t.reading.deleteConfirm,
    danger: true,
  });
  if (!ok) return false;
  try {
    await deleteReading(reading.id);
  } catch (error) {
    toastError(error.message);
    return false;
  }
  toast(t.reading.deleted);
  return true;
}

export async function openBookDetails({ bookId, onChanged = () => {} }) {
  const content = h("div", { class: "book-details" });
  const ui = openDialog({ title: t.books.details, body: content });
  let changed = false;
  ui.closed.then(() => { if (changed) onChanged(); });

  const markChanged = () => {
    changed = true;
    load();
  };

  async function load() {
    let book;
    let readings;
    let authors;
    let themes;
    try {
      [book, readings, authors, themes] = await Promise.all([getBook(bookId), getBookReadings(bookId), getAuthors(), getThemes()]);
    } catch (error) {
      if (error.status === 404) {
        ui.close();
        return;
      }
      content.replaceChildren(h("p", { class: "form-alert", text: error.message }));
      return;
    }
    const authorNames = book.authorIds.map((id) => authors.find((a) => a.id === id)?.name).filter(Boolean);
    const themeNames = book.themeIds.map((id) => themes.find((x) => x.id === id)?.name).filter(Boolean);
    const classification = [book.form, book.mode, book.content].filter(Boolean).join(", ");

    const addReading = h("button", { class: "btn btn--primary", type: "button", on: {
      click: () => openReadingForm({ book, onSaved: markChanged }),
    } }, icon("plus"), t.books.addReading);
    const edit = h("button", { class: "btn btn--secondary", type: "button", on: {
      click: () => openBookForm({ book, onSaved: markChanged }),
    } }, icon("edit"), t.app.edit);
    const remove = h("button", { class: "btn btn--ghost", type: "button", on: {
      click: async () => {
        if (await deleteBookWithConfirmation(book, readings.length)) {
          changed = true;
          ui.close();
        }
      },
    } }, icon("trash"), t.app.delete);

    content.replaceChildren(
      h("div", { class: "book-details__top" },
      cover({ title: book.title, authors: authorNames, coverUrl: book.coverUrl, size: "lg", alt: t.books.coverOf(book.title) }),
      h("div", { class: "book-details__info" },
      h("header", { class: "book-details__head" },
        h("h3", { class: "book-details__title", text: book.title }),
        h("p", { class: "muted", text: joinNames(authorNames) }),
        attentionMarks(bookAttentionFlags(book))),
      h("dl", { class: "dl" },
        h("dt", { text: t.books.published }), h("dd", { class: "num", text: formatYear(book.publicationYear) }),
        h("dt", { text: t.books.classification }), h("dd", { text: dash(classification) }),
        h("dt", { text: t.books.fieldThemes }), h("dd", { text: joinNames(themeNames) })),
      h("div", { class: "btn-row" }, edit, remove))),
      h("section", { class: "book-details__readings", "aria-labelledby": "book-readings-title" },
        h("div", { class: "card__head" }, h("h3", { id: "book-readings-title", text: t.books.readings }), addReading),
        readings.length
          ? h("ul", { class: "reading-list list-plain stagger" }, readings.map((reading) => readingItem(book, reading, markChanged)))
          : h("p", { class: "muted", text: t.books.noReadings })),
    );
  }

  await load();
  return ui.closed;
}

function readingItem(book, reading, onChanged) {
  const facts = [
    reading.yearRead !== null ? `${t.reading.yearRead}: ${reading.yearRead}` : null,
    reading.grade !== null ? `${t.reading.grade}: ${formatGrade(reading.grade)}` : null,
    reading.priority ? `${t.reading.priority}: ${t.priority[reading.priority]}` : null,
    reading.recommendedBy ? `${t.reading.recommendedBy}: ${reading.recommendedBy}` : null,
  ].filter(Boolean);

  return h("li", { class: "reading-item" },
    h("div", { class: "reading-item__main" },
      ribbon(reading.status),
      h("p", { class: "reading-item__facts", text: facts.length ? facts.join("; ") : t.app.missing }),
      reading.notes ? h("p", { class: "reading-item__notes", text: reading.notes }) : null),
    h("div", { class: "btn-row" },
      reading.status === STATUS.READ
        ? h("button", { class: "btn btn--ghost", type: "button", on: { click: () => openReadingForm({ book, onSaved: onChanged }) } }, icon("reread"), t.books.readAgain)
        : null,
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.reading.editTitle(book.title), on: {
        click: () => openReadingForm({ book, reading, onSaved: onChanged }),
      } }, icon("edit")),
      h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.reading.deleteConfirm, on: {
        click: async () => { if (await deleteReadingWithConfirmation(reading, book.title)) onChanged(); },
      } }, icon("trash"))),
  );
}

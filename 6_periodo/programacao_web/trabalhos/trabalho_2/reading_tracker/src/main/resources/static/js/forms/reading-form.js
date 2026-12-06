// Add or edit one reading of a book (FR-03, FR-04, FR-06).

import { h } from "../dom.js";
import { t } from "../strings.js";
import { STATUS } from "../domain.js";
import { getBook, saveReading } from "../store.js";
import { hasErrors } from "../validation.js";
import { openDialog } from "../ui/dialog.js";
import { apiErrorsToFields, showErrors, withBusy } from "../ui/form.js";
import { toast, toastError } from "../ui/toast.js";
import { createReadingFields } from "./reading-fields.js";

/**
 * @param book the book ({ id, title, publicationYear }); without publicationYear the book is loaded first
 * @param reading the reading to edit, or null for a new one
 * @param onSaved called after a successful save
 */
export async function openReadingForm({ book, reading = null, onSaved = () => {} }) {
  if (!("publicationYear" in book)) {
    try {
      book = await getBook(book.id);   // needed for "year read not before publication year"
    } catch (error) {
      toastError(error.message);
      return undefined;
    }
  }
  const fields = createReadingFields({ initial: reading ?? {}, getPublicationYear: () => book.publicationYear });

  // FR-04: a second reading is a new record, never a status change of the finished one
  const reread = reading?.status === STATUS.READ
    ? h("div", { class: "note note--quiet reread" },
      h("p", { text: t.reading.rereadNote }),
      h("button", { class: "btn btn--secondary", type: "button", text: t.books.readAgain, on: {
        click: () => {
          ui.close();
          openReadingForm({ book, onSaved });
        },
      } }))
    : null;

  const form = h("form", { class: "form", novalidate: true }, reread, fields.element);
  const cancel = h("button", { class: "btn btn--secondary", type: "button", text: t.app.cancel });
  const save = h("button", { class: "btn btn--primary", type: "submit", text: t.app.save });
  save.setAttribute("form", (form.id = `reading-form-${Date.now()}`));

  const ui = openDialog({
    title: reading ? t.reading.editTitle(book.title) : t.reading.addTitle(book.title),
    body: form,
    actions: [cancel, save],
    dismissible: false,
  });
  cancel.addEventListener("click", () => ui.close());
  fields.focus();

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const errors = fields.validate();
    if (hasErrors(errors)) {
      showErrors(form, errors);
      return;
    }
    await withBusy(save, async () => {
      try {
        await saveReading(book.id, { id: reading?.id, ...fields.payload() });
      } catch (error) {
        if (error.status === 400) showErrors(form, apiErrorsToFields(error));
        else toastError(error.message);
        return;
      }
      ui.close(true);
      toast(reading ? t.reading.updated : t.reading.created);
      onSaved();
    });
  });

  return ui.closed;
}

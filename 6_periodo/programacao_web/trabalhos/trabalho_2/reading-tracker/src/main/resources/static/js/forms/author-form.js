// Add or edit an author (FR-01).

import { h } from "../dom.js";
import { t } from "../strings.js";
import { getAuthors, getCountries, saveAuthor } from "../store.js";
import { hasErrors, validateAuthor } from "../validation.js";
import { compareText, todayIso } from "../utils.js";
import { openDialog } from "../ui/dialog.js";
import { apiErrorsToFields, field, input, select, showErrors, withBusy } from "../ui/form.js";
import { toast, toastError } from "../ui/toast.js";

export async function openAuthorForm({ author = null, onSaved = () => {} } = {}) {
  let countries;
  let authors;
  try {
    [countries, authors] = await Promise.all([getCountries(), getAuthors()]);
  } catch (error) {
    toastError(error.message);
    return;
  }

  const name = input({ value: author?.name ?? "", autocomplete: "off", required: true });
  const country = select({
    options: [...countries].sort((a, b) => compareText(a.name, b.name)).map((c) => ({ value: c.id, label: c.name })),
    empty: t.authors.noCountry,
    value: author?.countryId ?? "",
  });
  const birthDate = input({ type: "date", value: author?.birthDate ?? "", max: todayIso() });
  const deathDate = input({ type: "date", value: author?.deathDate ?? "", max: todayIso() });

  const form = h("form", { class: "form", novalidate: true, id: `author-form-${Date.now()}` },
    field({ name: "name", label: t.authors.name, control: name }),
    field({ name: "countryId", label: t.authors.country, control: country, optional: true }),
    h("div", { class: "form__grid form__grid--2" },
      field({ name: "birthDate", label: t.authors.birthDate, control: birthDate, optional: true }),
      field({ name: "deathDate", label: t.authors.deathDate, control: deathDate, optional: true })),
  );

  const cancel = h("button", { class: "btn btn--secondary", type: "button", text: t.app.cancel });
  const save = h("button", { class: "btn btn--primary", type: "submit", form: form.id, text: t.app.save });
  const ui = openDialog({
    title: author ? t.authors.editTitle : t.authors.addTitle,
    body: form,
    actions: [cancel, save],
    size: "small",
    dismissible: false,
  });
  cancel.addEventListener("click", () => ui.close());
  name.focus();

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const values = { name: name.value, countryId: country.value, birthDate: birthDate.value, deathDate: deathDate.value };
    const errors = validateAuthor(values, { authors, editingId: author?.id ?? null });
    if (hasErrors(errors)) {
      showErrors(form, errors);
      return;
    }
    await withBusy(save, async () => {
      try {
        await saveAuthor({
          id: author?.id,
          name: values.name.trim(),
          countryId: values.countryId ? Number(values.countryId) : null,
          birthDate: values.birthDate || null,
          deathDate: values.deathDate || null,
        });
      } catch (error) {
        // 409 (name taken) also belongs next to the name field
        if (error.status === 409) showErrors(form, { name: error.message });
        else if (error.status === 400) showErrors(form, apiErrorsToFields(error));
        else toastError(error.message);
        return;
      }
      ui.close(true);
      toast(author ? t.authors.updated : t.authors.created);
      onSaved();
    });
  });
}

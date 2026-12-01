// Add or edit a book (FR-02, FR-06, FR-14). A new book can carry its first reading (FR-03):
// a single Save creates the new themes, the book and the reading.

import { h, icon, uid } from "../dom.js";
import { t } from "../strings.js";
import { CONTENTS, FORMS, MODES } from "../domain.js";
import { ApiError, getAuthors, getThemes, saveBook, saveReading, saveTheme, searchOpenLibrary } from "../store.js";
import { hasErrors, parseInteger, validateBook } from "../validation.js";
import { compareText, currentYear, formatYear, normalize } from "../utils.js";
import { openDialog } from "../ui/dialog.js";
import { apiErrorsToFields, clearErrors, field, input, select, showErrors, withBusy } from "../ui/form.js";
import { toast, toastError } from "../ui/toast.js";
import { createReadingFields } from "./reading-fields.js";
import { createCoverPicker } from "./cover-picker.js";
import { autoCover } from "../covers.js";

// a second click while the form is loading or open must not open another one
let isOpen = false;

export async function openBookForm(options = {}) {
  if (isOpen) return undefined;
  isOpen = true;
  try {
    return await showBookForm(options);
  } finally {
    isOpen = false;
  }
}

async function showBookForm({ book = null, onSaved = () => {} }) {
  let authors;
  let themes;
  try {
    [authors, themes] = await Promise.all([getAuthors(), getThemes()]);
  } catch (error) {
    toastError(error.message);
    return undefined;
  }
  authors.sort((a, b) => compareText(a.name, b.name));

  const isNew = !book;
  const title = input({ value: book?.title ?? "", autocomplete: "off", required: true });
  const year = input({ type: "number", inputmode: "numeric", step: "1", max: String(currentYear()), value: book?.publicationYear ?? "" });
  const form_ = select({ options: FORMS, empty: t.books.choose, value: book?.form ?? "" });
  const mode = select({ options: MODES, empty: t.books.choose, value: book?.mode ?? "" });
  const content = select({ options: CONTENTS, empty: t.books.choose, value: book?.content ?? "" });

  const picker = createAuthorPicker(authors, book?.authorIds ?? []);
  const themePicker = createThemePicker(themes, (book?.themeIds ?? []).map((id) => themes.find((x) => x.id === id)).filter(Boolean));

  const reading = isNew ? createReadingFields({ getPublicationYear: () => validYear(year.value) }) : null;
  const readingSection = isNew
    ? h("details", { class: "subsection" },
      h("summary", {}, icon("chevron"), t.books.firstReading),
      h("div", { class: "subsection__body" }, h("p", { class: "field__hint", text: t.books.firstReadingHint }), reading.element))
    : null;

  const coverPicker = createCoverPicker({
    book,
    getTitle: () => title.value,
    getAuthorNames: () => picker.selectedIds().map((id) => authors.find((a) => a.id === id)?.name).filter(Boolean),
  });
  title.addEventListener("change", () => coverPicker.refresh());

  const openLibrary = isNew ? createOpenLibrarySearch({ title, year, picker, coverPicker }) : null;

  // the label points to the picker's search box, the list of checkboxes is named by the same label
  const authorsField = field({ name: "authorIds", label: t.books.fieldAuthors, control: picker.element, hint: t.books.authorsHint, optional: true });
  const authorsLabel = authorsField.querySelector("label");
  authorsLabel.id = uid("authors-label");
  authorsLabel.htmlFor = picker.search.id;
  picker.list.setAttribute("aria-labelledby", authorsLabel.id);
  authorsField.control = picker.search;
  picker.search.setAttribute("aria-describedby", authorsField.hintEl.id);
  picker.element.removeAttribute("aria-describedby");

  const formEl = h("form", { class: "form", novalidate: true, id: uid("book-form") },
    openLibrary?.element,
    field({ name: "title", label: t.books.fieldTitle, control: title }),
    authorsField,
    field({ name: "publicationYear", label: t.books.fieldYear, control: year, hint: t.books.yearHint, optional: true }),
    h("div", { class: "form__grid form__grid--3" },
      field({ name: "form", label: t.books.fieldForm, control: form_, optional: true }),
      field({ name: "mode", label: t.books.fieldMode, control: mode, optional: true }),
      field({ name: "content", label: t.books.fieldContent, control: content, optional: true })),
    themePicker.field,
    coverPicker.element,
    readingSection,
  );

  const cancel = h("button", { class: "btn btn--secondary", type: "button", text: t.app.cancel });
  const save = h("button", { class: "btn btn--primary", type: "submit", form: formEl.id, text: t.app.save });
  const ui = openDialog({ title: isNew ? t.books.addTitle : t.books.editTitle, body: formEl, actions: [cancel, save], dismissible: false });
  cancel.addEventListener("click", () => ui.close());
  (openLibrary?.focusTarget ?? title).focus();

  // when the reading fails after the book was created, the next Save updates that book instead of creating another
  let createdBook = null;
  let finished = false;
  ui.closed.then(() => { if (createdBook && !finished) onSaved(); });

  formEl.addEventListener("submit", async (event) => {
    event.preventDefault();
    const withReading = Boolean(readingSection?.open);
    const values = { title: title.value, publicationYear: year.value, form: form_.value, mode: mode.value, content: content.value };
    const errors = { ...validateBook(values), ...coverPicker.validate(), ...(withReading ? reading.validate() : {}) };
    if (hasErrors(errors)) {
      showErrors(formEl, errors);
      return;
    }

    await withBusy(save, async () => {
      let saved;
      try {
        const themeIds = await themePicker.resolveIds();
        saved = await saveBook({
          id: book?.id ?? createdBook?.id,
          title: values.title.trim(),
          authorIds: picker.selectedIds(),
          themeIds,
          publicationYear: parseInteger(values.publicationYear),
          form: values.form || null,
          mode: values.mode || null,
          content: values.content || null,
          coverUrl: coverPicker.payloadUrl(),
        });
        if (isNew) createdBook = saved;
      } catch (error) {
        handleError(formEl, error);
        return;
      }

      try {
        await coverPicker.afterSave(saved.id);
      } catch (error) {
        // the book is saved; only the image failed, so say so and keep going
        toastError(error.status === 400 && error.errors.length ? error.errors[0].message : t.books.coverNotSaved);
      }

      if (withReading) {
        try {
          await saveReading(saved.id, reading.payload());
        } catch (error) {
          if (error instanceof ApiError && error.status === 400) {
            showErrors(formEl, apiErrorsToFields(error), { alertMessage: t.books.readingNotSaved });
          } else {
            toastError(t.books.readingNotSaved);
          }
          return;
        }
      }

      // a new book saved without a cover gets one from Open Library in the background, when it is found
      if (isNew && coverPicker.isEmpty()) {
        const names = picker.selectedIds().map((id) => authors.find((a) => a.id === id)?.name).filter(Boolean);
        autoCover(saved, names).then((updated) => {
          if (updated) {
            toast(t.books.coverFoundAutomatically(updated.title));
            onSaved(updated);
          }
        });
      }

      finished = true;
      ui.close(saved);
      toast(isNew ? (withReading ? t.books.createdWithReading : t.books.created) : t.books.updated);
      onSaved(saved);
    });
  });

  return ui.closed;
}

function validYear(raw) {
  const value = parseInteger(raw);
  return Number.isInteger(value) && value !== 0 ? value : null;
}

function handleError(formEl, error) {
  if (error instanceof ApiError && error.status === 400) showErrors(formEl, apiErrorsToFields(error));
  else toastError(error.message);
}

// ---------- authors: chosen from existing records, never typed ----------

function createAuthorPicker(authors, selected) {
  const chosen = new Set(selected);
  const search = input({ type: "search", class: "input picker__search", id: uid("authors-search"), placeholder: t.books.authorsSearch, autocomplete: "off" });
  const list = h("ul", { class: "picker__list", role: "group" });
  const empty = h("p", { class: "picker__empty", text: authors.length ? t.books.authorsNone : t.books.authorsEmpty, hidden: authors.length > 0 });

  const boxes = authors.map((author) => {
    const box = h("input", { type: "checkbox", value: String(author.id), checked: chosen.has(author.id) });
    box.addEventListener("change", () => (box.checked ? chosen.add(author.id) : chosen.delete(author.id)));
    const item = h("li", {}, h("label", { class: "picker__option" }, box, h("span", { text: author.name })));
    item.author = author;
    item.box = box;
    return item;
  });

  // chosen authors first, so the selection is always visible
  const ordered = () => [...boxes].sort((a, b) => Number(b.box.checked) - Number(a.box.checked));
  list.append(...ordered());

  search.addEventListener("input", () => {
    const query = normalize(search.value);
    let visible = 0;
    for (const item of boxes) {
      const show = item.box.checked || normalize(item.author.name).includes(query);
      item.hidden = !show;
      if (show) visible += 1;
    }
    empty.hidden = visible > 0;
  });

  // the field wrapper looks for a control to label; the search box is the focusable entry point
  const element = h("div", { class: "picker" }, search, list, empty);
  element.id = uid("authors");
  return {
    element,
    search,
    list,
    selectedIds: () => [...chosen],
    select(id) {
      const item = boxes.find((b) => b.author.id === id);
      if (!item) return;
      item.box.checked = true;
      chosen.add(id);
      list.append(...ordered());
    },
    findByName: (name) => authors.find((a) => normalize(a.name) === normalize(name)),
  };
}

// ---------- themes: pick an existing one or create it on the spot ----------

function createThemePicker(themes, initial) {
  const selected = initial.map((theme) => ({ id: theme.id, name: theme.name }));
  const listId = uid("themes-list");
  const text = input({ list: listId, autocomplete: "off", placeholder: t.books.themesInput });
  const datalist = h("datalist", { id: listId }, [...themes].sort((a, b) => compareText(a.name, b.name)).map((theme) => h("option", { value: theme.name })));
  const addButton = h("button", { class: "btn btn--secondary", type: "button" }, icon("plus"), t.books.themesAdd);
  const chips = h("ul", { class: "chips list-plain", "aria-live": "polite" });

  const render = () => chips.replaceChildren(...selected.map((theme, index) => h("li", { class: ["chip", !theme.id && "chip--new"] },
    h("span", { text: theme.name }),
    theme.id ? null : h("span", { class: "field__hint", text: t.books.themeNew }),
    h("button", { class: "chip__remove", type: "button", "aria-label": t.books.removeTheme(theme.name), on: {
      click: () => { selected.splice(index, 1); render(); text.focus(); },
    } }, icon("close")))));

  const wrapper = field({ name: "themeIds", label: t.books.fieldThemes, control: text, hint: t.books.themesHint, optional: true });

  function add() {
    const name = text.value.trim();
    if (!name) return;
    clearErrors(wrapper.parentElement ?? wrapper);
    if (selected.some((theme) => normalize(theme.name) === normalize(name))) {
      showErrors(wrapper.parentElement, { themeIds: t.validation.themeDuplicate });
      return;
    }
    const existing = themes.find((theme) => normalize(theme.name) === normalize(name));
    selected.push(existing ? { id: existing.id, name: existing.name } : { id: null, name });
    text.value = "";
    render();
  }

  text.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      add();
    }
  });
  addButton.addEventListener("click", add);

  wrapper.insertBefore(h("div", { class: "theme-entry" }, text, addButton), wrapper.hintEl);
  wrapper.append(datalist, chips);
  render();

  return {
    field: wrapper,
    /** Creates the new themes and returns the ids of all selected ones. */
    async resolveIds() {
      for (const theme of selected.filter((x) => !x.id)) {
        try {
          theme.id = (await saveTheme({ name: theme.name })).id;
        } catch (error) {
          if (!(error instanceof ApiError) || error.status !== 409) throw error;
          // created meanwhile (or differs only in case): reuse the existing theme
          const existing = (await getThemes()).find((x) => normalize(x.name) === normalize(theme.name));
          if (!existing) throw error;
          theme.id = existing.id;
        }
      }
      render();
      return selected.map((theme) => theme.id);
    },
  };
}

// ---------- Open Library autofill (FR-14) ----------

function createOpenLibrarySearch({ title, year, picker, coverPicker }) {
  const query = input({ type: "search", placeholder: t.books.openLibraryPlaceholder, autocomplete: "off" });
  const button = h("button", { class: "btn btn--secondary", type: "button" }, icon("search"), t.books.openLibrarySearch);
  const results = h("div", { class: "ol-results", "aria-live": "polite" });
  const wrapper = field({ name: "openLibrary", label: t.books.openLibrary, control: query, optional: true });
  wrapper.insertBefore(h("div", { class: "theme-entry" }, query, button), wrapper.hintEl);

  async function run() {
    const q = query.value.trim();
    if (!q) return;
    results.replaceChildren(h("p", { class: "field__hint ol-status" }, h("span", { class: "spinner", "aria-hidden": "true" }), t.books.openLibrarySearching));
    let docs;
    try {
      docs = await searchOpenLibrary(q);
    } catch (error) {
      results.replaceChildren(h("p", { class: "note", text: error.message }));
      return;
    }
    if (!docs.length) {
      results.replaceChildren(h("p", { class: "note note--quiet", text: t.books.openLibraryNone }));
      return;
    }
    results.replaceChildren(h("ul", { class: "ol-list list-plain" }, docs.map((doc) => h("li", { class: "ol-item" },
      h("div", {},
        h("span", { class: "cell-title", text: doc.title }),
        h("span", { class: "cell-sub", text: [doc.authors.length ? t.books.by(doc.authors.join(", ")) : null, doc.year !== null ? formatYear(doc.year) : null].filter(Boolean).join(", ") })),
      h("button", { class: "btn btn--secondary", type: "button", text: t.books.openLibraryUse, on: { click: () => use(doc) } })))));
  }

  function use(doc) {
    title.value = doc.title;
    if (doc.year !== null && doc.year <= currentYear()) year.value = String(doc.year);
    coverPicker.setUrl(doc.coverUrl);
    const missing = [];
    for (const name of doc.authors) {
      const author = picker.findByName(name);
      if (author) picker.select(author.id);
      else missing.push(name);
    }
    results.replaceChildren(...[
      h("p", { class: "note note--quiet", text: t.books.openLibraryUsed(doc.title) }),
      missing.length ? h("p", { class: "note", role: "status", text: t.books.openLibraryMissingAuthors(missing.join(", ")) }) : null,
    ].filter(Boolean));
    title.focus();
  }

  button.addEventListener("click", run);
  query.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      run();
    }
  });

  return { element: h("div", { class: "ol-search" }, wrapper, results), focusTarget: query };
}

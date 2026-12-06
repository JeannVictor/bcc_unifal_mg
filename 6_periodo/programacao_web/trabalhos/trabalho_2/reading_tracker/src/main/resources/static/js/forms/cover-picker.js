// Cover of a book in the book form: find it on Open Library, upload an image (stored in this app's database)
// or paste an image URL. The image file is sent after the book is saved, since it needs the book id.

import { h, icon, uid } from "../dom.js";
import { t } from "../strings.js";
import { deleteCover, searchOpenLibrary, uploadCover } from "../store.js";
import { formatYear, isBlank } from "../utils.js";
import { cover } from "../ui/cover.js";
import { field, input } from "../ui/form.js";

const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"];
const MAX_BYTES = 2 * 1024 * 1024;

/**
 * @param book the book being edited (null for a new one)
 * @param getTitle () => current title, @param getAuthorNames () => names of the selected authors
 */
export function createCoverPicker({ book = null, getTitle, getAuthorNames }) {
  const hadCover = Boolean(book?.coverUrl);
  // keep: unchanged; url: external image; file: image to upload; none: removed
  let mode = "keep";
  let url = book && !book.coverUploaded ? book.coverUrl : null;
  let file = null;
  let objectUrl = null;

  const preview = h("div", { class: "cover-picker__preview" });
  const results = h("div", { class: "cover-picker__results", "aria-live": "polite" });

  const fileId = uid("cover-file");
  const fileInput = h("input", { type: "file", id: fileId, accept: IMAGE_TYPES.join(","), class: "visually-hidden" });
  const urlInput = input({ type: "url", inputmode: "url", placeholder: "https://", value: url ?? "", autocomplete: "off" });
  const urlField = field({ name: "coverUrl", label: t.books.coverUrlLabel, control: urlInput, hint: t.books.coverUrlHint });
  urlField.hidden = !url;

  const findButton = h("button", { class: "btn btn--secondary", type: "button" }, icon("search"), t.books.coverFind);
  const uploadLabel = h("label", { class: "btn btn--secondary cover-picker__upload", for: fileId }, icon("upload"), t.books.coverUpload);
  const urlButton = h("button", { class: "btn btn--ghost", type: "button" }, icon("image"), t.books.coverUseUrl);
  const removeButton = h("button", { class: "btn btn--ghost", type: "button" }, icon("trash"), t.books.coverRemove);

  const currentUrl = () => {
    if (mode === "file") return objectUrl;
    if (mode === "none") return null;
    if (mode === "url") return isBlank(urlInput.value) ? null : urlInput.value.trim();
    return book?.coverUrl ?? null;
  };

  function render() {
    preview.replaceChildren(cover({ title: getTitle() || t.books.fieldTitle, authors: getAuthorNames(), coverUrl: currentUrl(), size: "lg", alt: t.books.coverPreview }));
    removeButton.hidden = !currentUrl();
  }

  function useUrl(value) {
    mode = "url";
    file = null;
    urlInput.value = value;
    render();
  }

  fileInput.addEventListener("change", () => {
    const chosen = fileInput.files?.[0];
    if (!chosen) return;
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    file = chosen;
    objectUrl = URL.createObjectURL(chosen);
    mode = "file";
    urlField.hidden = true;
    results.replaceChildren(h("p", { class: "note note--quiet", text: t.books.coverChosenFile(chosen.name) }));
    render();
  });

  urlButton.addEventListener("click", () => {
    urlField.hidden = false;
    urlInput.focus();
  });
  urlInput.addEventListener("change", () => useUrl(urlInput.value));

  removeButton.addEventListener("click", () => {
    mode = "none";
    file = null;
    urlInput.value = "";
    urlField.hidden = true;
    results.replaceChildren();
    render();
    findButton.focus();
  });

  findButton.addEventListener("click", async () => {
    const title = getTitle().trim();
    if (!title) {
      results.replaceChildren(h("p", { class: "note", text: t.books.coverNeedsTitle }));
      return;
    }
    results.replaceChildren(h("p", { class: "field__hint ol-status" }, h("span", { class: "spinner", "aria-hidden": "true" }), t.books.openLibrarySearching));
    let docs;
    try {
      docs = (await searchOpenLibrary([title, getAuthorNames()[0]].filter(Boolean).join(" "))).filter((doc) => doc.coverUrl);
    } catch (error) {
      results.replaceChildren(h("p", { class: "note", text: error.message }));
      return;
    }
    if (!docs.length) {
      results.replaceChildren(h("p", { class: "note note--quiet", text: t.books.coverNone }));
      return;
    }
    results.replaceChildren(
      h("p", { class: "field__hint", text: t.books.coverPickHint }),
      h("ul", { class: "cover-choices list-plain" }, docs.map((doc) => h("li", {},
        h("button", { class: "cover-choice", type: "button", "aria-label": t.books.coverPick(doc.title, doc.year !== null ? formatYear(doc.year) : t.app.missing), on: {
          click: () => {
            useUrl(doc.coverUrl);
            urlField.hidden = false;
            results.replaceChildren(h("p", { class: "note note--quiet", text: t.books.coverPicked(doc.title) }));
          },
        } }, h("img", { src: doc.coverThumb, alt: "", loading: "lazy", referrerpolicy: "no-referrer" }))))));
  });

  const wrapper = h("fieldset", { class: "field cover-picker", dataset: { field: "cover" } },
    h("legend", { class: "field__label" }, t.books.cover, h("span", { class: "field__optional", text: ` ${t.app.optional}` })),
    h("div", { class: "cover-picker__body" },
      preview,
      h("div", { class: "cover-picker__actions" },
        h("p", { class: "field__hint", text: t.books.coverHint }),
        h("div", { class: "btn-row" }, findButton, uploadLabel, fileInput),
        h("div", { class: "btn-row" }, urlButton, removeButton),
        results)),
    urlField);
  wrapper.control = fileInput;
  render();

  return {
    element: wrapper,
    refresh: render,
    /** Called by the Open Library autofill when the chosen edition has a cover. */
    setUrl: (value) => { if (value) { useUrl(value); urlField.hidden = false; } },
    validate() {
      const errors = {};
      if (mode === "file" && file) {
        if (!IMAGE_TYPES.includes(file.type)) errors.cover = t.books.coverInvalidType;
        else if (file.size > MAX_BYTES) errors.cover = t.books.coverTooBig;
      }
      const value = urlInput.value.trim();
      if (mode === "url" && value && !/^https?:\/\/\S+$/i.test(value)) errors.coverUrl = t.books.coverUrlInvalid;
      return errors;
    },
    /** coverUrl for the book payload: null keeps an uploaded image (or clears an external one). */
    payloadUrl() {
      if (mode === "url") return isBlank(urlInput.value) ? null : urlInput.value.trim();
      if (mode === "keep") return url;
      return null;
    },
    /** True when the book ends up without any cover (nothing kept, chosen or uploaded). */
    isEmpty: () => mode === "none" || (mode === "keep" && !book?.coverUrl) || (mode === "url" && isBlank(urlInput.value)),
    /** Uploads or removes the image once the book exists. */
    async afterSave(bookId) {
      if (mode === "file" && file) await uploadCover(bookId, file);
      else if (mode === "none" && hadCover) await deleteCover(bookId);
    },
  };
}

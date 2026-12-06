// Living reference of the design system: every component rendered from the same CSS and JS as the app.

import { h, icon } from "./dom.js";
import { t } from "./strings.js";
import { STATUSES } from "./domain.js";
import { field, input, select, showErrors } from "./ui/form.js";
import { alertDialog, confirmDialog } from "./ui/dialog.js";
import { attentionMarks, emptyState, ribbon, skeleton } from "./ui/page.js";
import { toast, toastError } from "./ui/toast.js";
import { createReadingFields } from "./forms/reading-fields.js";
import { cover } from "./ui/cover.js";

const DS = {
  title: "Reading Tracker design system",
  lede: "A library at night: deep navy for navigation, cobalt for actions, blue-grey paper for content, one amber accent for priority and focus, ribbon bookmarks for the status of each reading and covers to recognize each book.",
  covers: "Covers (image and generated)",
  colors: "Color",
  type: "Typography",
  buttons: "Buttons",
  fields: "Fields and errors",
  ribbons: "Status ribbons and attention marks",
  table: "Table (cards below 768px)",
  card: "Card",
  feedback: "Dialog, toast, skeleton and empty state",
  openDialog: "Open confirm dialog",
  openAlert: "Open alert dialog",
  showToast: "Show success toast",
  showError: "Show error toast",
  sample: "The Brothers Karamazov",
  sampleAuthor: "Fyodor Dostoevsky",
};

const SWATCHES = [
  ["--c-paper", "Paper"], ["--c-page", "Page"], ["--c-ink", "Ink"], ["--c-ink-soft", "Ink soft"],
  ["--c-cloth", "Navy"], ["--c-brass", "Amber text"], ["--c-brass-fill", "Amber"], ["--c-danger", "Danger"],
];

const section = (title, ...content) => h("section", { class: "ds__section" }, h("h2", { text: title }), ...content);

const root = document.getElementById("ds");

const errorForm = h("form", { class: "form", novalidate: true },
  h("div", { class: "form__grid form__grid--2" },
    field({ name: "title", label: t.books.fieldTitle, control: input({ value: "" }) }),
    field({ name: "publicationYear", label: t.books.fieldYear, control: input({ value: "0" }), hint: t.books.yearHint, optional: true }),
    field({ name: "form", label: t.books.fieldForm, control: select({ options: ["Novel", "Novella"], empty: t.books.choose }), optional: true }),
    field({ name: "recommendedBy", label: t.reading.recommendedBy, control: input({ placeholder: t.reading.recommendedPlaceholder }), optional: true })));

root.append(
  h("header", { class: "ds__intro" }, h("h1", { text: DS.title }), h("p", { class: "muted", text: DS.lede })),

  section(DS.colors, h("ul", { class: "ds__swatches list-plain" }, SWATCHES.map(([token, name]) =>
    h("li", { class: "ds__swatch", dataset: { token } }, h("span", { class: "ds__chip" }), h("strong", { text: name }), h("code", { text: token }))))),

  section(DS.type,
    h("p", { class: "ds__type-display", text: DS.sample }),
    h("h1", { text: "Heading 1, Literata" }),
    h("h2", { text: "Heading 2, Literata" }),
    h("h3", { text: "Heading 3, Literata" }),
    h("p", { text: "Body text in Atkinson Hyperlegible, chosen for legibility at small sizes in tables and forms." }),
    h("p", { class: "muted", text: "Secondary text uses the soft ink color." })),

  section(DS.buttons, h("div", { class: "btn-row" },
    h("button", { class: "btn btn--primary", type: "button" }, icon("plus"), t.nav.addBook),
    h("button", { class: "btn btn--secondary", type: "button", text: t.app.cancel }),
    h("button", { class: "btn btn--ghost", type: "button" }, icon("edit"), t.app.edit),
    h("button", { class: "btn btn--danger", type: "button" }, icon("trash"), t.books.deleteConfirm),
    h("button", { class: "btn btn--primary", type: "button", disabled: true, text: t.app.save }),
    h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.app.close }, icon("close")))),

  section(DS.fields, errorForm),

  section(DS.ribbons,
    h("div", { class: "btn-row" }, STATUSES.map((status) => ribbon(status))),
    attentionMarks(["noGrade", "unclassified", "noAuthor"]),
    h("div", { class: "card" }, createReadingFields({ initial: { status: "Read", yearRead: 2024, grade: 9 } }).element)),

  section(DS.table, h("div", { class: "table-wrap" }, h("table", { class: "table" },
    h("thead", {}, h("tr", {}, h("th", { scope: "col", text: t.log.colTitle }), h("th", { scope: "col", text: t.log.colStatus }), h("th", { scope: "col", class: "col-num", text: t.log.colYear }), h("th", { scope: "col", class: "col-num", text: t.log.colGrade }))),
    h("tbody", { class: "stagger" },
      h("tr", {}, h("td", { class: "cell-main", "data-label": t.log.colTitle }, h("span", { class: "cell-title", text: DS.sample }), h("span", { class: "cell-sub", text: DS.sampleAuthor })),
        h("td", { "data-label": t.log.colStatus }, ribbon("Read")), h("td", { class: "col-num", "data-label": t.log.colYear, text: "2024" }), h("td", { class: "col-num", "data-label": t.log.colGrade, text: "9.0" })),
      h("tr", {}, h("td", { class: "cell-main", "data-label": t.log.colTitle }, h("span", { class: "cell-title", text: "Noites Brancas" }), attentionMarks(["unclassified"])),
        h("td", { "data-label": t.log.colStatus }, ribbon("Want to read")), h("td", { class: "col-num", "data-label": t.log.colYear, text: t.app.missing }), h("td", { class: "col-num", "data-label": t.log.colGrade, text: t.app.missing })))))),

  section(DS.covers, h("div", { class: "ds__covers" },
    cover({ title: "Dom Casmurro", authors: ["Machado de Assis"], coverUrl: "https://covers.openlibrary.org/b/id/647501-M.jpg?default=false" }),
    cover({ title: DS.sample, authors: [DS.sampleAuthor] }),
    cover({ title: "Noites Brancas", authors: [DS.sampleAuthor] }),
    cover({ title: "A Moreninha", authors: ["Joaquim Manuel de Macedo"] }))),

  section(DS.card, h("div", { class: "card" }, h("div", { class: "card__head" }, h("h3", { text: DS.sample }), ribbon("Reading")), h("p", { class: "muted", text: DS.sampleAuthor }))),

  section(DS.feedback,
    h("div", { class: "btn-row" },
      h("button", { class: "btn btn--secondary", type: "button", text: DS.openDialog, on: { click: () => confirmDialog({ title: t.books.deleteTitle, message: t.books.deleteMessage(DS.sample, 2), confirmLabel: t.books.deleteConfirm, danger: true }) } }),
      h("button", { class: "btn btn--secondary", type: "button", text: DS.openAlert, on: { click: () => alertDialog({ title: t.authors.cannotDelete, message: "Author is linked to 2 books: Crime and Punishment, The Idiot" }) } }),
      h("button", { class: "btn btn--secondary", type: "button", text: DS.showToast, on: { click: () => toast(t.books.created) } }),
      h("button", { class: "btn btn--secondary", type: "button", text: DS.showError, on: { click: () => toastError(t.app.offline) } })),
    skeleton(3),
    emptyState({ title: t.log.emptyTitle, text: t.log.emptyText })),
);

showErrors(errorForm, { title: t.validation.titleRequired, publicationYear: t.validation.yearZero });

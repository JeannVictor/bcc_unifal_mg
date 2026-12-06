// Page scaffolding shared by the views: header, loading skeleton, empty and error states.

import { h, icon } from "../dom.js";
import { t } from "../strings.js";

let addBookHandler = () => {};

/** main.js registers what "Add book" does; the button sits in the page header on wide screens. */
export function setAddBookHandler(handler) {
  addBookHandler = handler;
}

/**
 * @param eyebrow small label above the title
 * @param addBook show the "Add book" button (wide screens; narrow screens use the floating button)
 */
export function pageHead({ title, meta, eyebrow, actions = [], addBook = false }) {
  const metaEl = h("p", { class: "page-head__meta", text: meta ?? "" });
  const add = addBook
    ? h("button", { class: "btn btn--primary page-head__add", type: "button", on: { click: () => addBookHandler() } }, icon("plus"), t.nav.addBook)
    : null;
  const allActions = [...actions, add].filter(Boolean);
  const head = h("header", { class: "page-head" },
    h("div", { class: "page-head__text" },
      eyebrow ? h("p", { class: "eyebrow", text: eyebrow }) : null,
      h("h1", { id: "page-title", tabindex: "-1", text: title }),
      metaEl),
    allActions.length ? h("div", { class: "page-head__actions" }, allActions) : null,
  );
  head.setMeta = (text) => { metaEl.textContent = text; };
  return head;
}

export function skeleton(lines = 6) {
  return h("div", { class: "skeleton", role: "status", "aria-label": t.app.loading },
    Array.from({ length: lines }, () => h("div", { class: "skeleton__line" })));
}

export function emptyState({ title, text, action }) {
  return h("section", { class: "empty" }, h("h2", { text: title }), text ? h("p", { text }) : null, action ?? null);
}

export function errorState(error, retry) {
  return h("section", { class: "empty", role: "alert" },
    h("h2", { text: t.app.loadFailed }),
    h("p", { text: error?.message ?? t.app.unexpected }),
    retry ? h("button", { class: "btn btn--secondary", type: "button", text: t.app.retry, on: { click: retry } }) : null,
  );
}

/** Ribbon with the reading status (the signature element of the interface). */
export function ribbon(status) {
  return h("span", { class: "ribbon", dataset: { status }, text: t.status[status] ?? status });
}

export function attentionMarks(flags) {
  if (!flags.length) return null;
  return h("span", { class: "marks" }, flags.map((flag) => h("span", { class: "mark", text: t.attention[flag] })));
}

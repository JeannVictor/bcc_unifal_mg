// Page scaffolding shared by the views: header, loading skeleton, empty and error states.

import { h, icon } from "../dom.js";
import { t } from "../strings.js";

let addBookHandler = () => {};

/** main.js registers what the "Add book" button does (it lives in every page header on wide screens). */
export function setAddBookHandler(handler) {
  addBookHandler = handler;
}

export function pageHead({ title, meta, actions = [] }) {
  const metaEl = h("p", { class: "page-head__meta", text: meta ?? "" });
  const addBook = h("button", { class: "btn btn--primary page-head__add", type: "button", on: { click: () => addBookHandler() } },
    icon("plus"), t.nav.addBook);
  const head = h("header", { class: "page-head" },
    h("div", { class: "page-head__text" }, h("h1", { id: "page-title", tabindex: "-1", text: title }), metaEl),
    h("div", { class: "page-head__actions" }, actions, addBook),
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

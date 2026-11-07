// Shared navigation: the book-cloth spine (wide screens), bottom bar and "More" sheet (narrow screens).

import { clear, h, icon } from "../dom.js";
import { t } from "../strings.js";

const SECTIONS = [
  { route: "log", icon: "log", label: () => t.nav.log, short: () => t.nav.logShort },
  { route: "wishlist", icon: "wishlist", label: () => t.nav.wishlist },
  { route: "books", icon: "books", label: () => t.nav.books },
  { route: "authors", icon: "authors", label: () => t.nav.authors },
  { route: "views", icon: "views", label: () => t.nav.views },
  { route: "stats", icon: "stats", label: () => t.nav.stats },
];
const DATA = { route: "data", icon: "data", label: () => t.nav.data };
const BOTTOM = ["log", "wishlist", "books", "authors"];
const IN_MORE = ["views", "stats", "data"];

const linkTo = (section, className, { short = false } = {}) =>
  h("a", { class: className, href: `#/${section.route}`, dataset: { route: section.route } },
    icon(section.icon), h("span", { text: short && section.short ? section.short() : section.label() }));

export function buildNav({ user, onSignOut }) {
  const spine = document.getElementById("spine");
  const bottom = document.getElementById("bottom-bar");
  const sheet = document.getElementById("more-sheet");

  spine.setAttribute("aria-label", t.nav.label);
  clear(spine).append(
    h("div", { class: "spine__brand" }, icon("logo"), h("span", { text: t.app.name })),
    h("ul", { class: "spine__list" }, SECTIONS.map((s) => h("li", {}, linkTo(s, "spine__link")))),
    h("ul", { class: "spine__list spine__group" }, h("li", {}, linkTo(DATA, "spine__link"))),
    h("div", { class: "spine__footer" },
      h("span", { class: "spine__user", text: t.nav.signedInAs(user.username) }),
      h("button", { class: "btn btn--secondary", type: "button", on: { click: onSignOut } }, icon("logout"), t.nav.signOut)),
  );

  const moreButton = h("button", { class: "bottom-bar__link", type: "button", "aria-expanded": "false", "aria-controls": "more-sheet" },
    icon("more"), h("span", { text: t.nav.more }));
  bottom.setAttribute("aria-label", t.nav.label);
  clear(bottom).append(h("ul", { class: "bottom-bar__list" },
    SECTIONS.filter((s) => BOTTOM.includes(s.route)).map((s) => h("li", {}, linkTo(s, "bottom-bar__link", { short: true }))),
    h("li", {}, moreButton)));

  clear(sheet).append(h("ul", { class: "more-sheet__list" },
    [...SECTIONS, DATA].filter((s) => IN_MORE.includes(s.route)).map((s) => h("li", {}, linkTo(s, "spine__link"))),
    h("li", {}, h("button", { class: "spine__link btn--block-link", type: "button", on: { click: onSignOut } }, icon("logout"), h("span", { text: t.nav.signOut })))));

  const setSheet = (open) => {
    sheet.hidden = !open;
    moreButton.setAttribute("aria-expanded", String(open));
  };
  moreButton.addEventListener("click", () => setSheet(sheet.hidden));
  sheet.addEventListener("click", (event) => { if (event.target.closest("a")) setSheet(false); });
  document.addEventListener("keydown", (event) => { if (event.key === "Escape" && !sheet.hidden) { setSheet(false); moreButton.focus(); } });
  document.addEventListener("click", (event) => {
    if (!sheet.hidden && !sheet.contains(event.target) && !moreButton.contains(event.target)) setSheet(false);
  });

  return { setActive: (route) => setActive(route, moreButton) };
}

function setActive(route, moreButton) {
  document.querySelectorAll("[data-route]").forEach((link) => {
    if (link.dataset.route === route) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  moreButton.classList.toggle("is-current", IN_MORE.includes(route));
}

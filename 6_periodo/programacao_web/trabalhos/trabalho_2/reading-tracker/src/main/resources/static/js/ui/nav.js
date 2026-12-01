// Shared navigation: the navy top bar (wide screens), bottom bar and "More" sheet (narrow screens).

import { clear, h, icon, logoMark } from "../dom.js";
import { t } from "../strings.js";

const SECTIONS = [
  { route: "home", icon: "home", label: () => t.nav.home_ },
  { route: "log", icon: "log", label: () => t.nav.log, short: () => t.nav.logShort },
  { route: "wishlist", icon: "wishlist", label: () => t.nav.wishlist },
  { route: "books", icon: "books", label: () => t.nav.books },
  { route: "authors", icon: "authors", label: () => t.nav.authors },
  { route: "views", icon: "views", label: () => t.nav.views },
  { route: "stats", icon: "stats", label: () => t.nav.stats },
];
const DATA = { route: "data", icon: "data", label: () => t.nav.data };
const BOTTOM = ["home", "log", "books", "wishlist"];
const IN_MORE = ["authors", "views", "stats", "data"];

const link = (section, className, { short = false, withIcon = true } = {}) =>
  h("a", { class: className, href: `#/${section.route}`, dataset: { route: section.route } },
    withIcon ? icon(section.icon) : null,
    h("span", { text: short && section.short ? section.short() : section.label() }));

/** A button that opens a small popup (account menu, "More" sheet); closes on outside click and Escape. */
function popup(button, panel) {
  const set = (open) => {
    panel.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
  };
  button.addEventListener("click", () => set(panel.hidden));
  panel.addEventListener("click", (event) => { if (event.target.closest("a, button")) set(false); });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panel.hidden) {
      set(false);
      button.focus();
    }
  });
  document.addEventListener("click", (event) => {
    if (!panel.hidden && !panel.contains(event.target) && !button.contains(event.target)) set(false);
  });
}

export function buildNav({ user, onSignOut }) {
  const topbar = document.getElementById("topbar");
  const bottom = document.getElementById("bottom-bar");
  const sheet = document.getElementById("more-sheet");

  // ---------- top bar ----------
  const accountMenu = h("div", { class: "account-menu", id: "account-menu", hidden: true },
    h("ul", { class: "account-menu__list" },
      h("li", {}, h("a", { class: "account-menu__item", href: `#/${DATA.route}`, dataset: { route: DATA.route } }, icon(DATA.icon), t.nav.data)),
      h("li", {}, h("button", { class: "account-menu__item", type: "button", on: { click: onSignOut } }, icon("logout"), t.nav.signOut))));
  const accountButton = h("button", {
    class: "btn btn--ghost account__button", type: "button", "aria-expanded": "false", "aria-controls": "account-menu",
    "aria-label": t.nav.accountMenu(user.username),
  }, icon("account"), h("span", { text: user.username }), icon("chevron"));
  popup(accountButton, accountMenu);

  clear(topbar).append(
    h("a", { class: "brand", href: "#/home", "aria-label": t.nav.home }, logoMark(), h("span", { text: t.app.name })),
    h("nav", { class: "topnav", "aria-label": t.nav.label },
      h("ul", { class: "topnav__list" }, SECTIONS.map((s) => h("li", {}, link(s, "topnav__link", { withIcon: false }))))),
    h("div", { class: "topbar__actions" },
      h("div", { class: "account" }, accountButton, accountMenu)),
  );

  // ---------- bottom bar and "More" sheet ----------
  const moreButton = h("button", { class: "bottom-bar__link", type: "button", "aria-expanded": "false", "aria-controls": "more-sheet" },
    icon("more"), h("span", { text: t.nav.more }));
  bottom.setAttribute("aria-label", t.nav.label);
  clear(bottom).append(h("ul", { class: "bottom-bar__list" },
    SECTIONS.filter((s) => BOTTOM.includes(s.route)).map((s) => h("li", {}, link(s, "bottom-bar__link", { short: true }))),
    h("li", {}, moreButton)));

  clear(sheet).append(h("ul", { class: "more-sheet__list" },
    [...SECTIONS, DATA].filter((s) => IN_MORE.includes(s.route)).map((s) => h("li", {}, link(s, "sheet-link"))),
    h("li", {}, h("button", { class: "sheet-link", type: "button", on: { click: onSignOut } }, icon("logout"), h("span", { text: t.nav.signOut })))));
  popup(moreButton, sheet);

  return { setActive: (route) => setActive(route, moreButton) };
}

function setActive(route, moreButton) {
  document.querySelectorAll("[data-route]").forEach((el) => {
    if (el.dataset.route === route) el.setAttribute("aria-current", "page");
    else el.removeAttribute("aria-current");
  });
  moreButton.classList.toggle("is-current", IN_MORE.includes(route));
}

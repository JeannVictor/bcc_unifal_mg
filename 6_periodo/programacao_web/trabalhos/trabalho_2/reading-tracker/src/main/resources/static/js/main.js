// Entry point: sign-in gate, routes, navigation and the "Add book" action.

import { h, icon } from "./dom.js";
import { t } from "./strings.js";
import { getCurrentUser, signOut } from "./store.js";
import { currentRoute, defineRoute, onRouteChange, refresh, startRouter } from "./router.js";
import { destroyCharts } from "./charts.js";
import { buildNav } from "./ui/nav.js";
import { setAddBookHandler } from "./ui/page.js";
import { renderHome } from "./views/home.js";
import { toast, toastError } from "./ui/toast.js";
import { openBookForm } from "./forms/book-form.js";
import { renderAuth } from "./views/auth.js";
import { renderLog } from "./views/log.js";
import { renderWishlist } from "./views/wishlist.js";
import { renderBooks } from "./views/books.js";
import { renderAuthors } from "./views/authors.js";
import { renderViews } from "./views/groupings.js";
import { renderStats } from "./views/stats.js";
import { renderData } from "./views/data.js";

const appEl = document.getElementById("app");
const authEl = document.getElementById("auth");
const viewEl = document.getElementById("view");
const fab = document.getElementById("fab");

let user = null;
let nav = null;
let routerStarted = false;

const TITLES = {
  home: () => t.nav.home_,
  log: () => t.nav.log,
  wishlist: () => t.nav.wishlist,
  books: () => t.nav.books,
  authors: () => t.nav.authors,
  views: () => t.nav.views,
  stats: () => t.nav.stats,
  data: () => t.nav.data,
};

function applyStaticText() {
  document.title = t.app.name;
  document.querySelector(".skip-link").textContent = t.app.skip;
  fab.replaceChildren(icon("plus"), h("span", { text: t.nav.addBook }));
}

const openAddBook = () => openBookForm({ onSaved: () => refresh() });

function defineRoutes() {
  const ctx = () => ({ refresh: () => refresh(), user, onSignOut: handleSignOut });
  const page = (render) => async ({ focus }) => {
    await render(viewEl, ctx());
    // after navigating, move focus to the page title so screen readers announce the new page
    if (focus) document.getElementById("page-title")?.focus({ preventScroll: true });
  };
  defineRoute("home", page(renderHome), { isDefault: true });
  defineRoute("log", page(renderLog));
  defineRoute("wishlist", page(renderWishlist));
  defineRoute("books", page(renderBooks));
  defineRoute("authors", page(renderAuthors));
  defineRoute("views", page(renderViews));
  defineRoute("stats", page(renderStats));
  defineRoute("data", page(renderData));

  let previous = null;
  onRouteChange((name) => {
    if (previous === "stats" && name !== "stats") destroyCharts();
    previous = name;
    nav?.setActive(name);
    document.title = `${TITLES[name]()} – ${t.app.name}`;
    window.scrollTo({ top: 0 });
  });
}

function showAuth() {
  user = null;
  appEl.hidden = true;
  authEl.hidden = false;
  renderAuth(authEl, {
    onSignedIn: (signedIn) => {
      toast(t.auth.welcome(signedIn.username));
      showApp(signedIn);
    },
  });
}

function showApp(signedIn) {
  user = signedIn;
  authEl.hidden = true;
  authEl.replaceChildren();
  appEl.hidden = false;
  nav = buildNav({ user, onSignOut: handleSignOut });
  if (!routerStarted) {
    routerStarted = true;
    startRouter();
  } else {
    refresh();
  }
  nav.setActive(currentRoute());
}

async function handleSignOut() {
  try {
    await signOut();
  } catch (error) {
    toastError(error.message);
    return;
  }
  toast(t.auth.signedOut);
  showAuth();
}

async function boot() {
  applyStaticText();
  fab.addEventListener("click", openAddBook);
  setAddBookHandler(openAddBook);
  defineRoutes();

  window.addEventListener("auth:required", () => {
    if (!appEl.hidden) {
      toastError(t.auth.sessionExpired);
      showAuth();
    }
  });

  try {
    showApp(await getCurrentUser());
  } catch (error) {
    if (error.status === 401) showAuth();
    else {
      authEl.hidden = false;
      authEl.replaceChildren(h("div", { class: "auth__card", role: "alert" },
        h("h1", { text: t.app.loadFailed }), h("p", { class: "auth__lede", text: error.message }),
        h("button", { class: "btn btn--primary", type: "button", text: t.app.retry, on: { click: () => location.reload() } })));
    }
  }
}

boot();

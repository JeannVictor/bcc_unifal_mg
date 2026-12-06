// Hash router: #/log, #/wishlist, #/books, #/authors, #/views, #/stats, #/data

const routes = new Map();
let fallback = null;
let current = null;
const listeners = new Set();

export function defineRoute(name, render, { isDefault = false } = {}) {
  routes.set(name, render);
  if (isDefault) fallback = name;
}

export function currentRoute() {
  const name = location.hash.replace(/^#\/?/, "").split("/")[0];
  return routes.has(name) ? name : fallback;
}

export function navigate(name) {
  if (location.hash === `#/${name}`) refresh();
  else location.hash = `#/${name}`;
}

export function onRouteChange(listener) {
  listeners.add(listener);
}

/** Renders the current route again (after data changed). */
export async function refresh({ focus = false } = {}) {
  const name = currentRoute();
  const render = routes.get(name);
  if (!render) return;
  current = name;
  listeners.forEach((listener) => listener(name));
  await render({ focus });
}

export function startRouter() {
  window.addEventListener("hashchange", () => refresh({ focus: true }));
  if (!routes.has(location.hash.replace(/^#\/?/, "").split("/")[0])) {
    history.replaceState(null, "", `#/${fallback}`);
  }
  return refresh();
}

export const isActive = (name) => current === name;

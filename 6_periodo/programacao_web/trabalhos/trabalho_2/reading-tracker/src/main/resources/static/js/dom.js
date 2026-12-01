// DOM helpers: elements are always built with textContent, never innerHTML, so data cannot inject markup.

const SVG_NS = "http://www.w3.org/2000/svg";

/**
 * h("button", { class: "btn", type: "button", on: { click } }, "Save")
 * props: class, text, dataset, on, and any other attribute (false/null attributes are skipped).
 */
export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props ?? {})) {
    if (value === undefined || value === null || value === false) continue;
    if (key === "class") el.className = Array.isArray(value) ? value.filter(Boolean).join(" ") : value;
    else if (key === "text") el.textContent = value;
    else if (key === "dataset") Object.assign(el.dataset, value);
    else if (key === "on") for (const [event, handler] of Object.entries(value)) el.addEventListener(event, handler);
    else if (key === "value" && "value" in el) el.value = value;
    else if (key === "checked" || key === "selected" || key === "disabled" || key === "hidden" || key === "required" || key === "multiple" || key === "open") el[key] = Boolean(value);
    else el.setAttribute(key, value === true ? "" : value);
  }
  append(el, children);
  return el;
}

export function append(parent, children) {
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    parent.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return parent;
}

export function clear(el) {
  el.replaceChildren();
  return el;
}

let idCounter = 0;
export function uid(prefix = "id") {
  idCounter += 1;
  return `${prefix}-${idCounter}`;
}

// ---------- icons (24x24 stroke icons drawn for this app) ----------

const ICONS = {
  log: ["M8 6h12", "M8 12h12", "M8 18h12", "M4 6h.01", "M4 12h.01", "M4 18h.01"],
  wishlist: ["M7 3.5h10a1 1 0 0 1 1 1V21l-6-4-6 4V4.5a1 1 0 0 1 1-1z"],
  books: ["M4 4h4v16H4z", "M10 4h4v16h-4z", "M16.5 4.6l3.8 1 -3.6 14.4 -3.8-1z"],
  authors: ["M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z", "M4.5 20.5a7.5 7.5 0 0 1 15 0"],
  views: ["M12 3 3 8l9 5 9-5z", "M3 13l9 5 9-5", "M3 18l9 5 9-5"],
  stats: ["M4 20V10", "M10 20V4", "M16 20v-7", "M22 20H2"],
  data: ["M4 7c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3z", "M4 7v10c0 1.7 3.6 3 8 3s8-1.3 8-3V7", "M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"],
  more: ["M5 12h.01", "M12 12h.01", "M19 12h.01"],
  plus: ["M12 5v14", "M5 12h14"],
  edit: ["M4 20h4L19 9l-4-4L4 16z", "M13.5 6.5l4 4"],
  trash: ["M4 7h16", "M10 11v6", "M14 11v6", "M6 7l1 13h10l1-13", "M9 7V4h6v3"],
  close: ["M6 6l12 12", "M18 6 6 18"],
  search: ["M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14z", "M20 20l-4-4"],
  chevron: ["M9 6l6 6-6 6"],
  sort: ["M12 5v14", "M6 11l6-6 6 6"],
  alert: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z", "M12 8v5", "M12 16.5h.01"],
  check: ["M5 12.5l4.5 4.5L19 7"],
  logout: ["M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3", "M10 16l-4-4 4-4", "M6 12h11"],
  download: ["M12 4v11", "M7 10l5 5 5-5", "M5 20h14"],
  upload: ["M12 20V9", "M7 14l5-5 5 5", "M5 4h14"],
  reset: ["M4 12a8 8 0 1 0 2.3-5.7", "M4 4v4.5h4.5"],
  open: ["M14 4h6v6", "M20 4l-9 9", "M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"],
  play: ["M7 4.5v15l12-7.5z"],
  reread: ["M20 12a8 8 0 1 1-2.3-5.7", "M20 4v4.5h-4.5"],
  image: ["M4 5h16v14H4z", "M4 16l5-5 4 4 2-2 5 5", "M15.5 9.5h.01"],
  grid: ["M4 4h6v7H4z", "M14 4h6v7h-6z", "M4 14h6v6H4z", "M14 14h6v6h-6z"],
  list: ["M9 6h11", "M9 12h11", "M9 18h11", "M4 5h2v2H4z", "M4 11h2v2H4z", "M4 17h2v2H4z"],
  home: ["M4 11l8-6.5 8 6.5", "M6 9.5V20h12V9.5", "M10 20v-5h4v5"],
  account: ["M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z", "M4.5 20.5a7.5 7.5 0 0 1 15 0"],
};

// Logo mark: three books on a shelf with the amber ribbon bookmark. Colors come from tokens via CSS classes.
const LOGO_SHAPES = [
  ["rect", "logo__bg", { width: 64, height: 64, rx: 14 }],
  ["rect", "logo__book-1", { x: 13, y: 19, width: 9, height: 30, rx: 2 }],
  ["rect", "logo__book-2", { x: 24, y: 12, width: 11, height: 37, rx: 2 }],
  ["path", "logo__book-3", { d: "M38 49h8.5l5.5-27.5h-8.5z" }],
  ["rect", "logo__shelf", { x: 9, y: 49, width: 46, height: 3.5, rx: 1.75 }],
  ["path", "logo__ribbon", { d: "M27.5 12h4.5v43l-2.25-3-2.25 3z" }],
];

export function logoMark() {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 64 64");
  svg.setAttribute("class", "logo");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  for (const [tag, className, attrs] of LOGO_SHAPES) {
    const shape = document.createElementNS(SVG_NS, tag);
    shape.setAttribute("class", className);
    for (const [key, value] of Object.entries(attrs)) shape.setAttribute(key, String(value));
    svg.append(shape);
  }
  return svg;
}

export function icon(name, label) {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "1.8");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  if (label) {
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", label);
  } else {
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
  }
  for (const d of ICONS[name] ?? []) {
    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("d", d);
    svg.append(path);
  }
  return svg;
}

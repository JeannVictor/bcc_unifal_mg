// Book cover: the image when there is one, otherwise a generated cover with the title and author,
// so a book never shows an empty box. Images load lazily and fall back to the generated cover on error.

import { h } from "../dom.js";

const TONES = 6;

/** Same title -> same color, so a generated cover is recognizable from one visit to the next. */
function toneOf(title) {
  let hash = 0;
  for (const char of String(title)) hash = (hash * 31 + char.codePointAt(0)) >>> 0;
  return (hash % TONES) + 1;
}

function generated(title, authors) {
  return h("span", { class: "cover__generated", dataset: { tone: String(toneOf(title)) }, "aria-hidden": "true" },
    h("span", { class: "cover__generated-title", text: title }),
    authors?.length ? h("span", { class: "cover__generated-author", text: authors.join(", ") }) : null);
}

/**
 * @param title book title
 * @param authors author names (used on the generated cover)
 * @param coverUrl image URL or null
 * @param size "xs" (table thumbnail), "sm", "md" (grid) or "lg" (details)
 * @param alt alternative text; empty when the title is already written next to the cover
 */
export function cover({ title, authors = [], coverUrl = null, size = "md", alt = "", status = null }) {
  const box = h("span", { class: ["cover", `cover--${size}`] });
  // optional bookmark showing the reading status (its meaning is also written next to the cover)
  if (status) box.append(h("span", { class: "cover__bookmark", dataset: { status }, "aria-hidden": "true" }));
  if (!coverUrl) {
    box.append(generated(title, size === "xs" ? [] : authors));
    return box;
  }
  const img = h("img", { class: "cover__img", src: coverUrl, alt, loading: "lazy", decoding: "async", referrerpolicy: "no-referrer" });
  img.addEventListener("error", () => img.replaceWith(generated(title, size === "xs" ? [] : authors)), { once: true });
  box.append(img);
  return box;
}

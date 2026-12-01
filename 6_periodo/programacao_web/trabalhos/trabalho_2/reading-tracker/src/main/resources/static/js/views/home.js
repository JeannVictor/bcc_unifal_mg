// Home: greeting, what you are reading, four numbers from your data and the most recent books.

import { clear, h } from "../dom.js";
import { t } from "../strings.js";
import { STATUS } from "../domain.js";
import { getBooks, getReadings } from "../store.js";
import { currentYear, formatYear } from "../utils.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";
import { cover } from "../ui/cover.js";
import { openBookDetails } from "../forms/book-details.js";

const RECENT = 6;

function partOfDay(date) {
  const hour = date.getHours();
  if (hour < 12) return "morning";
  if (hour < 18) return "afternoon";
  return "evening";
}

/** Numbers of the tiles, all computed from the readings (never typed). */
export function homeNumbers(readings, year) {
  const readIn = (y) => readings.filter((r) => r.status === STATUS.READ && r.yearRead === y).length;
  const gradedThisYear = readings.filter((r) => r.grade !== null && r.yearRead === year);
  const average = gradedThisYear.length
    ? gradedThisYear.reduce((sum, r) => sum + r.grade, 0) / gradedThisYear.length
    : null;
  return {
    readThisYear: readIn(year),
    readLastYear: readIn(year - 1),
    reading: readings.filter((r) => r.status === STATUS.READING),
    paused: readings.filter((r) => r.status === STATUS.PAUSED).length,
    wishlist: readings.filter((r) => r.status === STATUS.WANT).length,
    high: readings.filter((r) => r.status === STATUS.WANT && r.priority === "High").length,
    average,
    graded: gradedThisYear.length,
  };
}

function tile(label, value, note) {
  return h("section", { class: "tile" },
    h("h2", { class: "eyebrow", text: label }),
    h("p", { class: "tile__value", text: value }),
    h("p", { class: "tile__note", text: note }));
}

export async function renderHome(container, { refresh, user }) {
  const now = new Date();
  const part = partOfDay(now);
  const weekday = now.toLocaleDateString("en-US", { weekday: "long" });
  const date = now.toLocaleDateString("en-US", { month: "long", day: "numeric" });

  const importButton = h("a", { class: "btn btn--secondary", href: "#/data", text: t.home.import });
  const head = pageHead({
    eyebrow: t.home.dateLine(weekday, t.home.partOfDay[part], date),
    title: t.home.greeting(t.home[part], user.username),
    actions: [importButton],
    addBook: true,
  });
  head.classList.add("page-head--hero");
  const body = h("div", { class: "home" }, skeleton(4));
  clear(container).append(head, body);

  let readings;
  let books;
  try {
    [readings, books] = await Promise.all([getReadings(), getBooks()]);
  } catch (error) {
    body.replaceChildren(errorState(error, refresh));
    return;
  }

  const year = currentYear();
  const n = homeNumbers(readings, year);
  head.setMeta(n.reading.length
    ? (n.reading.length === 1 ? t.home.readingNow(n.reading[0].bookTitle) : t.home.readingMany(n.reading[0].bookTitle, n.reading.length - 1))
    : n.wishlist ? t.home.wishlistOnly(n.wishlist) : t.home.emptyLine);

  // most recent entries first; one card per book
  const booksById = new Map(books.map((b) => [b.id, b]));
  const seen = new Set();
  const recent = [...readings].sort((a, b) => b.id - a.id).filter((r) => !seen.has(r.bookId) && seen.add(r.bookId)).slice(0, RECENT);

  body.replaceChildren(
    h("div", { class: "tiles stagger" },
      tile(t.home.readIn(year), String(n.readThisYear), t.home.vsLastYear(n.readThisYear - n.readLastYear, year - 1)),
      tile(t.home.readingTile, String(n.reading.length), t.home.pausedNote(n.paused)),
      tile(t.home.wishlistTile, String(n.wishlist), t.home.highNote(n.high)),
      tile(t.home.gradeTile(year), n.average === null ? t.app.missing : n.average.toFixed(1), t.home.gradeNote(n.graded))),
    h("section", { class: "shelf", "aria-labelledby": "shelf-title" },
      h("div", { class: "shelf__head" },
        h("div", {}, h("p", { class: "eyebrow", text: t.home.shelf }), h("h2", { id: "shelf-title", class: "shelf__title", text: t.home.recent })),
        h("a", { class: "btn btn--ghost", href: "#/books", text: t.home.seeAll })),
      recent.length
        ? h("ul", { class: "shelf__row list-plain stagger" }, recent.map((reading) => {
          const book = booksById.get(reading.bookId);
          return h("li", { class: "shelf__item" },
            h("button", { class: "book-card__open", type: "button", on: { click: () => openBookDetails({ bookId: reading.bookId, onChanged: refresh }) } },
              cover({ title: reading.bookTitle, authors: reading.authorNames, coverUrl: reading.coverUrl, status: reading.status }),
              h("span", { class: "book-card__title", text: reading.bookTitle }),
              h("span", { class: "book-card__author", text: t.home.byYear(reading.authorNames.join(", "), book?.publicationYear != null ? formatYear(book.publicationYear) : null) }),
              h("span", { class: "visually-hidden", text: t.status[reading.status] })));
        }))
        : emptyState({ title: t.home.recentEmpty })),
  );
}

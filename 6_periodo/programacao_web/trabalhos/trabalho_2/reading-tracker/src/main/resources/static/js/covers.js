// Finds covers on Open Library for the books that have none. A result is accepted only when its title
// matches the book's title and, when the book has authors, one author's surname matches too:
// a wrong cover is worse than the generated one.

import { getAuthors, getBooks, saveBook, searchOpenLibrary } from "./store.js";
import { normalize } from "./utils.js";

const PARALLEL = 4;

const words = (text) => normalize(text).replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
const surname = (name) => words(name).split(" ").pop();

function titleMatches(bookTitle, docTitle) {
  const a = words(bookTitle);
  const b = words(docTitle);
  if (!a || !b) return false;
  return a === b || (a.length >= 4 && b.startsWith(`${a} `)) || (b.length >= 4 && a.startsWith(`${b} `));
}

function authorMatches(bookAuthors, docAuthors) {
  if (!bookAuthors.length) return true;
  const wanted = new Set(bookAuthors.map(surname));
  return docAuthors.some((name) => wanted.has(surname(name)));
}

export function pickCover(book, authorNames, docs) {
  return docs.find((doc) => doc.coverUrl && titleMatches(book.title, doc.title) && authorMatches(authorNames, doc.authors)) ?? null;
}

/**
 * Looks up a cover for one book that has none and saves it. Resolves with the updated book, or null.
 * Used right after a new book is saved without a cover, so most books get a real cover automatically.
 */
export async function autoCover(book, authorNames) {
  if (book.coverUrl) return null;
  try {
    const docs = await searchOpenLibrary([book.title, authorNames[0]].filter(Boolean).join(" "));
    const match = pickCover(book, authorNames, docs);
    if (!match) return null;
    const { id, title, authorIds, themeIds, publicationYear, form, mode, content } = book;
    return await saveBook({ id, title, authorIds, themeIds, publicationYear, form, mode, content, coverUrl: match.coverUrl });
  } catch {
    return null;   // no cover is fine: the generated one is shown
  }
}

/**
 * @param onProgress (done, total) => void
 * @returns { total, found, missing }
 */
export async function findMissingCovers(onProgress = () => {}) {
  const [books, authors] = await Promise.all([getBooks(), getAuthors()]);
  const authorName = new Map(authors.map((a) => [a.id, a.name]));
  const pending = books.filter((book) => !book.coverUrl);
  let done = 0;
  let found = 0;
  onProgress(done, pending.length);

  async function handle(book) {
    const names = book.authorIds.map((id) => authorName.get(id)).filter(Boolean);
    try {
      const docs = await searchOpenLibrary([book.title, names[0]].filter(Boolean).join(" "));
      const match = pickCover(book, names, docs);
      if (match) {
        const { id, title, authorIds, themeIds, publicationYear, form, mode, content } = book;
        await saveBook({ id, title, authorIds, themeIds, publicationYear, form, mode, content, coverUrl: match.coverUrl });
        found += 1;
      }
    } catch {
      // a book that fails is simply left without cover; the others go on
    }
    done += 1;
    onProgress(done, pending.length);
  }

  // a few requests at a time, to be gentle with Open Library
  const queue = [...pending];
  await Promise.all(Array.from({ length: PARALLEL }, async () => {
    while (queue.length) await handle(queue.shift());
  }));
  return { total: pending.length, found, missing: pending.length - found };
}

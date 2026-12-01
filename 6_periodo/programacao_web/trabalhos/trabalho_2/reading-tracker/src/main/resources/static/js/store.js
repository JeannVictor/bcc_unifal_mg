// All data access of the application. Every function is async and talks to the REST API with relative URLs.
// Failed requests throw ApiError with the API's own shape: { status, message, errors: [{ field, message }] }.

import { t } from "./strings.js";

export class ApiError extends Error {
  constructor(status, message, errors = []) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.errors = errors;
  }
}

const XSRF_COOKIE = "XSRF-TOKEN";
const XSRF_HEADER = "X-XSRF-TOKEN";

function readCookie(name) {
  const entry = document.cookie.split("; ").find((part) => part.startsWith(`${name}=`));
  return entry ? decodeURIComponent(entry.slice(name.length + 1)) : "";
}

// The server sets the CSRF cookie on the first request; make sure it exists before a write.
async function ensureCsrfToken() {
  if (!readCookie(XSRF_COOKIE)) {
    await fetch("/api/countries", { credentials: "same-origin" }).catch(() => {});
  }
}

async function request(method, path, body) {
  const headers = { Accept: "application/json" };
  const isForm = body instanceof FormData;   // multipart: the browser sets Content-Type with the boundary
  if (body !== undefined && !isForm) headers["Content-Type"] = "application/json";
  if (method !== "GET") {
    await ensureCsrfToken();
    headers[XSRF_HEADER] = readCookie(XSRF_COOKIE);
  }

  let response;
  try {
    response = await fetch(path, {
      method,
      headers,
      credentials: "same-origin",
      body: body === undefined || isForm ? body : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, t.app.offline);
  }

  const isJson = (response.headers.get("Content-Type") ?? "").includes("json");
  const data = response.status === 204 || !isJson ? null : await response.json().catch(() => null);

  if (!response.ok) {
    const error = new ApiError(response.status, data?.message ?? t.app.unexpected, data?.errors ?? []);
    if (response.status === 401 && !path.startsWith("/api/auth/")) {
      window.dispatchEvent(new CustomEvent("auth:required"));
    }
    throw error;
  }
  return data;
}

const get = (path) => request("GET", path);
const post = (path, body) => request("POST", path, body);
const put = (path, body) => request("PUT", path, body);
const del = (path) => request("DELETE", path);

// ---------- account ----------

export const getCurrentUser = () => get("/api/auth/me");
export const signIn = (username, password) => post("/api/auth/login", { username, password });
export const register = (username, password) => post("/api/auth/register", { username, password });
export const signOut = () => post("/api/auth/logout");

// ---------- lookups ----------

export const getCountries = () => get("/api/countries");
export const getThemes = () => get("/api/themes");
export const saveTheme = (theme) => post("/api/themes", { name: theme.name });

// ---------- authors ----------

export const getAuthors = () => get("/api/authors");

/** Creates the author when it has no id, otherwise updates it. */
export function saveAuthor(author) {
  const { id, ...data } = author;
  return id ? put(`/api/authors/${id}`, data) : post("/api/authors", data);
}

export const deleteAuthor = (id) => del(`/api/authors/${id}`);

// ---------- books ----------

export const getBooks = () => get("/api/books");
export const getBook = (id) => get(`/api/books/${id}`);

export function saveBook(book) {
  const { id, ...data } = book;
  return id ? put(`/api/books/${id}`, data) : post("/api/books", data);
}

/** Deleting a book also deletes its readings (done by the API). */
export const deleteBook = (id) => del(`/api/books/${id}`);

/** Stores an image file as the book's cover (in this application's database). Returns the updated book. */
export function uploadCover(bookId, file) {
  const form = new FormData();
  form.append("file", file);
  return put(`/api/books/${bookId}/cover`, form);
}

/** Removes the cover of a book (uploaded image and external URL). */
export const deleteCover = (bookId) => del(`/api/books/${bookId}/cover`);

// ---------- readings ----------

export const getReadings = () => get("/api/readings");
export const getBookReadings = (bookId) => get(`/api/books/${bookId}/readings`);
export const getWishlist = () => get("/api/readings/wishlist");

/** Creates a reading of the book when it has no id, otherwise updates it (the book of a reading never changes). */
export function saveReading(bookId, reading) {
  const { id, ...data } = reading;
  return id ? put(`/api/readings/${id}`, data) : post(`/api/books/${bookId}/readings`, data);
}

export const deleteReading = (id) => del(`/api/readings/${id}`);

// ---------- views computed by the API ----------

export const getBooksByCentury = () => get("/api/books/by-century");
export const getAuthorsByNationality = () => get("/api/authors/by-nationality");
export const getStats = () => get("/api/stats");

// ---------- data ----------

export const exportData = () => get("/api/export");
/** Replaces all data of the user; the API recreates themes, authors, books and readings and maps the old ids. */
export const importData = (data) => post("/api/import", data);
export const resetData = () => post("/api/reset");

// ---------- Open Library (external, FR-14) ----------

const OPEN_LIBRARY = "https://openlibrary.org/search.json";
// default=false: a missing cover answers 404 (and the app shows its generated cover) instead of a blank image
const openLibraryCover = (coverId, size) => `https://covers.openlibrary.org/b/id/${coverId}-${size}.jpg?default=false`;

export async function searchOpenLibrary(query) {
  const params = new URLSearchParams({ q: query, fields: "key,title,author_name,first_publish_year,cover_i", limit: "8" });
  let response;
  try {
    response = await fetch(`${OPEN_LIBRARY}?${params}`);
  } catch {
    throw new ApiError(0, t.books.openLibraryFailed);
  }
  if (!response.ok) throw new ApiError(response.status, t.books.openLibraryFailed);
  const data = await response.json();
  return (data.docs ?? []).map((doc) => ({
    key: doc.key,
    title: doc.title ?? "",
    authors: doc.author_name ?? [],
    year: Number.isInteger(doc.first_publish_year) ? doc.first_publish_year : null,
    coverUrl: Number.isInteger(doc.cover_i) ? openLibraryCover(doc.cover_i, "M") : null,
    coverThumb: Number.isInteger(doc.cover_i) ? openLibraryCover(doc.cover_i, "S") : null,
  }));
}

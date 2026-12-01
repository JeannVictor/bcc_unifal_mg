# Reading Tracker

Full-stack web application that replaces a reading log kept in a Word document. It manages authors, books and readings, keeps the reading log and the wishlist in the same place, and computes the views (books by century, authors by nationality, statistics) from the data instead of typing them by hand.

Semester assignment for **Web Programming** (Programação Web), Bachelor's in Computer Science, UNIFAL-MG, 2026 – Prof. Rodrigo Martins Pagliares.

## Team

| Name | Student ID |
|---|---|
| Jeann Victor Batista | 2024.1.08.014 |
| Nicolas Rodrigues Teixeira de Oliveira | 2023.1.08.047 |
| Thallysson Luis Teixeira de Carvalho | _to fill in_ |
| Thiago Martins da Silva | _to fill in_ |
| Pedro Augusto de Souza Finochio | _to fill in_ |

**Video:** _link to be added_

## The assignment

### The problem

A reader keeps the books they have read, and the books they want to read, in a Word document (`How_Books_Read_Currently_Tracked.pdf`, the requirements source). The document has the problems the application must solve:

- **Inconsistent structure.** Recent years record year, form, mode, content and theme; older years only title, author and grade.
- **Mixed languages and values.** "Romance" next to "Novel", "Prosa" next to "Prose", grades written as "7", "7,0", "7.5" and "7,5".
- **One author, many spellings** (Dostoevsky / Dostoiévski, Chekhov / Tchekhov) and **typos** ("Ray Bradburry", "2001 - A Space Oddity").
- **Views kept by hand fall out of date.** The lists of books by century and of authors by nationality are incomplete, misnumbered and inconsistently classified.
- **The wishlist is mixed with the reading log**, often without author, year or grade, sometimes with a note on who recommended the book.
- **Missing data.** Many entries lack a grade, a year or a classification, and nothing shows which ones still need attention.

The application replaces the document with structured data, validated input and views computed automatically. The interface and its controlled values are in US English; book titles and author names stay as recorded, in their original language. Interface text is kept in one place so it could be translated later.

### Deliveries

| Delivery | Due (Brasília time) | Scope | Points |
|---|---|---|---|
| 1 – Frontend | Nov 20, 2026, 23:59 | Complete interface in vanilla HTML, CSS and JavaScript, data stored in the browser (`localStorage`) | 5.0 |
| 2 – Full stack | Dec 11, 2026, 23:59 | Spring Boot REST API, persistence, and the Delivery 1 frontend switched to the API | 5.0 |

The assignment is worth 10 points (weight 0.3 in the course grade). Teams have up to 5 students. The work is submitted by email with the link to a public GitHub repository, a self-assessment (0.0–5.0) and a video of up to 15 minutes: first a demo of every requirement (including data surviving a restart), then a walkthrough of controllers, services, repositories, persistence configuration and the frontend API calls.

**This team delivers both parts together, in a single submission:** this repository contains the full-stack application (Delivery 2), whose frontend covers everything asked in Delivery 1.

### Technical constraints

| Layer | Required | Allowed | Not allowed |
|---|---|---|---|
| Frontend | Vanilla HTML, CSS and JavaScript; `fetch` | Chart.js or a similar small charting library, Google Fonts, icon fonts | Frameworks and UI libraries (React, Vue, Angular, jQuery, Bootstrap, Tailwind…), TypeScript, npm, bundlers |
| Backend | Java 21+, Spring Boot 4.x, Maven or Gradle, REST with JSON | Spring Web, Spring Data JPA, Bean Validation, Lombok, a database driver (e.g. H2 and its console), DevTools, test starter | Server-side HTML (Thymeleaf, JSP) |
| Persistence | Data survives a restart | Any option (H2 in a file is the recommended one) | Data kept only in memory |

Any other library needs the instructor's approval by email, recorded in the README. Code must be organized in **controllers** (HTTP), **services** (rules) and **repositories** (data). The whole application starts with one command, `./mvnw spring-boot:run`, with nothing installed besides Java.

### Domain model

- **Author** – name (required, unique ignoring case), nationality (one country from a fixed list), birth date (not in the future), death date (after the birth date).
- **Book** – title (required), zero or more authors (chosen from existing ones, never retyped), original publication year (not in the future, negative = BC, year 0 invalid), form, mode of expression, content and themes (chosen or created on the spot, no duplicates). A book may be saved with only its title.
- **Reading** – one time the person read, or plans to read, a book. Status (*Want to read*, *Reading*, *Paused*, *Read*, *Abandoned*), year read (required when *Read*, optional when *Abandoned*, empty otherwise; not before the publication year), grade (0.0–10.0 in steps of 0.5), recommended by, priority (*Low*, *Medium*, *High*, only for *Want to read*) and notes.
- **Theme** and **Country** – simple records with an ID and a name. Countries come from the seed and cannot be changed through the application.

Keeping books and readings apart lets a book be read more than once and puts the wishlist and the reading log in the same place: a book on the wishlist is a book with one reading whose status is *Want to read*.

### Seed data

The instructor provides the cleaned reading log as `seed.json` (`src/main/resources/seed.json`): 143 readings from 2021 to 2026, 143 books, 101 authors, 132 themes and 27 countries. Many records are incomplete on purpose (books with only a title, authors without dates, no form or theme before 2024), and every view must handle those gaps. The seed is loaded on first use only; *Reset data* deletes everything and loads it again.

## Requirement checklist

Core requirements (FR-01 to FR-07) are mandatory; FR-08 to FR-18 are optional exercises.

| ID | Requirement | Status | Where |
|---|---|---|---|
| FR-01 | Manage authors (an author linked to a book cannot be deleted; the message names the books) | ✅ Implemented | Authors page; `AuthorController`, `AuthorService` |
| FR-02 | Manage books (authors and themes chosen from existing records, new theme on the spot) | ✅ Implemented | Books page and book form; `BookController`, `BookService` |
| FR-03 | Manage readings (first reading in the book form; deleting a book says how many readings go with it) | ✅ Implemented | Book form, book details; `ReadingController`, `ReadingService` |
| FR-04 | Status workflow (year required for *Read*, priority cleared when leaving *Want to read*, confirmation before clearing values) | ✅ Implemented | Reading form; `ReadingService` |
| FR-05 | Reading log, sortable by every column, missing values as "-" and sorted last | ✅ Implemented | Log page (`js/views/log.js`, `js/log-model.js`) |
| FR-06 | Validation in the form, with a message next to each field, checked again on the server | ✅ Implemented | `js/validation.js`; DTO annotations and services; `GlobalExceptionHandler` |
| FR-07 | Seed data on first use; *Reset data* after confirmation | ✅ Implemented | Data page; `SeedLoader`, `SeedService`, `POST /api/reset` |
| FR-08 | Filters and search on the reading log | ✅ Implemented | Log page; query parameters of `GET /api/readings` |
| FR-09 | Wishlist sorted by priority, with who recommended each book | ✅ Implemented | Wishlist page; `GET /api/readings/wishlist` |
| FR-10 | Books by century (with *Unknown century*) | ✅ Implemented | Views page; `GET /api/books/by-century` |
| FR-11 | Authors by nationality, with dates, age and books read (with *Unknown*) | ✅ Implemented | Views page; `GET /api/authors/by-nationality` |
| FR-12 | Statistics (books per year, averages per year, nationality and form, top 10) | ✅ Implemented | Stats page; `GET /api/stats` |
| FR-13 | Charts | ✅ Implemented | Stats page, Chart.js (`js/charts.js`) |
| FR-14 | Autofill from Open Library | ✅ Implemented | Book form; `searchOpenLibrary` in `js/store.js` |
| FR-15 | Import and export (JSON) | ✅ Implemented | Data page; `GET /api/export`, `POST /api/import` |
| FR-16 | Users and login, each with a private list | ✅ Implemented | Sign-in page; Spring Security, `AuthController` |
| FR-17 | External database with Docker | ❌ Not implemented | — |
| FR-18 | DTOs and global error handling | ✅ Implemented | `dto/request`, `dto/response`; `GlobalExceptionHandler` |

Extras beyond the statement: book covers (real covers for 133 of the 143 seed books, search on Open Library, or upload of an image), a Home page with a summary of the year, and interactive API documentation (Swagger UI).

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS and JavaScript modules (no framework, no build step), Chart.js 4 from a CDN, Google Fonts (DM Serif Display, Plus Jakarta Sans) |
| Backend | Java 21, Spring Boot 4.1, Spring Web, Spring Data JPA, Bean Validation, Spring Security, Lombok |
| Persistence | H2 stored in a file (`./data/readingtracker`) |
| API documentation | springdoc-openapi (Swagger UI) |
| Build | Maven (wrapper included) |

### Libraries outside the allowed list

| Library | Why | Approval |
|---|---|---|
| Spring Security | Login and private lists (FR-16) | Allowed by the statement for FR-16 |
| springdoc-openapi | Interactive API documentation at `/docs` | Approved by the instructor |

## Running

Requires only **Java 21 or newer** (the project targets Java 21; it was tested with OpenJDK 25). From the project folder:

```bash
./mvnw spring-boot:run
```

On Windows: `mvnw.cmd spring-boot:run`.

| URL | What |
|---|---|
| http://localhost:8080 | Application |
| http://localhost:8080/docs | Interactive API documentation (Swagger UI) |
| http://localhost:8080/api-docs | OpenAPI 3 specification (JSON) |
| http://localhost:8080/h2-console | H2 console (JDBC URL `jdbc:h2:file:./data/readingtracker`, user `sa`, no password) |

On the first run the database is empty: the countries of `seed.json` are loaded and a **demo account** is created with the seed data:

| Username | Password |
|---|---|
| `demo` | `demo1234` |

Every new account also starts with the seed data. Data survives restarts. To start over with IDs from 1, stop the application, delete the `data/` folder and start it again.

## Project structure

```
src/main/java/br/edu/unifal/reading_tracker/
├── controller/   HTTP only: routes, status codes, request/response DTOs
├── service/      Business rules and validation (Section 4 rules)
├── repository/   Spring Data JPA repositories and filter specifications
├── entity/       JPA entities (Author, Book, Reading, Theme, Country, AppUser, BookCover)
├── dto/          Request and response classes (the API never exposes entities)
├── exception/    Exceptions and the global handler (one error format)
├── security/     Current user and login
├── seed/         Shape of seed.json
└── config/       Security, OpenAPI and the seed loader (CommandLineRunner)

src/main/resources/
├── seed.json          Instructor's seed data (unchanged)
├── seed-covers.json   Real covers for the seed books
└── static/            Frontend served by Spring Boot
    ├── index.html
    ├── css/           tokens, base, layout, components, views
    └── js/
        ├── store.js       The only module that talks to the API
        ├── validation.js  Form rules (same as the server)
        ├── charts.js      Chart.js charts
        ├── strings.js     All interface text
        ├── views/         One module per page
        ├── forms/         Author, book and reading forms
        └── ui/            Dialogs, toasts, navigation, covers
```

## API

Base path: `/api`. All requests and responses use `application/json`.

### Authentication (FR-16)

Each user has a **private** set of authors, books, themes and readings; only the country list is shared. A record of another user answers `404`, as if it did not exist.

- Authentication uses a **session**: `POST /api/auth/register` or `POST /api/auth/login` returns a `JSESSIONID` cookie, sent automatically by the browser on the next requests.
- Every `/api` endpoint requires the session and answers `401` without it, except `POST /api/auth/register`, `POST /api/auth/login` and `GET /api/countries`.
- **CSRF protection.** The server sets an `XSRF-TOKEN` cookie; every `POST`, `PUT` and `DELETE` must send its value in the `X-XSRF-TOKEN` header, or it answers `403`. Swagger UI already does this, so you can log in there and try every endpoint.
- Passwords are stored only as BCrypt hashes.

```js
// Frontend: any request first (e.g. GET /api/countries) creates the XSRF-TOKEN cookie
const xsrf = () => decodeURIComponent(document.cookie.match(/XSRF-TOKEN=([^;]+)/)?.[1] ?? '');

await fetch('/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', 'X-XSRF-TOKEN': xsrf() },
  body: JSON.stringify({ username: 'demo', password: 'demo1234' })
});
```

### Endpoints

All endpoints except the first three public ones may also answer `401` (no session).

| Method | Path | Purpose | Success | Errors |
|---|---|---|---|---|
| `POST` | `/api/auth/register` | Create an account (with the seed data) and log in — **public** | 201 | 400, 409 |
| `POST` | `/api/auth/login` | Log in — **public** | 200 | 400, 401 |
| `GET` | `/api/countries` | List countries (fixed list) — **public** | 200 | |
| `POST` | `/api/auth/logout` | Log out | 204 | |
| `GET` | `/api/auth/me` | Current user | 200 | |
| `GET` | `/api/authors` | List authors | 200 | |
| `POST` | `/api/authors` | Create an author | 201 | 400, 409 |
| `GET` | `/api/authors/{id}` | Get one author | 200 | 404 |
| `PUT` | `/api/authors/{id}` | Update an author | 200 | 400, 404, 409 |
| `DELETE` | `/api/authors/{id}` | Delete an author (refused if linked to books) | 204 | 404, 409 |
| `GET` | `/api/books` | List books | 200 | |
| `POST` | `/api/books` | Create a book | 201 | 400 |
| `GET` | `/api/books/{id}` | Get one book | 200 | 404 |
| `PUT` | `/api/books/{id}` | Update a book | 200 | 400, 404 |
| `DELETE` | `/api/books/{id}` | Delete a book, its readings and its cover | 204 | 404 |
| `PUT` | `/api/books/{id}/cover` | Upload a cover image (multipart, part `file`) | 200 | 400, 404 |
| `GET` | `/api/books/{id}/cover` | Uploaded cover image | 200 | 404 |
| `DELETE` | `/api/books/{id}/cover` | Remove the cover (uploaded or external) | 204 | 404 |
| `GET` | `/api/books/{id}/readings` | List the readings of a book | 200 | 404 |
| `POST` | `/api/books/{id}/readings` | Add a reading to a book | 201 | 400, 404 |
| `GET` | `/api/readings` | List readings (reading log), with optional filters (FR-08) | 200 | |
| `GET` | `/api/readings/wishlist` | Readings with status *Want to read*, by priority (FR-09) | 200 | |
| `PUT` | `/api/readings/{id}` | Update a reading | 200 | 400, 404 |
| `DELETE` | `/api/readings/{id}` | Delete a reading | 204 | 404 |
| `GET` | `/api/themes` | List themes | 200 | |
| `POST` | `/api/themes` | Create a theme | 201 | 400, 409 |
| `GET` | `/api/themes/{id}` | Get one theme | 200 | 404 |
| `GET` | `/api/books/by-century` | Books grouped by century (FR-10) | 200 | |
| `GET` | `/api/authors/by-nationality` | Authors grouped by country, with age and books read (FR-11) | 200 | |
| `GET` | `/api/stats` | Reading statistics (FR-12) | 200 | |
| `POST` | `/api/reset` | Delete the user's data and load the seed again | 204 | |
| `GET` | `/api/export` | Download the user's data as JSON (FR-15) | 200 | |
| `POST` | `/api/import` | Replace the user's data with a JSON file (FR-15) | 200 | 400 |

> **About IDs.** IDs are generated by the database and are never reused. After `POST /api/reset` the same records come back with new IDs, so the IDs in the examples below are only illustrative.

### Error format

Every `400`, `401`, `403`, `404`, `409` and `500` response has the same body. `errors` has one entry per invalid field for `400` and is empty otherwise.

| Status | Meaning |
|---|---|
| `400` | Validation failed or malformed JSON |
| `401` | Not logged in (`Authentication required`) or wrong credentials (`Invalid username or password`) |
| `403` | Missing or invalid CSRF token |
| `404` | Not found, or belongs to another user |
| `409` | Duplicate username, author or theme name; author linked to books |
| `500` | Unexpected error (`Unexpected error`; details only in the server log) |

```json
{
  "status": 400,
  "message": "Validation failed",
  "errors": [
    { "field": "yearRead", "message": "Year read is required when status is Read" },
    { "field": "grade", "message": "Grade must be in steps of 0.5" }
  ]
}
```

```json
{
  "status": 409,
  "message": "Author is linked to 2 books: Crime and Punishment, The Idiot",
  "errors": []
}
```

A request with malformed JSON (for example `"birthDate": "abc"`) returns `400` with the message `Malformed JSON request`.

### Validation rules

**Author**

| Field | Required | Rules |
|---|---|---|
| `name` | yes | Unique per user, ignoring upper/lower case (`409` if repeated) |
| `countryId` | no | Must be an id from `GET /api/countries` |
| `birthDate` | no | `yyyy-MM-dd`; not in the future |
| `deathDate` | no | `yyyy-MM-dd`; after `birthDate` |

**Book**

| Field | Required | Rules |
|---|---|---|
| `title` | yes | |
| `authorIds` | no | Ids of existing authors |
| `themeIds` | no | Ids of existing themes; duplicates are ignored |
| `publicationYear` | no | Not 0 and not in the future; negative means BC (e.g. `-429`) |
| `form` | no | `Novel`, `Novella`, `Short Story`, `Short Story Collection`, `Play`, `Essay`, `Treatise`, `Diary`, `Graphic Novel` |
| `mode` | no | `Prose`, `Drama`, `Poetry`, `Sequential Art` |
| `content` | no | `Fiction`, `Non-fiction` |
| `coverUrl` | no | External image, `http://` or `https://`, up to 2048 characters |

**Book covers.** A book shows either an external image (`coverUrl`, e.g. from Open Library) or an image uploaded to the application (`PUT /api/books/{id}/cover`: JPEG, PNG, WebP or GIF, up to 2 MB, stored in the database in the `book_cover` table). In responses, `coverUrl` is the image to display: for an uploaded image it points to `/api/books/{id}/cover?v=...`, and `coverUploaded` is `true`. A new external URL replaces an uploaded image. Exports keep external URLs; uploaded images stay in the database. Books without a cover get a generated cover in the interface.

**Seed covers.** `src/main/resources/seed-covers.json` maps each book of the instructor's `seed.json` (left unchanged) to a real cover: 133 of 143 books, from Open Library and Wikipedia, each matched by title and author and checked by hand. Every new account and every reset starts with these covers, and at startup books from the seed that still have no cover receive theirs. A new book saved without a cover gets one from Open Library automatically when its title and author match.

**Reading**

| Field | Want to read | Reading | Paused | Read | Abandoned |
|---|---|---|---|---|---|
| `yearRead` | empty | empty | empty | **required** | optional |
| `grade` | empty | empty | empty | optional | optional |
| `priority` | optional | empty | empty | empty | empty |

- `status` is required: `Want to read`, `Reading`, `Paused`, `Read`, `Abandoned`.
- `yearRead` cannot be in the future or before the book's publication year.
- `grade` goes from `0.0` to `10.0` in steps of `0.5`.
- `priority` is `Low`, `Medium` or `High`.
- `recommendedBy` is free text; `notes` is up to 4000 characters.

**Theme**: `name` is required and unique per user, ignoring upper/lower case.

**Account**

| Field | Required | Rules |
|---|---|---|
| `username` | yes | 3 to 30 letters, digits, `.`, `-` or `_`; unique, ignoring upper/lower case (`409` if taken) |
| `password` | yes | 8 to 72 characters |

### Examples

#### Auth

`POST /api/auth/register`

```json
{ "username": "ana", "password": "12345678" }
```

`201 Created` (the session cookie is set and the account already has the seed data)

```json
{ "id": 2, "username": "ana" }
```

`POST /api/auth/register` with `{ "username": "ANA", "password": "12345678" }` → `409 Conflict`

```json
{ "status": 409, "message": "Username already taken: ANA", "errors": [] }
```

`POST /api/auth/login`

```json
{ "username": "demo", "password": "demo1234" }
```

`200 OK`

```json
{ "id": 1, "username": "demo" }
```

`POST /api/auth/login` with a wrong password → `401 Unauthorized`

```json
{ "status": 401, "message": "Invalid username or password", "errors": [] }
```

`GET /api/auth/me` → `200 OK`

```json
{ "id": 1, "username": "demo" }
```

`GET /api/books` without a session → `401 Unauthorized`

```json
{ "status": 401, "message": "Authentication required", "errors": [] }
```

`POST /api/books` without the `X-XSRF-TOKEN` header → `403 Forbidden`

```json
{ "status": 403, "message": "Access denied (missing or invalid CSRF token)", "errors": [] }
```

`POST /api/auth/logout` → `204 No Content`

#### Authors

`POST /api/authors`

```json
{ "name": "Hilda Hilst", "countryId": 3, "birthDate": "1930-04-21", "deathDate": "2004-02-04" }
```

`201 Created`

```json
{ "id": 102, "name": "Hilda Hilst", "countryId": 3, "birthDate": "1930-04-21", "deathDate": "2004-02-04" }
```

`GET /api/authors` → `200 OK`

```json
[
  { "id": 1, "name": "Alexander Pushkin", "countryId": 1, "birthDate": "1799-06-05", "deathDate": "1837-02-09" },
  { "id": 4, "name": "Fyodor Dostoevsky", "countryId": 1, "birthDate": "1821-11-11", "deathDate": "1881-02-09" }
]
```

`GET /api/authors/4` → `200 OK`

```json
{ "id": 4, "name": "Fyodor Dostoevsky", "countryId": 1, "birthDate": "1821-11-11", "deathDate": "1881-02-09" }
```

`PUT /api/authors/102`

```json
{ "name": "Hilda Hilst", "countryId": 3, "birthDate": "1930-04-21", "deathDate": null }
```

`200 OK`

```json
{ "id": 102, "name": "Hilda Hilst", "countryId": 3, "birthDate": "1930-04-21", "deathDate": null }
```

`DELETE /api/authors/102` → `204 No Content`

`DELETE /api/authors/4` (author linked to books) → `409 Conflict`

```json
{ "status": 409, "message": "Author is linked to 6 books: Noites Brancas, The Brothers Karamazov, The Dream of a Ridiculous Man, The House of the Dead, The Crocodile, The Idiot", "errors": [] }
```

#### Books

`POST /api/books`

```json
{
  "title": "Demons",
  "authorIds": [4],
  "themeIds": [10],
  "publicationYear": 1872,
  "form": "Novel",
  "mode": "Prose",
  "content": "Fiction"
}
```

`201 Created`

```json
{
  "id": 144,
  "title": "Demons",
  "authorIds": [4],
  "publicationYear": 1872,
  "form": "Novel",
  "mode": "Prose",
  "content": "Fiction",
  "themeIds": [10]
}
```

`GET /api/books` → `200 OK`

```json
[
  { "id": 1, "title": "Dom Quixote (adaptação)", "authorIds": [79], "publicationYear": null, "form": null, "mode": null, "content": null, "themeIds": [] },
  { "id": 58, "title": "The Brothers Karamazov", "authorIds": [4], "publicationYear": 1880, "form": "Novel", "mode": "Prose", "content": "Fiction", "themeIds": [10, 23, 27, 28] }
]
```

`GET /api/books/58` → `200 OK`

```json
{ "id": 58, "title": "The Brothers Karamazov", "authorIds": [4], "publicationYear": 1880, "form": "Novel", "mode": "Prose", "content": "Fiction", "themeIds": [10, 23, 27, 28] }
```

`PUT /api/books/144`

```json
{ "title": "Demons", "authorIds": [4], "themeIds": [], "publicationYear": 1872, "form": "Novel", "mode": "Prose", "content": "Fiction" }
```

`200 OK`

```json
{ "id": 144, "title": "Demons", "authorIds": [4], "publicationYear": 1872, "form": "Novel", "mode": "Prose", "content": "Fiction", "themeIds": [] }
```

`DELETE /api/books/144` → `204 No Content` (its readings are deleted too)

`POST /api/books` with invalid data

```json
{ "title": "Test", "authorIds": [99999], "publicationYear": 0, "form": "Romance" }
```

`400 Bad Request`

```json
{
  "status": 400,
  "message": "Validation failed",
  "errors": [
    { "field": "publicationYear", "message": "Publication year cannot be 0" },
    { "field": "form", "message": "Invalid form: Romance" },
    { "field": "authorIds", "message": "Author ids not found: [99999]" }
  ]
}
```

#### Readings

`POST /api/books/58/readings`

```json
{ "status": "Want to read", "recommendedBy": "Maria", "priority": "High" }
```

`201 Created`

```json
{
  "id": 144,
  "bookId": 58,
  "bookTitle": "The Brothers Karamazov",
  "authorNames": ["Fyodor Dostoevsky"],
  "status": "Want to read",
  "yearRead": null,
  "grade": null,
  "recommendedBy": "Maria",
  "priority": "High",
  "notes": null
}
```

`GET /api/books/58/readings` → `200 OK`

```json
[
  { "id": 58, "bookId": 58, "bookTitle": "The Brothers Karamazov", "authorNames": ["Fyodor Dostoevsky"], "status": "Read", "yearRead": 2024, "grade": 9.0, "recommendedBy": null, "priority": null, "notes": null },
  { "id": 144, "bookId": 58, "bookTitle": "The Brothers Karamazov", "authorNames": ["Fyodor Dostoevsky"], "status": "Want to read", "yearRead": null, "grade": null, "recommendedBy": "Maria", "priority": "High", "notes": null }
]
```

`GET /api/readings` → `200 OK`

```json
[
  { "id": 1, "bookId": 1, "bookTitle": "Dom Quixote (adaptação)", "authorNames": ["Miguel de Cervantes"], "status": "Read", "yearRead": 2021, "grade": 8.0, "recommendedBy": null, "priority": null, "notes": null }
]
```

`PUT /api/readings/144` (moving from the wishlist to *Read*: the priority must be cleared)

```json
{ "status": "Read", "yearRead": 2025, "grade": 9.5, "recommendedBy": "Maria", "priority": null, "notes": "Loved the Grand Inquisitor chapter." }
```

`200 OK`

```json
{
  "id": 144,
  "bookId": 58,
  "bookTitle": "The Brothers Karamazov",
  "authorNames": ["Fyodor Dostoevsky"],
  "status": "Read",
  "yearRead": 2025,
  "grade": 9.5,
  "recommendedBy": "Maria",
  "priority": null,
  "notes": "Loved the Grand Inquisitor chapter."
}
```

`DELETE /api/readings/144` → `204 No Content`

`POST /api/books/58/readings` with invalid data

```json
{ "status": "Paused", "yearRead": 2020, "grade": 7, "priority": "Low" }
```

`400 Bad Request`

```json
{
  "status": 400,
  "message": "Validation failed",
  "errors": [
    { "field": "yearRead", "message": "Year read is not allowed for status Paused" },
    { "field": "grade", "message": "Grade is only allowed for Read or Abandoned" },
    { "field": "priority", "message": "Priority is only allowed for Want to read" }
  ]
}
```

#### Themes

`POST /api/themes`

```json
{ "name": "Guilt" }
```

`201 Created`

```json
{ "id": 136, "name": "Guilt" }
```

`GET /api/themes` → `200 OK`

```json
[
  { "id": 76, "name": "Absurdism" },
  { "id": 110, "name": "Academic" }
]
```

`GET /api/themes/76` → `200 OK`

```json
{ "id": 76, "name": "Absurdism" }
```

`POST /api/themes` with `{ "name": "absurdism" }` → `409 Conflict`

```json
{ "status": 409, "message": "Theme already exists: absurdism", "errors": [] }
```

#### Countries

`GET /api/countries` → `200 OK`

```json
[
  { "id": 15, "name": "Angola" },
  { "id": 10, "name": "Argentina" },
  { "id": 3, "name": "Brazil" }
]
```

#### Reset

`POST /api/reset` (no body) → `204 No Content`

The logged-in user's authors, books, themes and readings are deleted and `seed.json` is loaded again into that account, in a single transaction. Other users are not affected. The records come back with new IDs.

#### Filters and wishlist (FR-08, FR-09)

`GET /api/readings` accepts these optional query parameters. They can be combined; a reading is returned only when it matches all of them.

| Parameter | Matches |
|---|---|
| `status` | Exact status, e.g. `Read` |
| `yearRead` | Year read, e.g. `2021` |
| `authorId` | One of the book's authors |
| `form` | Form of the book, e.g. `Novel` |
| `themeId` | One of the book's themes |
| `q` | Part of the book title or of an author name, ignoring upper/lower case |

`GET /api/readings?status=Read&q=dosto` → `200 OK`

```json
[
  { "id": 58, "bookId": 58, "bookTitle": "The Brothers Karamazov", "authorNames": ["Fyodor Dostoevsky"], "status": "Read", "yearRead": 2024, "grade": 9.0, "recommendedBy": null, "priority": null, "notes": null }
]
```

`GET /api/readings/wishlist` → `200 OK`, readings with status *Want to read* sorted by priority (`High`, `Medium`, `Low`, then none) and title:

```json
[
  { "id": 130, "bookId": 130, "bookTitle": "Jubiabá", "authorNames": ["Jorge Amado"], "status": "Want to read", "yearRead": null, "grade": null, "recommendedBy": "Maria", "priority": "High", "notes": null }
]
```

#### Views (FR-10, FR-11)

`GET /api/books/by-century` → `200 OK`. Groups in chronological order (BC first); books without a publication year are in the last group, *Unknown century*.

```json
[
  { "century": "5th century BC", "centuryNumber": -5, "books": [ { "id": 99, "title": "A Arte da Guerra", "publicationYear": -500, "authorNames": ["Sun Tzu"] }, { "id": 100, "title": "Édipo Rei", "publicationYear": -429, "authorNames": ["Sophocles"] } ] },
  { "century": "19th century", "centuryNumber": 19, "books": [ { "id": 58, "title": "The Brothers Karamazov", "publicationYear": 1880, "authorNames": ["Fyodor Dostoevsky"] } ] },
  { "century": "Unknown century", "centuryNumber": null, "books": [ { "id": 1, "title": "Dom Quixote (adaptação)", "publicationYear": null, "authorNames": ["Miguel de Cervantes"] } ] }
]
```

`GET /api/authors/by-nationality` → `200 OK`. Countries by name; authors without a nationality are in the last group, *Unknown*. `age` is the age at death, or the current age if alive, and `null` without a birth date. `booksRead` lists the author's books with at least one reading with status *Read*.

```json
[
  {
    "countryId": 1,
    "country": "Russia",
    "authors": [
      {
        "id": 4, "name": "Fyodor Dostoevsky", "birthDate": "1821-11-11", "deathDate": "1881-02-09", "age": 59,
        "booksRead": [ { "id": 58, "title": "The Brothers Karamazov", "publicationYear": 1880, "authorNames": ["Fyodor Dostoevsky"] } ]
      }
    ]
  }
]
```

#### Statistics (FR-12)

`GET /api/stats` → `200 OK`

- `booksReadPerYear` counts only readings with status *Read*.
- Averages count only graded readings (rounded to 2 decimals); `readings` is how many were averaged.
- `averageGradeByNationality` uses the nationality of the book's authors: a book with authors from two countries counts for both, books without authors are left out, and authors without a nationality form the *Unknown* group (always last). Books without a form are in the *Unknown* group of `averageGradeByForm`.
- `topBooks` are the 10 books with the highest average grade.

```json
{
  "booksReadPerYear": [ { "year": 2021, "count": 20 }, { "year": 2022, "count": 19 } ],
  "averageGradePerYear": [ { "year": 2021, "average": 7.93, "readings": 20 } ],
  "averageGradeByNationality": [ { "name": "Colombia", "average": 9.0, "readings": 1 }, { "name": "Russia", "average": 8.17, "readings": 6 } ],
  "averageGradeByForm": [ { "name": "Diary", "average": 8.5, "readings": 1 }, { "name": "Unknown", "average": 7.78, "readings": 54 } ],
  "topBooks": [ { "bookId": 1, "title": "Admirável Mundo Novo", "authorNames": ["Aldous Huxley"], "averageGrade": 9.0, "readings": 1 } ]
}
```

#### Export and import (FR-15)

`GET /api/export` → `200 OK`, downloaded as `reading-tracker-YYYY-MM-DD.json`. Same format as `seed.json`: `countries`, `themes`, `authors`, `books` and `readings`.

```json
{
  "countries": [ { "id": 1, "name": "Russia" } ],
  "themes": [ { "id": 10, "name": "Philosophical" } ],
  "authors": [ { "id": 4, "name": "Fyodor Dostoevsky", "countryId": 1, "birthDate": "1821-11-11", "deathDate": "1881-02-09" } ],
  "books": [ { "id": 58, "title": "The Brothers Karamazov", "authorIds": [4], "publicationYear": 1880, "form": "Novel", "mode": "Prose", "content": "Fiction", "themeIds": [10] } ],
  "readings": [ { "id": 58, "bookId": 58, "status": "Read", "yearRead": 2024, "grade": 9.0, "recommendedBy": null, "priority": null, "notes": null } ]
}
```

`POST /api/import` with a file in that format → `200 OK`

```json
{ "themes": 135, "authors": 101, "books": 143, "readings": 143 }
```

- The import **replaces** all the user's data. `seed.json` itself can be imported.
- IDs in the file only link the records to each other; the database creates new ones. Countries are matched by name.
- Every record is checked with the same rules as the other endpoints. The import stops at the first invalid record and changes nothing; the field names say which record failed:

```json
{ "status": 400, "message": "Validation failed", "errors": [ { "field": "books[0].authorIds", "message": "Author 99999 not found in the file" } ] }
```

## AI usage

| Tool | Used for | Parts affected |
|---|---|---|
| Claude Code (Anthropic, Claude Opus) | **Mandatory backend: written by the team.** The AI only explained Spring Boot, JPA, REST and validation concepts and reviewed the team's code, pointing out fixes | Entities, repositories, services and controllers for authors, books, readings, themes, countries and reset (FR-01 to FR-07) |
| Claude Code (Anthropic, Claude Opus) | **Optional backend: guided by the AI.** It proposed and generated most of the code, following the team's decisions on what to build | FR-08 to FR-12, FR-15, FR-16 and FR-18: `SecurityConfig`, `security/`, `AuthController`, `ReportService`, `DataService`, `ReadingSpecifications`, `GlobalExceptionHandler`, `OpenApiConfig` |
| Claude Code (Anthropic, Claude Opus) | **Frontend: entirely generated by the AI.** The team contributed the ideas, the specification and the changes requested along the way (layout, colors, covers, pages) | `src/main/resources/static/` (HTML, CSS and JavaScript) |
| Claude Code (Anthropic, Claude Opus) | Book covers: generated the cover feature and found the seed covers on Open Library and Wikipedia | `BookCover`, `BookCoverService`, `seed-covers.json`, `js/covers.js`, `js/forms/cover-picker.js` |
| Claude Code (Anthropic, Claude Opus) | Wrote this README and the API documentation | `README.md` |

Every member reviewed and is able to explain the code above.

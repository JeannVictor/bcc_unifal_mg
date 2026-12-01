# Reading Tracker

Full-stack web application that replaces a reading log kept in a Word document. It manages authors, books and readings, keeps the reading log and the wishlist in the same place, and computes the views (books by century, authors by nationality, statistics) from the data instead of typing them by hand.

Semester assignment for **Web Programming** (Programação Web), Bachelor's in Computer Science, UNIFAL-MG, 2026 – Prof. Rodrigo Martins Pagliares.

## Team

| Name | Student ID |
|---|---|
| Jeann Victor Batista | 2024.1.08.014 |
| Nicolas Rodrigues Teixeira de Oliveira | 2023.1.08.047 |
| Thallysson Luis Teixeira de Carvalho | 2024.1.08.022 |
| Thiago Martins da Silva | 2024.1.08.023 |
| Pedro Augusto de Souza Finochio | 2024.1.08.020 |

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

REST API with JSON under `/api`. The full reference, with every field, rule and response, is generated from the code and can be tried in the browser at **http://localhost:8080/docs** (Swagger UI; OpenAPI 3 at `/api-docs`).

Every endpoint requires a logged-in session, except register, login and the country list. In Swagger UI, call `POST /api/auth/login` with `demo` / `demo1234` first. Each user sees only their own data.

### Endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/auth/register` | Create an account (starts with the seed data) and log in |
| `POST` | `/api/auth/login` | Log in |
| `POST` | `/api/auth/logout` | Log out |
| `GET` | `/api/auth/me` | Current user |
| `GET`, `POST` | `/api/authors` | List authors; create an author |
| `GET`, `PUT`, `DELETE` | `/api/authors/{id}` | Read, update, delete an author (`409` if linked to books) |
| `GET`, `POST` | `/api/books` | List books; create a book |
| `GET`, `PUT`, `DELETE` | `/api/books/{id}` | Read, update, delete a book (deleting also deletes its readings) |
| `GET`, `PUT`, `DELETE` | `/api/books/{id}/cover` | Read, upload, remove a book's cover image |
| `GET`, `POST` | `/api/books/{id}/readings` | List a book's readings; add a reading |
| `GET` | `/api/readings` | Reading log, with optional filters `status`, `yearRead`, `authorId`, `form`, `themeId`, `q` (FR-08) |
| `GET` | `/api/readings/wishlist` | Readings with status *Want to read*, by priority (FR-09) |
| `PUT`, `DELETE` | `/api/readings/{id}` | Update, delete a reading |
| `GET`, `POST` | `/api/themes` | List themes; create a theme |
| `GET` | `/api/themes/{id}` | Read a theme |
| `GET` | `/api/countries` | List countries (fixed list) |
| `GET` | `/api/books/by-century` | Books grouped by century (FR-10) |
| `GET` | `/api/authors/by-nationality` | Authors grouped by country (FR-11) |
| `GET` | `/api/stats` | Statistics (FR-12) |
| `GET` | `/api/export` | Download all data as JSON (FR-15) |
| `POST` | `/api/import` | Replace all data with a JSON file (FR-15) |
| `POST` | `/api/reset` | Delete all data and load the seed again (FR-07) |

Status codes: `200`, `201` (created), `204` (no body), `400` (invalid data), `401` (not logged in), `403` (missing CSRF token), `404` (not found), `409` (conflict).

IDs are generated by the database and never reused, so after a reset the same records come back with new IDs. The IDs below are only examples.

### Errors

Every error has the same body. `errors` lists each invalid field on a `400` and is empty otherwise.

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
{ "status": 409, "message": "Author is linked to 2 books: Crime and Punishment, The Idiot", "errors": [] }
```

### Examples

**Authors** – `POST /api/authors`

```json
{ "name": "Hilda Hilst", "countryId": 3, "birthDate": "1930-04-21", "deathDate": "2004-02-04" }
```

`201 Created`

```json
{ "id": 102, "name": "Hilda Hilst", "countryId": 3, "birthDate": "1930-04-21", "deathDate": "2004-02-04" }
```

**Books** – `POST /api/books`

```json
{ "title": "Demons", "authorIds": [4], "themeIds": [10], "publicationYear": 1872, "form": "Novel", "mode": "Prose", "content": "Fiction" }
```

`201 Created`

```json
{ "id": 144, "title": "Demons", "authorIds": [4], "publicationYear": 1872, "form": "Novel", "mode": "Prose", "content": "Fiction", "themeIds": [10], "coverUrl": null, "coverUploaded": false }
```

**Readings** – `POST /api/books/58/readings`

```json
{ "status": "Want to read", "recommendedBy": "Maria", "priority": "High" }
```

`201 Created`

```json
{ "id": 144, "bookId": 58, "bookTitle": "The Brothers Karamazov", "authorNames": ["Fyodor Dostoevsky"], "status": "Want to read", "yearRead": null, "grade": null, "recommendedBy": "Maria", "priority": "High", "notes": null, "coverUrl": "https://covers.openlibrary.org/b/id/15215022-M.jpg?default=false" }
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

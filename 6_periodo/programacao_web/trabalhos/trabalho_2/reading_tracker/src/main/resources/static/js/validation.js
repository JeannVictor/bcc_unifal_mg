// Form validation (FR-06): the same Section 4 rules the API enforces, checked before anything is sent.
// Every function receives the raw form values (strings) and returns { fieldName: message } (empty = valid).

import { t } from "./strings.js";
import {
  CONTENTS, FORMS, GRADE_MAX, GRADE_MIN, GRADE_STEP, MODES, NOTES_MAX, PRIORITIES, STATUSES, statusRules,
} from "./domain.js";
import { currentYear, isBlank, normalize, todayIso } from "./utils.js";

const v = t.validation;

/** "1866" -> 1866, "" -> null, "18.5" or "abc" -> NaN */
export function parseInteger(raw) {
  if (isBlank(raw)) return null;
  const text = String(raw).trim();
  return /^-?\d+$/.test(text) ? Number(text) : Number.NaN;
}

/** "8.5" or "8,5" -> 8.5, "" -> null, "abc" -> NaN */
export function parseDecimal(raw) {
  if (isBlank(raw)) return null;
  const text = String(raw).trim().replace(",", ".");
  return /^-?\d+(\.\d+)?$/.test(text) ? Number(text) : Number.NaN;
}

function isValidIsoDate(raw) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(raw)) return false;
  const date = new Date(`${raw}T00:00:00Z`);
  return !Number.isNaN(date.getTime()) && date.toISOString().startsWith(raw);
}

// ---------- author ----------

/**
 * @param values { name, countryId, birthDate, deathDate }
 * @param context { authors: existing authors, editingId }
 */
export function validateAuthor(values, { authors = [], editingId = null } = {}) {
  const errors = {};
  const name = (values.name ?? "").trim();

  if (!name) {
    errors.name = v.nameRequired;
  } else if (authors.some((a) => a.id !== editingId && normalize(a.name) === normalize(name))) {
    errors.name = v.nameTaken;
  }

  const today = todayIso();
  const birth = values.birthDate;
  const death = values.deathDate;

  if (!isBlank(birth) && !isValidIsoDate(birth)) errors.birthDate = v.invalidDate;
  else if (!isBlank(birth) && birth > today) errors.birthDate = v.birthFuture;

  if (!isBlank(death) && !isValidIsoDate(death)) errors.deathDate = v.invalidDate;
  else if (!isBlank(death) && death > today) errors.deathDate = v.deathFuture;
  else if (!isBlank(death) && !isBlank(birth) && !errors.birthDate && death <= birth) errors.deathDate = v.deathBeforeBirth;

  return errors;
}

// ---------- book ----------

/** Publication year: optional integer, not 0, not in the future; negative means BC. */
export function validatePublicationYear(raw) {
  const year = parseInteger(raw);
  if (year === null) return null;
  if (Number.isNaN(year)) return v.yearInteger;
  if (year === 0) return v.yearZero;
  if (year > currentYear()) return v.yearFuture;
  return null;
}

/** @param values { title, publicationYear, form, mode, content } */
export function validateBook(values) {
  const errors = {};
  if (isBlank(values.title)) errors.title = v.titleRequired;

  const yearError = validatePublicationYear(values.publicationYear);
  if (yearError) errors.publicationYear = yearError;

  if (!isBlank(values.form) && !FORMS.includes(values.form)) errors.form = v.required(t.books.fieldForm);
  if (!isBlank(values.mode) && !MODES.includes(values.mode)) errors.mode = v.required(t.books.fieldMode);
  if (!isBlank(values.content) && !CONTENTS.includes(values.content)) errors.content = v.required(t.books.fieldContent);
  return errors;
}

// ---------- reading ----------

/**
 * @param values { status, yearRead, grade, priority, notes }
 * @param context { publicationYear: number|null of the book }
 */
export function validateReading(values, { publicationYear = null } = {}) {
  const errors = {};
  const status = values.status;

  if (isBlank(status) || !STATUSES.includes(status)) {
    errors.status = v.statusRequired;
    return errors;   // every other rule depends on the status
  }

  const rules = statusRules(status);
  const yearRead = parseInteger(values.yearRead);
  if (rules.yearRead === "required" && yearRead === null) {
    errors.yearRead = v.yearReadRequired;
  } else if (rules.yearRead === "none" && yearRead !== null) {
    errors.yearRead = v.yearReadNotAllowed(t.status[status]);
  } else if (Number.isNaN(yearRead)) {
    errors.yearRead = v.yearInteger;
  } else if (yearRead !== null && yearRead > currentYear()) {
    errors.yearRead = v.yearFuture;
  } else if (yearRead !== null && Number.isInteger(publicationYear) && yearRead < publicationYear) {
    errors.yearRead = v.yearReadBeforePublication(publicationYear);
  }

  const grade = parseDecimal(values.grade);
  if (grade !== null) {
    if (!rules.grade) errors.grade = v.gradeNotAllowed;
    else if (Number.isNaN(grade)) errors.grade = v.gradeNumber;
    else if (grade < GRADE_MIN || grade > GRADE_MAX) errors.grade = v.gradeRange;
    else if ((grade / GRADE_STEP) % 1 !== 0) errors.grade = v.gradeStep;
  }

  if (!isBlank(values.priority)) {
    if (!rules.priority) errors.priority = v.priorityNotAllowed;
    else if (!PRIORITIES.includes(values.priority)) errors.priority = v.priorityNotAllowed;
  }

  if ((values.notes ?? "").length > NOTES_MAX) errors.notes = v.notesTooLong;
  return errors;
}

// ---------- account ----------

export function validateAccount(values, { registering }) {
  const errors = {};
  const username = (values.username ?? "").trim();
  if (!username) errors.username = v.usernameRequired;
  else if (registering && (username.length < 3 || username.length > 30)) errors.username = v.usernameLength;
  else if (registering && !/^[A-Za-z0-9._-]+$/.test(username)) errors.username = v.usernameChars;

  const password = values.password ?? "";
  if (!password) errors.password = v.passwordRequired;
  else if (registering && (password.length < 8 || password.length > 72)) errors.password = v.passwordLength;
  return errors;
}

export const hasErrors = (errors) => Object.keys(errors).length > 0;

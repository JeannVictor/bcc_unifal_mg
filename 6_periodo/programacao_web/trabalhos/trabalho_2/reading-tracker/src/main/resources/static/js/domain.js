// Domain values and rules of Section 4, in one place. Spelling matches the API exactly.

export const STATUS = Object.freeze({
  WANT: "Want to read",
  READING: "Reading",
  PAUSED: "Paused",
  READ: "Read",
  ABANDONED: "Abandoned",
});

export const STATUSES = Object.freeze(Object.values(STATUS));

export const PRIORITIES = Object.freeze(["High", "Medium", "Low"]);

export const FORMS = Object.freeze([
  "Novel", "Novella", "Short Story", "Short Story Collection", "Play", "Essay", "Treatise", "Diary", "Graphic Novel",
]);

export const MODES = Object.freeze(["Prose", "Drama", "Poetry", "Sequential Art"]);

export const CONTENTS = Object.freeze(["Fiction", "Non-fiction"]);

export const GRADE_MIN = 0;
export const GRADE_MAX = 10;
export const GRADE_STEP = 0.5;
export const NOTES_MAX = 4000;

/** Which reading fields a status allows (FR-04, Section 4). */
export function statusRules(status) {
  return {
    yearRead: status === STATUS.READ ? "required" : status === STATUS.ABANDONED ? "optional" : "none",
    grade: status === STATUS.READ || status === STATUS.ABANDONED,
    priority: status === STATUS.WANT,
  };
}

/**
 * Fields with a value that the new status does not allow and that need the user's confirmation
 * before being cleared (year read and grade). Priority is cleared without asking (FR-04).
 */
export function fieldsToConfirmClearing(newStatus, values) {
  const rules = statusRules(newStatus);
  const fields = [];
  if (rules.yearRead === "none" && !isEmpty(values.yearRead)) fields.push("yearRead");
  if (!rules.grade && !isEmpty(values.grade)) fields.push("grade");
  return fields;
}

/** Wishlist order: High, Medium, Low, then readings without priority. */
export function priorityRank(priority) {
  const index = PRIORITIES.indexOf(priority);
  return index === -1 ? PRIORITIES.length : index;
}

/** What is missing in a reading/book and should be completed ("Needs attention"). */
export function attentionFlags(reading, book) {
  const flags = [];
  if (reading && (reading.status === STATUS.READ || reading.status === STATUS.ABANDONED) && reading.grade === null) {
    flags.push("noGrade");
  }
  if (book) {
    if (!book.authorIds || book.authorIds.length === 0) flags.push("noAuthor");
    if (!book.form && !book.mode && !book.content) flags.push("unclassified");
  }
  return flags;
}

export function bookAttentionFlags(book) {
  const flags = attentionFlags(null, book);
  if (book.publicationYear === null) flags.push("noPublicationYear");
  return flags;
}

function isEmpty(value) {
  return value === null || value === undefined || String(value).trim() === "";
}

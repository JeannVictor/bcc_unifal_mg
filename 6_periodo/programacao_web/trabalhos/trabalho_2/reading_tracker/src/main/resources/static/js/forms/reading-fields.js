// Reading fields shared by the reading form and the "first reading" section of the book form.
// Implements the status workflow (FR-04): fields follow the status, priority is cleared when leaving
// Want to read, and year read / grade are cleared only after the user confirms.

import { h, uid } from "../dom.js";
import { t } from "../strings.js";
import { PRIORITIES, STATUSES, fieldsToConfirmClearing, statusRules } from "../domain.js";
import { parseDecimal, parseInteger, validateReading } from "../validation.js";
import { confirmDialog } from "../ui/dialog.js";
import { field, input, select, textarea } from "../ui/form.js";

/**
 * @param initial reading values (or {} for a new reading)
 * @param getPublicationYear () => number|null, publication year of the book for the year-read rule
 */
export function createReadingFields({ initial = {}, getPublicationYear = () => null }) {
  const group = uid("status");
  let currentStatus = initial.status ?? "";

  const radios = STATUSES.map((status) => h("input", {
    type: "radio", name: group, value: status, checked: status === currentStatus, class: "status-choice__input",
  }));
  const statusField = h("fieldset", { class: "field", dataset: { field: "status" } },
    h("legend", { class: "field__label", text: t.reading.status }),
    h("div", { class: "status-choices" }, radios.map((radio) =>
      h("label", { class: "status-choice", dataset: { status: radio.value } }, radio, h("span", { class: "status-choice__label", text: t.status[radio.value] })))),
  );

  const yearRead = input({ type: "number", inputmode: "numeric", step: "1", value: initial.yearRead ?? "" });
  const grade = input({ type: "number", inputmode: "decimal", step: "0.5", min: "0", max: "10", value: initial.grade ?? "" });
  const priority = select({ options: PRIORITIES.map((p) => ({ value: p, label: t.priority[p] })), empty: t.books.choose, value: initial.priority ?? "" });
  const recommendedBy = input({ value: initial.recommendedBy ?? "", placeholder: t.reading.recommendedPlaceholder, autocomplete: "off" });
  const notes = textarea({ value: initial.notes ?? "", maxlength: "4000", rows: "3" });

  const yearField = field({ name: "yearRead", label: t.reading.yearRead, control: yearRead, hint: " " });
  const gradeField = field({ name: "grade", label: t.reading.grade, control: grade, hint: t.reading.gradeHint, optional: true });
  const priorityField = field({ name: "priority", label: t.reading.priority, control: priority, optional: true });

  const element = h("div", { class: "form" },
    statusField,
    h("div", { class: "form__grid form__grid--3" }, yearField, gradeField, priorityField),
    h("div", { class: "form__grid" },
      field({ name: "recommendedBy", label: t.reading.recommendedBy, control: recommendedBy, optional: true }),
      field({ name: "notes", label: t.reading.notes, control: notes, optional: true })),
  );

  function updateVisibility() {
    const rules = statusRules(currentStatus);
    yearField.hidden = rules.yearRead === "none";
    gradeField.hidden = !rules.grade;
    priorityField.hidden = !rules.priority;
    yearField.hintEl.textContent = rules.yearRead === "required" ? t.reading.yearReadRequired : t.reading.yearReadOptional;
    yearField.querySelector(".field__optional")?.remove();
  }

  radios.forEach((radio) => radio.addEventListener("change", async () => {
    const next = radio.value;
    const toClear = fieldsToConfirmClearing(next, { yearRead: yearRead.value, grade: grade.value });
    if (toClear.length) {
      const names = toClear.map((name) => (name === "yearRead" ? t.reading.fieldYear : t.reading.fieldGrade)).join(t.reading.and);
      const ok = await confirmDialog({
        title: t.reading.clearTitle,
        message: t.reading.clearMessage(t.status[next], names),
        confirmLabel: t.reading.clearConfirm,
      });
      if (!ok) {
        radios.forEach((r) => { r.checked = r.value === currentStatus; });
        radios.find((r) => r.checked)?.focus();
        return;
      }
      if (toClear.includes("yearRead")) yearRead.value = "";
      if (toClear.includes("grade")) grade.value = "";
    }
    // leaving Want to read keeps recommendation and notes but clears the priority
    if (!statusRules(next).priority) priority.value = "";
    currentStatus = next;
    updateVisibility();
  }));

  updateVisibility();

  const values = () => ({
    status: currentStatus,
    yearRead: yearRead.value,
    grade: grade.value,
    priority: priority.value,
    recommendedBy: recommendedBy.value,
    notes: notes.value,
  });

  return {
    element,
    focus: () => (radios.find((r) => r.checked) ?? radios[0]).focus(),
    validate: () => validateReading(values(), { publicationYear: getPublicationYear() }),
    /** Payload in the API format; fields the status does not allow are sent as null. */
    payload() {
      const rules = statusRules(currentStatus);
      const text = (value) => (value.trim() ? value.trim() : null);
      return {
        status: currentStatus,
        yearRead: rules.yearRead === "none" ? null : parseInteger(yearRead.value),
        grade: rules.grade ? parseDecimal(grade.value) : null,
        recommendedBy: text(recommendedBy.value),
        priority: rules.priority && priority.value ? priority.value : null,
        notes: text(notes.value),
      };
    },
  };
}

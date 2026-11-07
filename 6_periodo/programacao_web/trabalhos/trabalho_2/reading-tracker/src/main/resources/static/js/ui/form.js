// Form building blocks: labelled fields, inline errors next to each field, and busy buttons.

import { h, icon, uid } from "../dom.js";
import { t } from "../strings.js";

/**
 * A labelled field. `name` matches the API field name, so API errors land next to the right control.
 * Returns the wrapper; the control is wrapper.control.
 */
export function field({ name, label, control, hint, optional = false, wide = false }) {
  const id = control.id || uid(`f-${name}`);
  control.id = id;
  if (!control.name) control.name = name;
  const hintEl = hint ? h("span", { class: "field__hint", id: `${id}-hint`, text: hint }) : null;
  if (hintEl) control.setAttribute("aria-describedby", hintEl.id);

  const wrapper = h("div", { class: ["field", wide && "field--wide"], dataset: { field: name } },
    h("label", { class: "field__label", for: id }, label, optional ? h("span", { class: "field__optional", text: ` ${t.app.optional}` }) : null),
    control,
    hintEl,
  );
  wrapper.control = control;
  wrapper.hintEl = hintEl;
  return wrapper;
}

export const input = (props = {}) => h("input", { class: "input", type: "text", ...props });

export const textarea = (props = {}) => h("textarea", { class: "textarea", ...props });

/** options: [{ value, label }] or strings; `empty` adds a first option with value "". */
export function select({ options, value = "", empty, ...props }) {
  const el = h("select", { class: "select", ...props },
    empty !== undefined ? h("option", { value: "", text: empty }) : null,
    options.map((option) => {
      const item = typeof option === "string" ? { value: option, label: option } : option;
      return h("option", { value: String(item.value), text: item.label });
    }),
  );
  el.value = value === null || value === undefined ? "" : String(value);
  return el;
}

// ---------- errors ----------

export function clearErrors(scope) {
  scope.querySelectorAll(".field.has-error").forEach((wrapper) => {
    wrapper.classList.remove("has-error");
    const control = controlOf(wrapper);
    if (control) {
      control.removeAttribute("aria-invalid");
      const described = (control.getAttribute("aria-describedby") ?? "").split(" ").filter((id) => !id.endsWith("-error"));
      if (described.length) control.setAttribute("aria-describedby", described.join(" "));
      else control.removeAttribute("aria-describedby");
    }
  });
  scope.querySelectorAll(".field__error, .form-alert").forEach((el) => el.remove());
}

/**
 * Shows each message next to its field (by data-field name). Messages for unknown fields go to an alert
 * at the top of the scope. Focuses the first invalid control. Returns true when something was shown.
 */
export function showErrors(scope, errors, { alertMessage } = {}) {
  clearErrors(scope);
  const unplaced = [];
  let first = null;

  for (const [name, message] of Object.entries(errors)) {
    const wrapper = scope.querySelector(`[data-field="${CSS.escape(name)}"]`);
    if (!wrapper) {
      unplaced.push(message);
      continue;
    }
    const control = controlOf(wrapper);
    const errorId = `${control?.id ?? uid("err")}-error`;
    wrapper.classList.add("has-error");
    wrapper.append(h("p", { class: "field__error", id: errorId }, icon("alert"), h("span", { text: message })));
    if (control) {
      control.setAttribute("aria-invalid", "true");
      const described = control.getAttribute("aria-describedby");
      control.setAttribute("aria-describedby", described ? `${described} ${errorId}` : errorId);
      first ??= control;
    }
  }

  if (unplaced.length || alertMessage) {
    scope.prepend(h("div", { class: "form-alert", role: "alert" },
      alertMessage ? h("p", { text: alertMessage }) : null,
      unplaced.map((message) => h("p", { text: message }))));
  }
  first?.focus();
  return Boolean(first || unplaced.length || alertMessage);
}

/** Converts an ApiError to { field: message }; fields can be renamed with `map`. */
export function apiErrorsToFields(error, map = {}) {
  const errors = {};
  for (const item of error.errors ?? []) {
    const name = map[item.field] ?? item.field;
    errors[name] = errors[name] ? `${errors[name]}. ${item.message}` : item.message;
  }
  if (!Object.keys(errors).length) errors._form = error.message;
  return errors;
}

function controlOf(wrapper) {
  return wrapper.control ?? wrapper.querySelector("input, select, textarea");
}

// ---------- busy state ----------

export async function withBusy(button, task) {
  const label = button.textContent;
  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  button.replaceChildren(h("span", { class: "spinner", "aria-hidden": "true" }), h("span", { text: t.app.saving }));
  try {
    return await task();
  } finally {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    button.replaceChildren(label);
  }
}

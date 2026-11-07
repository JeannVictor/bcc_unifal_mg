// Modal dialogs built on <dialog>: open/close animations, Esc to close and focus returned to the opener.

import { h, icon, uid } from "../dom.js";
import { t } from "../strings.js";

/**
 * openDialog({ title, body, actions, size, dismissible }) -> { dialog, body, close, closed }
 * actions: array of buttons for the footer. `closed` resolves with the value passed to close().
 * dismissible: a click on the backdrop closes it (off for forms, so typed data is not lost by accident).
 */
export function openDialog({ title, body, actions = [], size = "default", dismissible = true, onRequestClose }) {
  const opener = document.activeElement;
  const titleId = uid("dialog-title");
  let resolveClosed;
  const closed = new Promise((resolve) => { resolveClosed = resolve; });

  const closeButton = h("button", { class: "btn btn--ghost btn--icon", type: "button", "aria-label": t.app.close }, icon("close"));
  const bodyEl = h("div", { class: "dialog__body" }, body);
  const foot = actions.length ? h("div", { class: "dialog__foot" }, actions) : null;
  const dialog = h("dialog", { class: ["dialog", size === "small" && "dialog--small"], "aria-labelledby": titleId },
    h("div", { class: "dialog__head" }, h("h2", { class: "dialog__title", id: titleId, text: title }), closeButton),
    bodyEl,
    foot,
  );

  let closing = false;
  function close(result) {
    if (closing) return;
    closing = true;
    dialog.classList.add("is-closing");
    const finish = () => {
      if (!dialog.isConnected) return;
      dialog.close();
      dialog.remove();
      if (opener instanceof HTMLElement && opener.isConnected) opener.focus();
      resolveClosed(result);
    };
    dialog.addEventListener("animationend", finish, { once: true });
    setTimeout(finish, 320);   // fallback when animations are disabled
  }

  const requestClose = () => (onRequestClose ? onRequestClose() : close(undefined));
  closeButton.addEventListener("click", requestClose);
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    requestClose();
  });
  // a click on the backdrop (outside the dialog box) also closes it
  dialog.addEventListener("click", (event) => {
    if (dismissible && event.target === dialog) requestClose();
  });

  document.body.append(dialog);
  dialog.showModal();
  return { dialog, body: bodyEl, close, closed };
}

/** Resolves true when the user confirms. */
export function confirmDialog({ title, message, confirmLabel, danger = false }) {
  const cancel = h("button", { class: "btn btn--secondary", type: "button", text: t.app.cancel });
  const confirm = h("button", { class: ["btn", danger ? "btn--danger" : "btn--primary"], type: "button", text: confirmLabel });
  const ui = openDialog({
    title,
    size: "small",
    body: h("p", { class: "dialog__message", text: message }),
    actions: [cancel, confirm],
  });
  cancel.addEventListener("click", () => ui.close(false));
  confirm.addEventListener("click", () => ui.close(true));
  confirm.focus();
  return ui.closed.then(Boolean);
}

/** A message that needs to be read (e.g. a 409 explaining why something cannot be deleted). */
export function alertDialog({ title, message, details = [] }) {
  const ok = h("button", { class: "btn btn--primary", type: "button", text: t.app.ok });
  const ui = openDialog({
    title,
    size: "small",
    body: [
      h("p", { class: "dialog__message", text: message }),
      details.length ? h("ul", { class: "alert-list" }, details.map((item) => h("li", { text: item }))) : null,
    ],
    actions: [ok],
  });
  ok.addEventListener("click", () => ui.close());
  ok.focus();
  return ui.closed;
}

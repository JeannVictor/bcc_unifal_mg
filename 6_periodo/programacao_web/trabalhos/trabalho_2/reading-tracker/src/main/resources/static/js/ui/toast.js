// Short success/error messages, announced by the polite live region #toasts.

import { h, icon } from "../dom.js";

const DURATION = { success: 3500, error: 6500 };

export function toast(message, type = "success") {
  const region = document.getElementById("toasts");
  if (!region) return;
  const item = h("div", { class: ["toast", `toast--${type}`] }, icon(type === "error" ? "alert" : "check"), h("span", { text: message }));
  region.append(item);

  const remove = () => {
    item.classList.add("is-leaving");
    item.addEventListener("animationend", () => item.remove(), { once: true });
    setTimeout(() => item.remove(), 400);   // fallback when animations are disabled
  };
  setTimeout(remove, DURATION[type] ?? DURATION.success);
}

export const toastError = (message) => toast(message, "error");

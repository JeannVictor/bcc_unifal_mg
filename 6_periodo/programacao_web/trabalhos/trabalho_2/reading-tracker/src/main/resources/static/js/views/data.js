// Data (FR-07, FR-15): export JSON and CSV, import JSON, reset to the sample library.

import { clear, h, icon, uid } from "../dom.js";
import { t } from "../strings.js";
import { exportData, getReadings, importData, resetData } from "../store.js";
import { downloadFile, todayIso, toCsv } from "../utils.js";
import { alertDialog, confirmDialog } from "../ui/dialog.js";
import { withBusy } from "../ui/form.js";
import { pageHead } from "../ui/page.js";
import { toast, toastError } from "../ui/toast.js";
import { findMissingCovers } from "../covers.js";

export function renderData(container, { refresh, onSignOut, user }) {
  const exportJson = h("button", { class: "btn btn--secondary", type: "button" }, icon("download"), t.data.exportJson);
  const exportCsv = h("button", { class: "btn btn--secondary", type: "button" }, icon("download"), t.data.exportCsv);

  const fileId = uid("import-file");
  const file = h("input", { type: "file", id: fileId, accept: "application/json,.json", class: "file-input" });
  const importButton = h("button", { class: "btn btn--primary", type: "button" }, icon("upload"), t.data.importButton);
  const reset = h("button", { class: "btn btn--danger", type: "button" }, icon("reset"), t.data.resetButton);
  const coversButton = h("button", { class: "btn btn--primary", type: "button" }, icon("image"), t.data.coversButton);
  const coversProgress = h("p", { class: "cover-progress", role: "status" });

  coversButton.addEventListener("click", () => withBusy(coversButton, async () => {
    try {
      const result = await findMissingCovers((done, total) => { coversProgress.textContent = t.data.coversProgress(done, total); });
      const message = result.total === 0 ? t.data.coversNothing : t.data.coversDone(result.found, result.missing);
      coversProgress.textContent = message;
      toast(message);
    } catch (error) {
      toastError(error.message);
    }
  }));

  exportJson.addEventListener("click", () => withBusy(exportJson, async () => {
    try {
      const data = await exportData();
      downloadFile(`reading-tracker-${todayIso()}.json`, JSON.stringify(data, null, 2), "application/json");
      toast(t.data.exported);
    } catch (error) {
      toastError(error.message);
    }
  }));

  exportCsv.addEventListener("click", () => withBusy(exportCsv, async () => {
    try {
      const readings = await getReadings();
      const rows = [
        [t.log.colTitle, t.log.colAuthors, t.log.colStatus, t.log.colYear, t.log.colGrade, t.reading.recommendedBy, t.reading.priority, t.reading.notes],
        ...readings.map((r) => [r.bookTitle, r.authorNames.join("; "), r.status, r.yearRead, r.grade, r.recommendedBy, r.priority, r.notes]),
      ];
      downloadFile(`reading-log-${todayIso()}.csv`, toCsv(rows), "text/csv;charset=utf-8");
      toast(t.data.exported);
    } catch (error) {
      toastError(error.message);
    }
  }));

  importButton.addEventListener("click", async () => {
    const chosen = file.files?.[0];
    if (!chosen) {
      toastError(t.data.importNoFile);
      file.focus();
      return;
    }
    let data;
    try {
      data = JSON.parse(await chosen.text());
    } catch {
      toastError(t.data.importInvalidFile);
      return;
    }
    const ok = await confirmDialog({
      title: t.data.importConfirmTitle,
      message: t.data.importConfirm(Array.isArray(data.books) ? data.books.length : 0),
      confirmLabel: t.data.importConfirmButton,
      danger: true,
    });
    if (!ok) return;
    await withBusy(importButton, async () => {
      try {
        const summary = await importData(data);
        toast(t.data.imported(summary));
        file.value = "";
      } catch (error) {
        if (error.status === 400 && error.errors.length) {
          await alertDialog({ title: t.data.importTitle, message: t.data.importErrors, details: error.errors.map((e) => `${e.field}: ${e.message}`) });
        } else {
          toastError(error.message);
        }
      }
    });
  });

  reset.addEventListener("click", async () => {
    const ok = await confirmDialog({ title: t.data.resetConfirmTitle, message: t.data.resetConfirm, confirmLabel: t.data.resetButton, danger: true });
    if (!ok) return;
    await withBusy(reset, async () => {
      try {
        await resetData();
        toast(t.data.resetDone);
      } catch (error) {
        toastError(error.message);
      }
    });
  });

  clear(container).append(
    pageHead({ eyebrow: t.data.eyebrow, title: t.data.title, meta: t.data.meta }),
    h("div", { class: "data-grid stagger" },
      h("section", { class: "card data-card" },
        h("h2", { text: t.data.exportTitle }),
        h("p", { class: "muted", text: t.data.exportText }),
        h("div", { class: "btn-row" }, exportJson, exportCsv)),
      h("section", { class: "card data-card" },
        h("h2", { text: t.data.importTitle }),
        h("p", { class: "muted", text: t.data.importText }),
        h("div", { class: "field" }, h("label", { class: "field__label", for: fileId, text: t.data.importFile }), file),
        h("div", { class: "btn-row" }, importButton)),
      h("section", { class: "card data-card" },
        h("h2", { text: t.data.coversTitle }),
        h("p", { class: "muted", text: t.data.coversText }),
        h("div", { class: "btn-row" }, coversButton),
        coversProgress),
      h("section", { class: "card data-card data-card--danger" },
        h("h2", { text: t.data.resetTitle }),
        h("p", { class: "muted", text: t.data.resetText }),
        h("div", { class: "btn-row" }, reset)),
      h("section", { class: "card data-card data-card--account" },
        h("h2", { text: t.data.account }),
        h("p", { class: "muted", text: t.nav.signedInAs(user.username) }),
        h("div", { class: "btn-row" }, h("button", { class: "btn btn--secondary", type: "button", on: { click: onSignOut } }, icon("logout"), t.nav.signOut)))),
  );
  return refresh;
}

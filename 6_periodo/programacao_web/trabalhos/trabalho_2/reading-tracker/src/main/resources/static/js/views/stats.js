// Statistics (FR-12) and charts (FR-13). Every chart has its data in a table right below it.

import { clear, h } from "../dom.js";
import { t } from "../strings.js";
import { getStats } from "../store.js";
import { formatAverage, joinNames } from "../utils.js";
import { barChart, chartsAvailable, destroyCharts, lineChart } from "../charts.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";

export async function renderStats(container, { refresh }) {
  destroyCharts();
  const head = pageHead({ title: t.stats.title, meta: t.stats.meta });
  const body = h("div", {}, skeleton(6));
  clear(container).append(head, body);

  let stats;
  try {
    stats = await getStats();
  } catch (error) {
    body.replaceChildren(errorState(error, refresh));
    return;
  }

  const nothing = !stats.booksReadPerYear.length && !stats.averageGradePerYear.length && !stats.topBooks.length;
  if (nothing) {
    body.replaceChildren(emptyState({ title: t.stats.empty }));
    return;
  }

  const perYear = chartCard({
    title: t.stats.perYear,
    columns: [t.stats.year, t.stats.books],
    rows: stats.booksReadPerYear.map((y) => [String(y.year), String(y.count)]),
  });
  const gradePerYear = chartCard({
    title: t.stats.gradePerYear,
    columns: [t.stats.year, t.stats.average, t.stats.colReadings],
    rows: stats.averageGradePerYear.map((y) => [String(y.year), formatAverage(y.average), String(y.readings)]),
  });
  const byForm = chartCard({
    title: t.stats.byForm,
    columns: [t.stats.colGroup, t.stats.average, t.stats.colReadings],
    rows: stats.averageGradeByForm.map((g) => [label(g.name), formatAverage(g.average), String(g.readings)]),
    tall: true,
  });

  // replaceChildren() would print "null", so optional nodes are filtered out
  body.replaceChildren(...[
    chartsAvailable() ? null : h("p", { class: "note", text: t.stats.chartsUnavailable }),
    h("div", { class: "stats-grid stagger" },
      perYear.element,
      gradePerYear.element,
      byForm.element,
      topBooks(stats.topBooks),
      groupTable(t.stats.byNationality, stats.averageGradeByNationality)),
  ].filter(Boolean));

  if (!chartsAvailable()) return;
  barChart(perYear.canvas, {
    labels: stats.booksReadPerYear.map((y) => String(y.year)),
    values: stats.booksReadPerYear.map((y) => y.count),
    label: t.stats.books,
  });
  lineChart(gradePerYear.canvas, {
    labels: stats.averageGradePerYear.map((y) => String(y.year)),
    values: stats.averageGradePerYear.map((y) => y.average),
    label: t.stats.average,
    max: 10,
  });
  barChart(byForm.canvas, {
    labels: stats.averageGradeByForm.map((g) => label(g.name)),
    values: stats.averageGradeByForm.map((g) => g.average),
    label: t.stats.average,
    color: "--chart-3",
    horizontal: true,
    max: 10,
  });
}

const label = (name) => (name === "Unknown" ? t.stats.unknown : name);

function dataTable(columns, rows) {
  return h("table", { class: "table table--compact" },
    h("thead", {}, h("tr", {}, columns.map((column, i) => h("th", { scope: "col", class: i ? "col-num" : null, text: column })))),
    h("tbody", {}, rows.map((row) => h("tr", {}, row.map((cell, i) => h(i ? "td" : "th", {
      scope: i ? null : "row", class: i ? "col-num" : null, "data-label": columns[i], text: cell,
    }))))));
}

function chartCard({ title, columns, rows, tall = false }) {
  const canvas = h("canvas", { role: "img", "aria-label": t.stats.chartLabel(title) });
  const element = h("section", { class: ["card", "chart-card", tall && "chart-card--tall"] },
    h("h2", { class: "chart-card__title", text: title }),
    chartsAvailable() ? h("div", { class: "chart-card__canvas" }, canvas) : null,
    h("details", { class: "chart-card__data", open: !chartsAvailable() },
      h("summary", { text: t.stats.showData }),
      dataTable(columns, rows)),
  );
  return { element, canvas };
}

function groupTable(title, groups) {
  return h("section", { class: "card chart-card" },
    h("h2", { class: "chart-card__title", text: title }),
    dataTable([t.stats.colGroup, t.stats.average, t.stats.colReadings],
      groups.map((g) => [label(g.name), formatAverage(g.average), String(g.readings)])));
}

function topBooks(books) {
  // a ranking is a real sequence, so it is an ordered list
  return h("section", { class: "card chart-card" },
    h("h2", { class: "chart-card__title", text: t.stats.top }),
    h("ol", { class: "top-list" }, books.map((book) => h("li", { class: "top-list__item" },
      h("span", {},
        h("span", { class: "cell-title", text: book.title }),
        h("span", { class: "cell-sub", text: joinNames(book.authorNames) })),
      h("span", { class: "top-list__grade num", text: formatAverage(book.averageGrade) })))));
}

// Statistics (FR-12) and charts (FR-13). Every chart has its data in a table right below it.

import { clear, h } from "../dom.js";
import { t } from "../strings.js";
import { getStats } from "../store.js";
import { currentYear, formatAverage, joinNames } from "../utils.js";
import { barChart, chartsAvailable, destroyCharts, lineChart } from "../charts.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";

const label = (name) => (name === "Unknown" ? t.stats.unknown : name);

export async function renderStats(container, { refresh }) {
  destroyCharts();
  const head = pageHead({ eyebrow: t.stats.eyebrow, title: t.stats.title, meta: t.stats.meta });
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

  const year = currentYear();
  const thisYear = stats.booksReadPerYear.find((y) => y.year === year)?.count ?? 0;
  const allTime = stats.booksReadPerYear.reduce((sum, y) => sum + y.count, 0);
  const gradeThisYear = stats.averageGradePerYear.find((y) => y.year === year) ?? null;
  const bestForm = stats.averageGradeByForm.find((g) => g.name !== "Unknown") ?? null;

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

  // replaceChildren() would print "null", so optional nodes are filtered out
  body.replaceChildren(...[
    chartsAvailable() ? null : h("p", { class: "note", text: t.stats.chartsUnavailable }),
    h("div", { class: "tiles stagger stats-tiles" },
      tile(t.stats.readIn(year), String(thisYear), t.stats.readInNote(allTime)),
      tile(t.stats.gradeIn(year), gradeThisYear ? formatAverage(gradeThisYear.average) : t.app.missing,
        gradeThisYear ? t.stats.gradedNote(gradeThisYear.readings) : t.stats.noGradesYet),
      tile(t.stats.bestForm, bestForm ? bestForm.name : t.app.missing, bestForm ? t.stats.averageNote(formatAverage(bestForm.average)) : t.stats.noGradesYet),
      tile(t.stats.topBook, stats.topBooks[0] ? formatAverage(stats.topBooks[0].averageGrade) : t.app.missing, stats.topBooks[0]?.title ?? t.stats.noGradesYet)),
    h("div", { class: "stats-grid stagger" },
      perYear.element,
      gradePerYear.element,
      barList(t.stats.byForm, stats.averageGradeByForm),
      barList(t.stats.byNationality, stats.averageGradeByNationality),
      topBooks(stats.topBooks)),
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
}

function tile(title, value, note) {
  return h("section", { class: "tile" },
    h("h2", { class: "eyebrow", text: title }),
    h("p", { class: "tile__value", text: value }),
    h("p", { class: "tile__note", text: note }));
}

function dataTable(columns, rows) {
  return h("table", { class: "table table--compact" },
    h("thead", {}, h("tr", {}, columns.map((column, i) => h("th", { scope: "col", class: i ? "col-num" : null, text: column })))),
    h("tbody", {}, rows.map((row) => h("tr", {}, row.map((cell, i) => h(i ? "td" : "th", {
      scope: i ? null : "row", class: i ? "col-num" : null, "data-label": columns[i], text: cell,
    }))))));
}

function chartCard({ title, columns, rows }) {
  const canvas = h("canvas", { role: "img", "aria-label": t.stats.chartLabel(title) });
  const element = h("section", { class: "card chart-card" },
    h("h2", { class: "chart-card__title", text: title }),
    chartsAvailable() ? h("div", { class: "chart-card__canvas" }, canvas) : null,
    h("details", { class: "chart-card__data", open: !chartsAvailable() },
      h("summary", { text: t.stats.showData }),
      dataTable(columns, rows)),
  );
  return { element, canvas };
}

/** Horizontal bars (average grade out of 10) with the value and the number of graded readings. */
function barList(title, groups) {
  return h("section", { class: "card chart-card" },
    h("h2", { class: "chart-card__title", text: title }),
    h("ul", { class: "bar-list list-plain" }, groups.map((g) => h("li", { class: "bar-list__item" },
      h("div", { class: "bar-list__label" },
        h("span", { class: "bar-list__name", text: label(g.name) }),
        h("span", { class: "bar-list__value num", text: `${formatAverage(g.average)} · ${t.stats.readingsShort(g.readings)}` })),
      h("progress", { class: "bar-list__bar", max: "10", value: String(g.average), "aria-label": `${label(g.name)}: ${formatAverage(g.average)}` })))));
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

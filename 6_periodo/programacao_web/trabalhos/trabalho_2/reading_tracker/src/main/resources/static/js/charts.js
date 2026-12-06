// Charts (FR-13) with Chart.js loaded from a CDN. Colors and fonts come from the CSS tokens.

import { prefersReducedMotion } from "./utils.js";

const charts = new Set();

export const chartsAvailable = () => typeof window.Chart === "function";

function token(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function baseOptions({ horizontal = false, max } = {}) {
  const text = token("--chart-text");
  const grid = token("--chart-grid");
  const font = { family: getComputedStyle(document.body).fontFamily, size: 13 };
  const valueAxis = { beginAtZero: true, max, grid: { color: grid }, ticks: { color: text, font, precision: 0 }, border: { display: false } };
  const categoryAxis = { grid: { display: false }, ticks: { color: text, font }, border: { color: grid } };
  return {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: horizontal ? "y" : "x",
    // bars and lines draw in, briefly; no motion when the user asked for less
    animation: prefersReducedMotion() ? false : { duration: 280, easing: "easeOutCubic" },
    plugins: {
      legend: { display: false },
      tooltip: { titleFont: font, bodyFont: font },
    },
    scales: horizontal ? { x: valueAxis, y: categoryAxis } : { x: categoryAxis, y: valueAxis },
  };
}

function create(canvas, config) {
  const chart = new window.Chart(canvas, config);
  charts.add(chart);
  return chart;
}

export function barChart(canvas, { labels, values, label, color = "--chart-1", horizontal = false, max }) {
  return create(canvas, {
    type: "bar",
    data: { labels, datasets: [{ label, data: values, backgroundColor: token(color), colorToken: color, borderRadius: 3, maxBarThickness: 36 }] },
    options: baseOptions({ horizontal, max }),
  });
}

export function lineChart(canvas, { labels, values, label, color = "--chart-2", max }) {
  const c = token(color);
  return create(canvas, {
    type: "line",
    data: { labels, datasets: [{ label, data: values, borderColor: c, backgroundColor: c, tension: 0.25, pointRadius: 4, borderWidth: 2 }] },
    options: baseOptions({ max }),
  });
}

/** Charts are destroyed when the page changes, so they do not keep listeners or memory. */
export function destroyCharts() {
  charts.forEach((chart) => chart.destroy());
  charts.clear();
}

// redraw with the new palette when the color scheme changes
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  charts.forEach((chart) => {
    const text = token("--chart-text");
    const grid = token("--chart-grid");
    Object.values(chart.options.scales).forEach((scale) => {
      scale.ticks.color = text;
      if (scale.grid.color) scale.grid.color = grid;
    });
    chart.data.datasets.forEach((dataset) => {
      const color = chart.config.type === "line" ? token("--chart-2") : token(dataset.colorToken ?? "--chart-1");
      dataset.backgroundColor = color;
      if (dataset.borderColor) dataset.borderColor = color;
    });
    chart.update("none");
  });
});

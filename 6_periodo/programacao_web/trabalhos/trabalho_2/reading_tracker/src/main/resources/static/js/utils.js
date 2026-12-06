// Formatting and small helpers shared by the views. No business rules here (see domain.js).

import { t } from "./strings.js";

export const isBlank = (value) => value === null || value === undefined || String(value).trim() === "";

export const isMissing = (value) => value === null || value === undefined || value === "" || Number.isNaN(value);

/** Shows "—" for any missing value, never null/undefined/NaN. */
export function dash(value) {
  return isMissing(value) ? t.app.missing : String(value);
}

export function formatYear(year) {
  if (isMissing(year)) return t.app.missing;
  return year < 0 ? t.app.bc(Math.abs(year)) : String(year);
}

export function formatGrade(grade) {
  return isMissing(grade) ? t.app.missing : Number(grade).toFixed(1);
}

export function formatAverage(value) {
  return isMissing(value) ? t.app.missing : Number(value).toFixed(2);
}

const dateFormat = new Intl.DateTimeFormat("en-US", { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" });

/** "1821-11-11" -> "Nov 11, 1821" (UTC, so the day never shifts). */
export function formatDate(iso) {
  if (isMissing(iso)) return t.app.missing;
  const date = new Date(`${iso}T00:00:00Z`);
  return Number.isNaN(date.getTime()) ? t.app.missing : dateFormat.format(date);
}

export function joinNames(names) {
  return names && names.length ? names.join(", ") : t.app.missing;
}

export const currentYear = () => new Date().getFullYear();

export function todayIso() {
  const now = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

export const compareText = (a, b) => String(a).localeCompare(String(b), "en", { sensitivity: "base", numeric: true });

/** Case- and accent-insensitive "contains". */
export function normalize(text) {
  return String(text ?? "")
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .trim();
}

export function debounce(fn, wait) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

export function downloadFile(filename, content, type) {
  const blob = content instanceof Blob ? content : new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/** RFC 4180 CSV, with a BOM so spreadsheet apps read UTF-8 accents correctly. */
export function toCsv(rows) {
  const escape = (value) => {
    const text = value === null || value === undefined ? "" : String(value);
    return /[",\n\r]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
  };
  return "﻿" + rows.map((row) => row.map(escape).join(",")).join("\r\n");
}

export const prefersReducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

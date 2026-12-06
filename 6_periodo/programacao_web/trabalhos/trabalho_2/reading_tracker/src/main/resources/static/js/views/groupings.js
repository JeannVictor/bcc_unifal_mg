// Views computed from the data: books by century (FR-10) and authors by nationality (FR-11).

import { clear, h, uid } from "../dom.js";
import { t } from "../strings.js";
import { getAuthorsByNationality, getBooksByCentury } from "../store.js";
import { formatDate, formatYear, joinNames, isMissing } from "../utils.js";
import { emptyState, errorState, pageHead, skeleton } from "../ui/page.js";
import { cover } from "../ui/cover.js";
import { openBookDetails } from "../forms/book-details.js";

let activeTab = "century";

export async function renderViews(container, { refresh }) {
  const head = pageHead({ eyebrow: t.views.eyebrow, title: t.views.title, meta: t.views.meta });
  const panel = h("div", { role: "tabpanel", tabindex: "0" });
  const tabs = [
    { id: "century", label: t.views.centuryTab, render: renderCenturies },
    { id: "nationality", label: t.views.nationalityTab, render: renderNationalities },
  ].map((tab) => ({ ...tab, button: h("button", { class: "tab", type: "button", role: "tab", id: uid(`tab-${tab.id}`) , text: tab.label }) }));

  const tablist = h("div", { class: "tabs", role: "tablist", "aria-label": t.views.title }, tabs.map((tab) => tab.button));
  clear(container).append(head, tablist, panel);

  function select(id, { focus = false } = {}) {
    activeTab = id;
    for (const tab of tabs) {
      const selected = tab.id === id;
      tab.button.setAttribute("aria-selected", String(selected));
      tab.button.tabIndex = selected ? 0 : -1;
      if (selected) {
        panel.setAttribute("aria-labelledby", tab.button.id);
        if (focus) tab.button.focus();
        tab.render(panel, refresh);
      }
    }
  }

  tabs.forEach((tab, index) => {
    tab.button.addEventListener("click", () => select(tab.id));
    // arrow keys move between tabs (WAI-ARIA tabs pattern)
    tab.button.addEventListener("keydown", (event) => {
      const step = event.key === "ArrowRight" ? 1 : event.key === "ArrowLeft" ? -1 : 0;
      if (!step) return;
      event.preventDefault();
      select(tabs[(index + step + tabs.length) % tabs.length].id, { focus: true });
    });
  });

  select(activeTab);
}

async function renderCenturies(panel, refresh) {
  panel.replaceChildren(skeleton(6));
  let groups;
  try {
    groups = await getBooksByCentury();
  } catch (error) {
    panel.replaceChildren(errorState(error, refresh));
    return;
  }
  if (!groups.length) {
    panel.replaceChildren(emptyState({ title: t.views.empty }));
    return;
  }

  // chronological groups: a real sequence, so they are drawn as a timeline
  panel.replaceChildren(h("ol", { class: "timeline list-plain stagger" }, groups.map((group) => h("li", { class: ["timeline__group", group.centuryNumber === null && "timeline__group--unknown"] },
    h("div", { class: "timeline__marker" },
      h("h2", { class: "timeline__century", text: group.century }),
      h("p", { class: "muted", text: t.views.booksCount(group.books.length) })),
    h("ul", { class: "timeline__books list-plain" }, group.books.map((book) => h("li", { class: "timeline__book" },
      h("span", { class: "timeline__year num", text: formatYear(book.publicationYear) }),
      cover({ title: book.title, coverUrl: book.coverUrl, size: "xs" }),
      h("span", {},
        h("button", { class: "link-button cell-title", type: "button", text: book.title, on: { click: () => openBookDetails({ bookId: book.id, onChanged: refresh }) } }),
        h("span", { class: "cell-sub", text: joinNames(book.authorNames) }))))),
  ))));
}

async function renderNationalities(panel, refresh) {
  panel.replaceChildren(skeleton(6));
  let groups;
  try {
    groups = await getAuthorsByNationality();
  } catch (error) {
    panel.replaceChildren(errorState(error, refresh));
    return;
  }
  if (!groups.length) {
    panel.replaceChildren(emptyState({ title: t.views.empty }));
    return;
  }

  panel.replaceChildren(h("div", { class: "nations stagger" }, groups.map((group) => h("section", { class: "nation card" },
    h("div", { class: "card__head" },
      h("h2", { class: "nation__name", text: group.country }),
      h("p", { class: "muted", text: t.views.authorsCount(group.authors.length) })),
    h("ul", { class: "nation__authors list-plain" }, group.authors.map((author) => h("li", { class: "nation__author" },
      h("h3", { class: "nation__author-name", text: author.name }),
      h("dl", { class: "dl" },
        h("dt", { text: t.views.born }), h("dd", { class: "num", text: formatDate(author.birthDate) }),
        h("dt", { text: t.views.died }), h("dd", { class: "num", text: formatDate(author.deathDate) }),
        h("dt", { text: t.views.age }), h("dd", { class: "num", text: ageText(author) }),
        h("dt", { text: t.views.booksRead }),
        h("dd", {}, author.booksRead.length
          ? h("ul", { class: "inline-list list-plain" }, author.booksRead.map((book) => h("li", {},
            h("button", { class: "link-button", type: "button", text: book.title, on: { click: () => openBookDetails({ bookId: book.id, onChanged: refresh }) } }))))
          : h("span", { class: "muted", text: t.views.noBooksRead }))),
    ))),
  ))));
}

function ageText(author) {
  if (isMissing(author.age)) return t.app.missing;
  return author.deathDate ? t.views.ageAtDeath(author.age) : t.views.ageAlive(author.age);
}

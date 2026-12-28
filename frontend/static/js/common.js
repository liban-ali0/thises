/* Data lookups and helpers shared by explore.js and rankings.js. */
window.Competence = (function () {
  "use strict";
  const data = JSON.parse(document.getElementById("explore-data").textContent);
  const text = JSON.parse(document.getElementById("explore-text").textContent);
  const lang = document.documentElement.lang;
  const YEARS = [2021, 2023, 2026];
  const $ = id => document.getElementById(id);
  const number = (value, digits = 2) =>
    value.toLocaleString(lang, {minimumFractionDigits: digits, maximumFractionDigits: digits});
  const fill = (template, values) => template.replace(/\{(\w+)\}/g, (_, key) => values[key]);
  const fold = value => value.toLocaleLowerCase("tr").trim();

  // Entries by year, then by subfield or university.
  const bySub = {}, byUni = {};
  for (const year of YEARS) {
    bySub[year] = new Map(); byUni[year] = new Map();
    for (const row of data.entries[year]) {
      // "listed" means in the 50-100 bands (2021) or above both medians (2023, 2026).
      const entry = year === 2021 ? {sub: row[0], uni: row[1], place: row[2], band: row[3], code: row[4], listed: true}
        : year === 2023 ? {sub: row[0], uni: row[1], listed: true}
        : {sub: row[0], uni: row[1], q: row[2], v: row[3], place: row[4], listed: row[5] === 1};
      for (const [map, key] of [[bySub[year], entry.sub], [byUni[year], entry.uni]]) {
        if (!map.has(key)) map.set(key, []);
        map.get(key).push(entry);
      }
    }
    for (const list of bySub[year].values()) {
      list.sort((a, b) => (a.place || 0) - (b.place || 0) || data.unis[a.uni].localeCompare(data.unis[b.uni], "tr"));
    }
  }
  const uniIndex = new Map(data.unis.map((name, i) => [fold(name), i]));
  const fields = [...new Set(data.subs.map(s => s.field))].sort((a, b) => a.localeCompare(b, "tr"));

  function findUniversity(name) {
    const value = fold(name);
    if (!value) return undefined;
    if (uniIndex.has(value)) return uniIndex.get(value);
    const matches = [...uniIndex].filter(([key]) => key.includes(value));
    return matches.length === 1 ? matches[0][1] : undefined;
  }

  function fillUniversityNames() {
    $("uni-names").append(...[...data.unis].sort((a, b) => a.localeCompare(b, "tr")).map(name => {
      const option = document.createElement("option"); option.value = name; return option;
    }));
  }

  function element(tag, content, className) {
    const node = document.createElement(tag);
    if (content !== undefined) node.textContent = content;
    if (className) node.className = className;
    return node;
  }

  function table(headers, rows) {
    const wrap = element("div", undefined, "table-scroll"), node = element("table");
    const head = node.createTHead().insertRow();
    for (const header of headers) {
      const cell = element("th", header); cell.scope = "col"; head.append(cell);
    }
    const body = node.createTBody();
    for (const {cells, selected} of rows) {
      const row = body.insertRow();
      if (selected) row.className = "selected";
      for (const cell of cells) row.insertCell().append(cell);
    }
    wrap.append(node);
    return wrap;
  }

  const entryFor = (year, sub, uni) => (bySub[year].get(sub) || []).find(e => e.uni === uni);
  const placeText = (year, entry) => {
    if (!entry) return text.not_listed;
    if (!entry.place) return text.listed;
    return fill(text.of, {p: entry.place, n: data.subs[entry.sub].years[year][2]});
  };

  return {data, text, YEARS, bySub, byUni, uniIndex, fields, $, number, fill, fold,
          element, table, entryFor, placeText, findUniversity, fillUniversityNames};
})();

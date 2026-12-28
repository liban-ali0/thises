/* Leaderboard, university comparison and 2021 table for /rankings. */
(function () {
  "use strict";
  const {data, text, YEARS, byUni, bySub, fields, $, number, fill, fold,
         element, placeText, findUniversity, fillUniversityNames} = window.Competence;
  const TABS = ["leaders", "compare", "table"], METRICS = ["listed", "first", "top3"], TOP = 20;
  const BANDS = ["90-100", "75-90", "50-75"];
  const OSTIM = findUniversity("OSTİM Teknik Üniversitesi");
  const state = {tab: "leaders", year: 2021, metric: "listed", field: "", all: false,
                 a: null, b: null, years: [2021, 2026], both: false, q: "", sort: "no", desc: false};

  function readUrl() {
    const query = new URLSearchParams(location.search);
    const pick = (key, allowed) => { if (allowed.includes(query.get(key))) state[key] = query.get(key); };
    pick("tab", TABS); pick("metric", METRICS); pick("field", fields);
    pick("sort", ["no", "label", "field", "listed", "share", "band90", "band75", "band50"]);
    if (YEARS.includes(Number(query.get("year")))) state.year = Number(query.get("year"));
    const years = (query.get("years") || "").split(",").map(Number);
    if (YEARS.some(y => years.includes(y))) state.years = YEARS.filter(y => years.includes(y));
    state.a = findUniversity(query.get("a") || "") ?? null;
    state.b = findUniversity(query.get("b") || "") ?? null;
    state.both = query.get("both") === "1";
    state.desc = query.get("desc") === "1";
    state.q = query.get("q") || "";
  }

  function writeUrl() {
    const query = new URLSearchParams({tab: state.tab});
    if (state.field) query.set("field", state.field);
    if (state.tab === "leaders") { query.set("year", state.year); query.set("metric", state.metric); }
    if (state.tab === "compare") {
      if (state.a !== null) query.set("a", data.unis[state.a]);
      if (state.b !== null) query.set("b", data.unis[state.b]);
      query.set("years", state.years.join(","));
      if (state.both) query.set("both", "1");
    }
    if (state.tab === "table") {
      if (state.q) query.set("q", state.q);
      query.set("sort", state.sort);
      if (state.desc) query.set("desc", "1");
    }
    history.replaceState(null, "", "?" + query);
  }

  function universityLink(uni, years) {
    const link = element("a", data.unis[uni]);
    link.href = "/explore?" + new URLSearchParams({years: years.join(","), uni: data.unis[uni]});
    return link;
  }
  const inField = sub => !state.field || (sub !== null && data.subs[sub].field === state.field);
  const press = (selector, test) => {
    for (const button of document.querySelectorAll(selector)) button.setAttribute("aria-pressed", String(test(button)));
  };

  // ---- Leaderboard ------------------------------------------------------
  function drawLeaders() {
    // The 2023 report has no numbered places, so only the listed count exists.
    const metric = state.year === 2023 ? "listed" : state.metric;
    const counts = {listed: e => e.listed, first: e => e.place === 1, top3: e => e.place <= 3}[metric];
    const rows = [...byUni[state.year]].map(([uni, entries]) => {
      const hits = entries.filter(e => inField(e.sub) && counts(e));
      return {uni, total: hits.length, bands: BANDS.map(b => hits.filter(e => e.band === b).length)};
    }).filter(r => r.total);
    rows.sort((a, b) => b.total - a.total || data.unis[a.uni].localeCompare(data.unis[b.uni], "tr"));
    rows.forEach((r, i) => { r.rank = i && rows[i - 1].total === r.total ? rows[i - 1].rank : i + 1; });

    press("[data-year]", b => Number(b.dataset.year) === state.year);
    $("metric").value = metric;
    for (const option of $("metric").options) option.disabled = state.year === 2023 && option.value !== "listed";
    $("leaders-metric").textContent = text["m_" + metric];
    $("leaders-about").textContent = text["about_" + metric + (metric === "listed" ? state.year : "")];
    $("leaders-key").hidden = state.year !== 2021;

    const shown = state.all ? rows : rows.slice(0, TOP);
    const own = rows.find(r => r.uni === OSTIM);
    if (own && !shown.includes(own)) shown.push(own);
    const max = rows.length ? rows[0].total : 1, body = $("leaders-body");
    body.replaceChildren(...shown.map(r => {
      const row = element("tr", undefined, r.uni === OSTIM ? "own" : "");
      const bar = element("div", undefined, "bar");
      const parts = state.year === 2021
        ? r.bands.map((n, i) => [n, ["band-90", "band-75", "band-50"][i], text[["band90", "band75", "band50"][i]] + ": " + n])
        : [[r.total, "year-bar-" + state.year, String(r.total)]];
      for (const [n, className, title] of parts) if (n) {
        const part = element("span", undefined, className);
        part.style.width = 100 * n / max + "%"; part.title = title;
        bar.append(part);
      }
      const cells = [r.rank, universityLink(r.uni, [state.year]), r.total, bar].map(c => {
        const cell = element("td"); cell.append(c); return cell;
      });
      cells[0].className = cells[2].className = "num";
      row.append(...cells);
      return row;
    }));
    $("leaders-note").textContent = !rows.length ? text.no_rows : own ? "" : text.ostim_none;
    $("leaders-more").hidden = rows.length <= TOP;
    $("leaders-more").textContent = state.all ? text.show_top : fill(text.show_all, {n: rows.length});
  }

  // ---- Comparison -------------------------------------------------------
  function drawCompare() {
    press("[data-compare-year]", b => state.years.includes(Number(b.dataset.compareYear)));
    for (const id of ["a", "b"]) {
      $("uni-" + id).value = state[id] === null ? "" : data.unis[state[id]];
      $("error-" + id).textContent = "";
    }
    $("only-both").checked = state.both;
    const result = $("compare-result");
    result.replaceChildren();
    if (state.a === null || state.b === null || state.a === state.b) {
      result.append(element("p", state.a !== null && state.a === state.b ? text.same : text.pick_two, "muted"));
      return;
    }
    const pair = [state.a, state.b];
    const maps = state.years.map(year => pair.map(uni =>
      new Map((byUni[year].get(uni) || []).filter(e => inField(e.sub)).map(e => [e.sub, e]))));
    state.years.forEach((year, i) => {
      const [first, second] = maps[i], shared = [...first.keys()].filter(sub => second.has(sub));
      if (year === 2023) return result.append(element("p", fill(text.verdict23, {n: shared.length}), "verdict"));
      const gaps = shared.map(sub => first.get(sub).place - second.get(sub).place);
      result.append(element("p", fill(text.verdict, {
        y: year, n: shared.length, a: data.unis[pair[0]], b: data.unis[pair[1]],
        x: gaps.filter(g => g < 0).length, z: gaps.filter(g => g > 0).length, t: gaps.filter(g => !g).length}), "verdict"));
    });
    let subs = [...new Set(maps.flat().flatMap(m => [...m.keys()]))];
    if (state.both) subs = subs.filter(sub => maps.some(([x, y]) => x.has(sub) && y.has(sub)));
    subs.sort((x, y) => data.subs[x].label.localeCompare(data.subs[y].label, "tr"));
    if (!subs.length) { result.append(element("p", text.no_rows, "muted")); return; }

    const wrap = element("div", undefined, "table-scroll"), table = element("table", undefined, "data-table");
    const head = table.createTHead(), top = head.insertRow(), names = head.insertRow();
    const corner = element("th", text.subfield); corner.rowSpan = 2; corner.scope = "col"; top.append(corner);
    for (const year of state.years) {
      const cell = element("th", String(year)); cell.colSpan = 2; cell.scope = "colgroup"; top.append(cell);
      for (const uni of pair) { const name = element("th"); name.scope = "col"; name.append(universityLink(uni, [year])); names.append(name); }
    }
    const body = table.createTBody();
    for (const sub of subs) {
      const row = body.insertRow();
      row.insertCell().textContent = data.subs[sub].label;
      state.years.forEach((year, i) => {
        const [x, y] = maps[i].map(m => m.get(sub));
        for (const [mine, other] of [[x, y], [y, x]]) {
          const cell = row.insertCell();
          cell.textContent = placeText(year, mine);
          cell.className = "num" + (mine && other && mine.place < other.place ? " ahead" : "");
        }
      });
    }
    wrap.append(table);
    result.append(element("p", text.bold, "muted"), wrap);
    for (const year of state.years) result.append(element("p", text["note" + String(year).slice(2)], "muted"));
    if (state.years.includes(2021) && state.years.includes(2026)) result.append(element("p", text.compare, "muted"));
  }

  // ---- 2021 table -------------------------------------------------------
  const sheet = data.sheet.map(([no, label, sub, total, listed]) => {
    const groups = BANDS.map(b => (sub === null ? [] : bySub[2021].get(sub) || []).filter(e => e.band === b));
    return {no, label, sub, total, listed, groups, field: sub === null ? "" : data.subs[sub].field,
            share: total ? 100 * listed / total : 0,
            band90: groups[0].length, band75: groups[1].length, band50: groups[2].length,
            search: fold([label, ...groups.flat().map(e => data.unis[e.uni])].join("\n"))};
  });

  function drawTable() {
    const value = fold(state.q);
    const rows = sheet.filter(r => inField(r.sub) && r.search.includes(value));
    const key = state.sort, sign = state.desc ? -1 : 1;
    rows.sort((a, b) => sign * (typeof a[key] === "string" ? a[key].localeCompare(b[key], "tr") : a[key] - b[key]) || a.no - b.no);
    for (const header of document.querySelectorAll("[data-sort]")) {
      const active = header.dataset.sort === key;
      header.setAttribute("aria-sort", !active ? "none" : state.desc ? "descending" : "ascending");
      header.querySelector("span").textContent = !active ? "↕" : state.desc ? "▼" : "▲";
    }
    if ($("table-search").value !== state.q) $("table-search").value = state.q;
    $("table-count").textContent = rows.length ? fill(text.count, {n: rows.length, total: sheet.length}) : text.no_rows;
    $("table-body").replaceChildren(...rows.map(r => {
      const row = element("tr");
      const plain = [r.no, r.label, r.field || "–", r.listed + " / " + r.total, r.total ? number(r.share) : "–"];
      plain.forEach((content, i) => row.append(element("td", String(content), i === 1 || i === 2 ? "" : "num")));
      for (const group of r.groups) {
        const cell = element("td");
        if (!group.length) cell.textContent = "–";
        for (const e of group) {
          const line = element("div", e.place + ". ");
          line.append(universityLink(e.uni, [2021]));
          cell.append(line);
        }
        row.append(cell);
      }
      return row;
    }));
  }

  // ---- Controls ---------------------------------------------------------
  function render() {
    for (const tab of TABS) {
      $("tab-" + tab).setAttribute("aria-selected", String(tab === state.tab));
      $("panel-" + tab).hidden = tab !== state.tab;
    }
    for (const select of document.querySelectorAll("[data-field]")) select.value = state.field;
    ({leaders: drawLeaders, compare: drawCompare, table: drawTable})[state.tab]();
    writeUrl();
  }
  const on = (selector, event, action) => {
    for (const node of document.querySelectorAll(selector)) node.addEventListener(event, () => { action(node); render(); });
  };

  for (const select of document.querySelectorAll("[data-field]")) {
    select.append(new Option(text.all, ""), ...fields.map(f => new Option(f, f)));
  }
  fillUniversityNames();
  on("[data-tab]", "click", b => { state.tab = b.dataset.tab; });
  on("[data-field]", "change", s => { state.field = s.value; });
  on("[data-year]", "click", b => { state.year = Number(b.dataset.year); });
  on("#metric", "change", s => { state.metric = s.value; });
  on("#leaders-more", "click", () => { state.all = !state.all; });
  on("[data-compare-year]", "click", b => {
    const year = Number(b.dataset.compareYear);
    const next = YEARS.filter(y => (y === year) !== state.years.includes(y));
    if (next.length) state.years = next;  // At least one year stays on.
  });
  on("#only-both", "change", c => { state.both = c.checked; });
  on("#table-search", "input", i => { state.q = i.value; });
  on("[data-sort] button", "click", b => {
    const key = b.closest("th").dataset.sort;
    state.desc = key === state.sort ? !state.desc : ["listed", "share", "band90", "band75", "band50"].includes(key);
    state.sort = key;
  });
  for (const id of ["a", "b"]) {
    $("uni-" + id).addEventListener("change", event => {
      const value = event.target.value, index = findUniversity(value);
      if (value.trim() && index === undefined) { $("error-" + id).textContent = text.unknown; return; }
      state[id] = index ?? null;
      render();
    });
  }
  readUrl();
  render();
})();

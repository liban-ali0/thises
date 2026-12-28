/* /services: one field and one subfield, shown in every year. */
(function () {
  "use strict";
  const {data, text, YEARS: ALL_YEARS, bySub, fields: allFields, $, number, fill, element, entryFor, placeText, findUniversity} = window.Competence;
  const page = JSON.parse($("services-page").textContent);
  const YEARS = page.years;  // all years on Services, only 2026 on Home
  const fields = allFields.filter(f => data.subs.some(s => s.field === f && YEARS.some(y => s.years[y])));
  const OTHER = {2021: 2023, 2023: 2021, 2026: 2023};
  const MAX = [60, 40], BANDS = ["90-100", "75-90", "50-75"];
  const OSTIM = findUniversity("OSTİM Teknik Üniversitesi");
  const lang = document.documentElement.lang;
  const sheet = new Map(data.sheet.filter(r => r[2] !== null).map(r => [r[2], r]));
  const byLabel = (a, b) => data.subs[a].label.localeCompare(data.subs[b].label, "tr");
  const mp = score => Math.hypot(score[0], score[1]);
  const shown = value => Math.round(value * 100) / 100;  // so the change matches the scores on screen
  const signed = value => (value > 0 ? "+" : value < 0 ? "−" : "") + number(Math.abs(value));
  const percent = value => lang === "tr" ? "%" + number(value) : number(value) + "%";

  const state = {field: fields[0], sub: null, years: [...YEARS], scale: "fit", guides: false, sort: "total", desc: true,
    column: "mp", columnDesc: true};  // order of the subfield tables

  function readUrl() {
    const query = new URLSearchParams(location.search);
    if (fields.includes(page.field)) state.field = page.field;
    else if (page.field) {
      $("field-notice").textContent = fill(text.legacy, {f: page.field});
      $("field-notice").hidden = false;
    }
    const sub = data.subs.findIndex(s => s.field === state.field && s.label === query.get("sub"));
    if (sub >= 0) state.sub = sub;
    const years = (query.get("years") || "").split(",").map(Number);
    if (YEARS.some(y => years.includes(y))) state.years = YEARS.filter(y => years.includes(y));
    const target = Number(location.hash.replace("#chart-", ""));  // Never link to a hidden year.
    if (YEARS.includes(target)) state.years = YEARS.filter(y => y === target || state.years.includes(y));
    if (query.get("scale") === "full") state.scale = "full";
    state.guides = query.get("guides") === "1";
  }

  function writeUrl() {
    const query = new URLSearchParams({field: state.field});
    if (state.sub !== null) query.set("sub", data.subs[state.sub].label);
    if (state.years.length < YEARS.length) query.set("years", state.years.join(","));
    if (state.scale === "full") query.set("scale", "full");
    if (state.guides) query.set("guides", "1");
    history.replaceState(null, "", "?" + query + location.hash);
  }

  const inField = () => data.subs.map((s, i) => i).filter(i => data.subs[i].field === state.field);
  const COLUMN = {q: score => score[0], v: score => score[1], mp};
  const inYear = year => inField().filter(i => data.subs[i].years[year]).sort((a, b) => (state.columnDesc ? -1 : 1)
    * (state.column === "label" ? byLabel(a, b) : COLUMN[state.column](data.subs[a].years[year]) - COLUMN[state.column](data.subs[b].years[year])));

  function anchor(label, href) { const a = element("a", label); a.href = href; return a; }
  function paragraph(content, className) { return element("p", content, className); }
  function university(uni, year) {
    return anchor(data.unis[uni], "/explore?" + new URLSearchParams({years: year, uni: data.unis[uni]}));
  }

  function select(sub, year) {
    state.sub = sub;
    render();
    // On narrow screens the result is above or below the visible part of the page.
    if (year && window.innerWidth <= 1100) {
      const detail = $("detail-" + year);
      detail.focus({preventScroll: true});
      detail.scrollIntoView({block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth"});
    }
  }

  // Each position in a worksheet code keeps its own colour.
  function codeChips(code) {
    const box = element("span", undefined, "code");
    code.split("-").forEach((part, i) => box.append(element("span", part, "code-" + (i + 1))));
    return box;
  }

  // ---- The chosen subfield in all years ---------------------------------
  function drawAcross() {
    const box = $("across");
    if (!box) return;
    box.replaceChildren();
    if (state.sub === null) { box.append(paragraph(text.across_start)); return; }
    const sub = data.subs[state.sub];
    box.append(element("h2", fill(text.across, {s: sub.label})));
    const table = element("table", undefined, "data-table"), head = table.createTHead().insertRow();
    [text.year, text.quality, text.volume, text.measure].forEach((label, i) => {
      const cell = element("th", label, i === 1 || i === 2 ? "num" : ""); cell.scope = "col"; head.append(cell);
    });
    const body = table.createTBody();
    for (const year of ALL_YEARS) {
      const score = sub.years[year], row = body.insertRow();
      const header = element("th", String(year)); header.scope = "row"; row.append(header);
      if (score) {
        row.append(element("td", number(score[0]), "num"), element("td", number(score[1]), "num"),
          element("td", fill(text["m" + year], {n: score[2]})));
      } else {
        const cell = element("td", text.missing, "muted"); cell.colSpan = 3; row.append(cell);
      }
    }
    const wrap = element("div", undefined, "table-scroll"); wrap.append(table);
    const top = element("div", undefined, "across-top"), code = sheet.get(state.sub);
    top.append(wrap);
    if (code) {
      const card = element("div", undefined, "sheet-code"), line = element("div", undefined, "sheet-line");
      line.append(codeChips(code[5]), element("span", text.index + " " + code[0], "sheet-index"));
      card.append(element("h3", text.codes), line, paragraph(text.codes_hint));
      top.append(card);
    }
    box.append(top);
    const [first, second] = [sub.years[2021], sub.years[2023]];
    if (first && second) box.append(paragraph(fill(text.change, {q: signed(shown(second[0]) - shown(first[0])), v: signed(shown(second[1]) - shown(first[1]))})));
    if (sub.years[2026] && (first || second)) box.append(paragraph(text.caution));
    if (ALL_YEARS.some(y => !sub.years[y])) box.append(paragraph(text.renamed, "muted"));
  }

  // ---- Universities of the chosen subfield in one year ------------------
  function ostimLine(year, onList) {
    const entry = entryFor(year, state.sub, OSTIM), line = paragraph(undefined, "ostim");
    line.append(year === 2026
      ? (entry ? fill(text.ostim_place, {p: placeText(2026, entry)}) + (onList ? "" : ". " + text.ostim_absent) : text.ostim_unscored)
      : onList ? text.ostim_listed : text.ostim_absent);
    if (year === 2026) line.append(" ", anchor(text.ostim_more, "/ostim-2026"));
    return line;
  }

  function detail2021(box, entries) {
    const row = sheet.get(state.sub);
    if (row) {
      const line = element("div", undefined, "sheet-line");
      line.append(codeChips(row[5]), element("span", text.index + " " + row[0], "sheet-index"));
      box.append(line);
    }
    const total = row ? row[3] : 0;
    box.append(paragraph(fill(text.listed_count, {x: entries.length, n: total, p: percent(total ? 100 * entries.length / total : 0)})),
      ostimLine(2021, entries.some(e => e.uni === OSTIM)));
    for (const band of BANDS) {
      const group = entries.filter(e => e.band === band);
      box.append(element("h4", text.band + " " + band.replace("-", "–"), "band-title code-" + (BANDS.indexOf(band) + 1)));
      if (!group.length) { box.append(paragraph(text.no_band, "muted")); continue; }
      // The numbers are places in the whole subfield, so they continue from band to band.
      const list = element("ol");
      for (const e of group) { const item = element("li"); item.value = e.place; const line = element("div", undefined, "coded");
        line.append(university(e.uni, 2021), codeChips(e.code)); item.append(line); list.append(item); }
      box.append(list);
    }
    box.append(paragraph(text.note21, "muted"));
    const link = paragraph(); link.append(anchor(text.method_link, "/methodology#panel-2021"));
    box.append(link);
  }

  function detail2023(box, entries) {
    if (entries.length) {
      box.append(paragraph(fill(text.above_2023, {x: entries.length})), ostimLine(2023, entries.some(e => e.uni === OSTIM)));
      const list = element("ul");
      for (const e of entries) { const item = element("li"); item.append(university(e.uni, 2023)); list.append(item); }
      box.append(list);
    } else box.append(paragraph(text.no_list, "muted"));
    box.append(paragraph(text.note23, "muted"));
    const at = page.reports[state.sub];
    if (at) { const link = paragraph(); link.append(anchor(fill(text.figure_link, {figure: "1-" + (at - 35), page: at}), page.report23 + "#page=" + at)); box.append(link); }
  }

  function detail2026(box, all) {
    const median = data.subs[state.sub].years[2026], entries = all.filter(e => e.listed);
    box.append(paragraph(fill(text.above_count, {x: entries.length, n: median[2]})),
      paragraph(fill(text.medians, {q: number(median[0]), v: number(median[1])})),
      ostimLine(2026, entries.some(e => e.uni === OSTIM)), paragraph(text.total_note, "muted"));
    const columns = [["place", text.place, e => e.place], ["name", text.university, e => data.unis[e.uni]],
      ["q", text.quality, e => e.q], ["v", text.volume, e => e.v], ["total", text.total, e => e.q + e.v]];
    const value = columns.find(c => c[0] === state.sort)[2];
    entries.sort((a, b) => {
      const [x, y] = [value(a), value(b)];
      return (state.desc ? -1 : 1) * (typeof x === "string" ? x.localeCompare(y, "tr") : x - y) || a.place - b.place;
    });
    const table = element("table", undefined, "data-table"), head = table.createTHead().insertRow();
    for (const [key, label] of columns) {
      const cell = element("th"), button = element("button", label + (key === state.sort ? (state.desc ? " ▼" : " ▲") : ""));
      cell.scope = "col"; button.type = "button"; button.dataset.sort = key;
      cell.setAttribute("aria-sort", key !== state.sort ? "none" : state.desc ? "descending" : "ascending");
      button.addEventListener("click", () => {
        state.desc = key === state.sort ? !state.desc : !["name", "place"].includes(key);
        state.sort = key;
        drawDetail(2026);
        document.querySelector(`#detail-2026 [data-sort="${key}"]`).focus();
      });
      cell.append(button); head.append(cell);
    }
    const body = table.createTBody();
    for (const e of entries) {
      const row = body.insertRow();
      if (e.uni === OSTIM) row.className = "own";
      row.insertCell().textContent = e.place;
      row.insertCell().append(university(e.uni, 2026));
      for (const n of [e.q, e.v, e.q + e.v]) row.append(element("td", number(n), "num"));
    }
    const wrap = element("div", undefined, "table-scroll"); wrap.append(table); box.append(wrap);
  }

  function drawDetail(year) {
    const box = $("detail-" + year);
    box.replaceChildren();
    if (state.sub === null) { box.append(paragraph(text.panel_start, "muted")); return; }
    const sub = data.subs[state.sub];
    if (!sub.years[year]) { box.append(paragraph(fill(text.not_in_year, {s: sub.label, y: year}))); return; }
    box.append(element("h3", sub.label));
    ({2021: detail2021, 2023: detail2023, 2026: detail2026})[year](box, [...(bySub[year].get(state.sub) || [])]);
    box.scrollTop = 0;
  }

  // ---- Table and chart of one year --------------------------------------
  function drawTable(year) {
    $("caption-" + year).textContent = fill(text.table_label, {f: state.field, y: year});
    for (const button of document.querySelectorAll(`#body-${year} [data-column]`)) {
      const active = button.dataset.column === state.column;
      button.dataset.label = button.dataset.label || button.textContent;
      button.textContent = button.dataset.label + (active ? (state.columnDesc ? " ▼" : " ▲") : "");
      button.parentElement.setAttribute("aria-sort", !active ? "none" : state.columnDesc ? "descending" : "ascending");
    }
    const list = inYear(year), averages = [[text.legend_all, page.averages[year]]];
    if (list.length > 1) averages.unshift([text.legend_mean, [0, 1].map(k => list.reduce((sum, i) => sum + data.subs[i].years[year][k], 0) / list.length)]);
    $("averages-" + year).replaceChildren(...averages.map(([label, score]) => {
      const row = element("tr");
      row.append(element("td"), element("td", label), ...[score[0], score[1], mp(score)].map(v => element("td", number(v), "num")));
      return row;
    }));
    $("rows-" + year).replaceChildren(...list.map((i, n) => {
      const score = data.subs[i].years[year], row = element("tr"), name = element("td");
      const button = element("button", data.subs[i].label, "link");
      button.type = "button"; button.dataset.sub = i;
      name.append(button);
      if (i === state.sub) row.setAttribute("aria-current", "true");
      row.append(element("td", String(n + 1)), name,
        ...[score[0], score[1], mp(score)].map(v => element("td", number(v), "num")));
      row.addEventListener("click", () => {
        select(i, year);
        if (window.innerWidth > 1100) document.querySelector(`#rows-${year} [data-sub="${i}"]`).focus({preventScroll: true});
      });
      return row;
    }));
  }

  const documents = {};
  function points(list, year, faint) {
    const columns = {x: [], y: [], label: [], mp: [], size: [], alpha: [], line: [], id: []};
    for (const i of [...list].sort((a, b) => (a === state.sub) - (b === state.sub))) {
      const score = data.subs[i].years[year], chosen = i === state.sub;
      const row = {x: score[0], y: score[1], label: data.subs[i].label, mp: mp(score), id: i,
        size: chosen ? (faint ? 13 : 17) : faint ? 8 : 11,
        alpha: faint ? (chosen ? .8 : .35) : chosen || state.sub === null ? .9 : .5,
        line: chosen ? "#111827" : "#ffffff"};
      for (const key in columns) columns[key].push(row[key]);
    }
    return columns;
  }

  function drawChart(year) {
    const doc = documents[year];
    if (!doc) return;
    const get = name => doc.get_model_by_name(name + "-" + year), list = inYear(year), others = inYear(OTHER[year]);
    get("points").data = points(list, year, false);
    get("other").data = points(others, OTHER[year], true);
    const average = k => list.reduce((sum, i) => sum + data.subs[i].years[year][k], 0) / list.length;
    // With one subfield the average is the point itself.
    get("mean").data = list.length > 1 ? {x: [average(0)], y: [average(1)]} : {x: [], y: []};
    const plot = get("plot"), legend = get("legend");
    plot.title.text = year + " – " + state.field;
    for (const renderer of plot.renderers) if (renderer.name === "guide") renderer.visible = state.guides;
    const width = window.innerWidth;
    legend.ncols = width < 700 ? 1 : 3;
    legend.items.forEach((item, i) => {
      if (item.name === "guide-item") item.visible = state.guides;
      const count = i === 0 ? list.length : i === 1 ? others.length : 0;
      if (i < 2) item.visible = count > 0;
      if (count) item.index = count - 1;
    });
    const scores = [...list.map(i => data.subs[i].years[year]), ...others.map(i => data.subs[i].years[OTHER[year]])];
    [plot.x_range, plot.y_range].forEach((range, k) => {
      let start = 0, end = MAX[k] + 1;
      if (state.scale === "fit" && scores.length) {
        const values = scores.map(s => s[k]), low = Math.min(...values), high = Math.max(...values);
        const pad = Math.max((high - low) * .1, 1.5);
        start = Math.max(0, low - pad); end = Math.min(end, high + pad);
      }
      range.setv({start, end, reset_start: start, reset_end: end});
    });
  }

  window.servicesTap = function (year, plot, x, y) {
    const scale = [plot.inner_width / (plot.x_range.end - plot.x_range.start), plot.inner_height / (plot.y_range.end - plot.y_range.start)];
    let best = null, distance = 28;  // pixels
    for (const i of inYear(year)) {
      const score = data.subs[i].years[year], d = Math.hypot((score[0] - x) * scale[0], (score[1] - y) * scale[1]);
      if (d < distance) { best = i; distance = d; }
    }
    if (best !== null) setTimeout(() => select(best, year), 0);
  };

  function drawFootnote() {
    const box = $("footnote-2023"), note = page.footnotes[state.field];
    if (!box) return;
    box.hidden = !note;
    if (!note) return;
    const list = element("ul"), link = paragraph();
    for (const name of note[2]) list.append(element("li", name));
    link.append(anchor(fill(text.footnote_link, {page: note[1]}), page.report23 + "#page=" + note[1]));
    box.replaceChildren(element("h3", note[0]), paragraph(text.footnote), list, link);
  }

  function csv(year) {
    const cell = v => typeof v === "string" ? '"' + v.replace(/"/g, '""') + '"' : v.toFixed(2).replace(".", lang === "tr" ? "," : ".");
    const lines = [[text.no, text.sub, text.quality, text.volume, "MP"].map(cell).join(";"),
      ...inYear(year).map((i, n) => {
        const score = data.subs[i].years[year];
        return [n + 1, ...[data.subs[i].label, score[0], score[1], mp(score)].map(cell)].join(";");
      })];
    const link = element("a"), url = URL.createObjectURL(new Blob(["\uFEFF" + lines.join("\r\n")], {type: "text/csv;charset=utf-8"}));
    link.href = url;
    link.download = year + "-" + state.field.toLocaleLowerCase("tr").replace(/[^\p{L}\d]+/gu, "-") + ".csv";
    link.click();
    URL.revokeObjectURL(url);
  }

  function render() {
    $("field").value = state.field;
    const subs = inField().filter(i => state.years.some(y => data.subs[i].years[y])).sort(byLabel);
    if (state.sub !== null && !subs.includes(state.sub)) state.sub = null;
    $("subfield").replaceChildren(new Option(text.choose_sub, ""), ...subs.map(i => new Option(data.subs[i].label, i)));
    $("subfield").value = state.sub === null ? "" : String(state.sub);
    for (const button of document.querySelectorAll("[data-scale]")) button.setAttribute("aria-pressed", String(button.dataset.scale === state.scale));
    for (const button of document.querySelectorAll("[data-show-year]")) button.setAttribute("aria-pressed", String(state.years.includes(Number(button.dataset.showYear))));
    $("guides").checked = state.guides;
    drawAcross();
    for (const year of YEARS) {
      const count = inYear(year).length;
      $("chart-" + year).hidden = !state.years.includes(year);
      $("body-" + year).hidden = !count;
      $("empty-" + year).hidden = Boolean(count);
      $("empty-" + year).textContent = fill(text.no_field, {f: state.field, y: year});
      $("about-" + year).textContent = text["point" + year] + (inYear(OTHER[year]).length ? " " + fill(text.behind, {y: OTHER[year]}) : "")
        + (year === 2026 ? " " + text.caution : "");
      $("figure-" + year).setAttribute("aria-label", fill(text.chart_label, {f: state.field, y: year}));
      drawTable(year); drawDetail(year); drawChart(year);
    }
    drawFootnote();
    if ($("all-years")) {
      const query = new URLSearchParams({field: state.field});
      if (state.sub !== null) query.set("sub", data.subs[state.sub].label);
      $("all-years").href = "/services?" + query;
    }
    writeUrl();
  }

  $("field").append(...fields.map(f => new Option(f, f)));
  function only() {
    // A field with a single subfield has nothing to choose.
    const subs = inField();
    if (subs.length === 1) state.sub = subs[0];
  }
  $("field").addEventListener("change", event => {
    state.field = event.target.value; state.sub = null; only();
    $("field-notice").hidden = true;
    render();
  });
  $("subfield").addEventListener("change", event => { select(event.target.value === "" ? null : Number(event.target.value)); });
  $("guides").addEventListener("change", event => { state.guides = event.target.checked; render(); });
  for (const button of document.querySelectorAll("[data-scale]")) button.addEventListener("click", () => { state.scale = button.dataset.scale; render(); });
  for (const button of document.querySelectorAll("[data-show-year]")) button.addEventListener("click", () => {
    const year = Number(button.dataset.showYear), next = YEARS.filter(y => (y === year) !== state.years.includes(y));
    $("years-note").textContent = next.length ? "" : text.last_year;
    if (next.length) state.years = next;
    render();
  });
  for (const button of document.querySelectorAll("[data-column]")) button.addEventListener("click", () => {
    const column = button.dataset.column;
    state.columnDesc = column === state.column ? !state.columnDesc : column !== "label";
    state.column = column;
    render();
  });
  for (const button of document.querySelectorAll("[data-csv]")) button.addEventListener("click", () => csv(Number(button.dataset.csv)));

  readUrl();
  if (state.sub === null) only();
  render();
  let narrow = window.innerWidth < 700;
  window.addEventListener("resize", () => {
    if (narrow !== (window.innerWidth < 700)) { narrow = !narrow; YEARS.forEach(drawChart); }
  });
  (function wait() {
    for (const doc of (window.Bokeh ? Bokeh.documents : [])) for (const year of YEARS) {
      if (!documents[year] && doc.get_model_by_name("plot-" + year)) documents[year] = doc;
    }
    if (YEARS.some(y => !documents[y])) return setTimeout(wait, 50);
    YEARS.forEach(drawChart);
  })();
})();

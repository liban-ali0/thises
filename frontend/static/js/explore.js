/* Selection logic for /explore. Data and texts come from the JSON blocks in explore.html. */
(function () {
  "use strict";
  const {data, text, YEARS, bySub, byUni, uniIndex, fields, $, number, fill, fold,
         element, table, placeText, findUniversity, fillUniversityNames} = window.Competence;
  const subIndex = new Map(data.subs.map((s, i) => [s.field + "|" + s.label, i]));

  const state = {view: "sub", years: [2021, 2023], field: "", sub: null, uni: null, scale: "fit"};

  function readUrl() {
    const query = new URLSearchParams(location.search);
    const years = (query.get("years") || "").split(",").map(Number).filter(y => YEARS.includes(y));
    if (years.length) state.years = YEARS.filter(y => years.includes(y));
    if (query.get("view") === "uni") state.view = "uni";
    if (query.get("scale") === "full") state.scale = "full";
    if (fields.includes(query.get("field"))) state.field = query.get("field");
    const sub = subIndex.get(query.get("sub"));
    if (sub !== undefined) state.sub = sub;
    const uni = uniIndex.get(fold(query.get("uni") || ""));
    if (uni !== undefined) state.uni = uni;
  }

  function writeUrl() {
    const query = new URLSearchParams();
    if (state.view === "uni") query.set("view", "uni");
    query.set("years", state.years.join(","));
    if (state.scale === "full") query.set("scale", "full");
    if (state.field) query.set("field", state.field);
    if (state.sub !== null) query.set("sub", data.subs[state.sub].field + "|" + data.subs[state.sub].label);
    if (state.uni !== null) query.set("uni", data.unis[state.uni]);
    history.replaceState(null, "", "?" + query);
  }

  function link(label, action) {
    const button = element("button", label, "link");
    button.type = "button";
    button.addEventListener("click", action);
    return button;
  }

  // ---- Graphs -----------------------------------------------------------
  let models = null;
  const model = name => models.get_model_by_name(name);
  const emptyColumns = () => ({x: [], y: [], label: [], info: [], place: [], id: [], alpha: [], size: [], line: []});

  function setPoints(name, points) {
    const columns = emptyColumns();
    // Draw highlighted points last so they stay on top.
    points.sort((a, b) => a.alpha - b.alpha);
    for (const point of points) for (const key in columns) columns[key].push(point[key]);
    const source = model("src-" + name);
    source.selected.indices = [];
    source.data = columns;
  }

  function setScale(name, points) {
    const plot = model(name);
    const apply = (range, values, max) => {
      let start = 0, end = max;
      if (state.scale === "fit" && values.length) {
        const low = Math.min(...values), high = Math.max(...values), pad = Math.max((high - low) * .08, 1);
        start = Math.max(0, low - pad); end = Math.min(max, high + pad);
      }
      // The reset tool returns to these values too.
      range.setv({start, end, reset_start: start, reset_end: end});
    };
    apply(plot.x_range, points.map(p => p.x), 62);
    apply(plot.y_range, points.map(p => p.y), 42);
  }

  const visibleSubs = () => data.subs.map((s, i) => i).filter(i => !state.field || data.subs[i].field === state.field);

  function drawSubfields() {
    const visible = visibleSubs(), shown = [];
    for (const year of YEARS) {
      const on = state.years.includes(year), points = [];
      const legend = model("legend-" + year);
      if (legend) legend.visible = on;
      if (on) {
        const placed = new Map();
        if (state.uni !== null) for (const e of byUni[year].get(state.uni) || []) placed.set(e.sub, e);
        const labelled = visible.filter(i => placed.has(i) && placed.get(i).place);
        for (const i of visible) {
          const sub = data.subs[i], score = sub.years[year];
          if (!score) continue;
          const entry = placed.get(i), chosen = i === state.sub;
          const dim = state.uni !== null ? !entry : state.sub !== null && !chosen;
          // Many labels would overlap, so then only the top three places are written on the graph.
          const showPlace = entry && entry.place && (labelled.length <= 25 || entry.place <= 3 || chosen);
          points.push({
            x: score[0], y: score[1], label: sub.label, id: i,
            info: year + (state.uni !== null ? " · " + text.place + ": " + placeText(year, entry) : " · " + sub.field),
            place: showPlace ? String(entry.place) : "",
            alpha: chosen ? 1 : dim ? .15 : .75, size: chosen ? 16 : entry ? 12 : 9,
            line: chosen ? "#111827" : "#ffffff"
          });
        }
      }
      setPoints(String(year), points);
      // The legend copies one point's style. The last point is never a faded one if any is highlighted.
      if (legend && points.length) legend.index = points.length - 1;
      shown.push(...points);
    }
    setScale("plot-sub", shown);
    // Join the same subfield across years once the view is narrow enough to read.
    const xs = [], ys = [];
    for (const i of state.field ? visible : state.sub !== null ? [state.sub] : []) {
      const scores = state.years.map(y => data.subs[i].years[y]).filter(Boolean);
      if (scores.length > 1) { xs.push(scores.map(s => s[0])); ys.push(scores.map(s => s[1])); }
    }
    model("src-links").data = {xs, ys};
  }

  function drawUniversities() {
    const sub = data.subs[state.sub], median = sub.years[2026];
    const points = (bySub[2026].get(state.sub) || []).map(e => {
      const chosen = e.uni === state.uni;
      return {
        x: e.q, y: e.v, label: data.unis[e.uni], id: e.uni,
        info: text.place + ": " + placeText(2026, e),
        place: chosen || e.place <= 3 ? String(e.place) : "",
        alpha: chosen ? 1 : state.uni !== null ? .35 : .75, size: chosen ? 17 : 10,
        line: chosen ? "#111827" : "#ffffff"
      };
    });
    setPoints("uni", points);
    setScale("plot-uni", points);
    model("median-q").location = median[0];
    model("median-v").location = median[1];
    model("plot-uni").title.text = fill(text.uni_title, {s: sub.label});
  }

  // ---- Side panel -------------------------------------------------------
  function subfieldPanel(panel) {
    const sub = data.subs[state.sub];
    const years = state.view === "uni" ? [2026] : state.years;
    panel.append(element("h2", sub.label), element("p", sub.field, "muted"));
    if (state.view === "uni") panel.append(link("← " + text.open_sub, () => { state.view = "sub"; render(); }));
    else if (sub.years[2026]) panel.append(link(text.open_uni + " (2026) →", () => { state.view = "uni"; render(); }));
    let any = false;
    for (const year of years) {
      const score = sub.years[year];
      if (!score) continue;
      any = true;
      panel.append(element("h3", String(year), "year-" + year));
      panel.append(element("p", text.quality + " " + number(score[0]) + " · " + text.volume + " " + number(score[1])));
      const list = bySub[year].get(state.sub) || [];
      if (!list.length) { panel.append(element("p", text.no_list, "muted")); continue; }
      const headers = year === 2021 ? [text.place, text.university, text.band]
        : year === 2023 ? [text.university]
        : [text.place, text.university, text.quality, text.volume, text.score];
      panel.append(table(headers, list.map(e => {
        const name = link(data.unis[e.uni], () => { state.uni = e.uni; render(); });
        return {selected: e.uni === state.uni,
          cells: year === 2021 ? [e.place, name, e.band]
            : year === 2023 ? [name]
            : [e.place, name, number(e.q), number(e.v), number(e.q + e.v)]};
      })));
      panel.append(element("p", text["note" + String(year).slice(2)], "muted"));
    }
    if (!any) panel.append(element("p", text.none));
  }

  function universityPanel(panel) {
    const years = state.view === "uni" ? [2026] : state.years, visible = new Set(visibleSubs());
    panel.append(element("h2", data.unis[state.uni]));
    if (state.field) panel.append(element("p", state.field, "muted"));
    const maps = years.map(year => new Map((byUni[year].get(state.uni) || [])
      .filter(e => visible.has(e.sub)).map(e => [e.sub, e])));
    const summary = element("ul", undefined, "summary");
    years.forEach((year, i) => summary.append(element("li", fill(text["summary" + String(year).slice(2)], {
      n: maps[i].size, f: [...maps[i].values()].filter(e => e.place === 1).length}))));
    panel.append(summary);
    const compare = element("a", text.compare_link + " →");
    compare.href = "/rankings?" + new URLSearchParams({tab: "compare", a: data.unis[state.uni]});
    panel.append(compare);
    const subs = [...new Set(maps.flatMap(m => [...m.keys()]))];
    const best = i => Math.min(...maps.map(m => (m.get(i) || {}).place || 9999));
    subs.sort((a, b) => best(a) - best(b) || data.subs[a].label.localeCompare(data.subs[b].label, "tr"));
    if (subs.length) {
      panel.append(table([text.subfield, ...years.map(String)], subs.map(i => ({
        selected: i === state.sub,
        cells: [link(data.subs[i].label, () => {
          state.sub = i;
          if (state.view === "uni" && !data.subs[i].years[2026]) state.view = "sub";
          render();
        }), ...years.map((year, k) => placeText(year, maps[k].get(i)))]
      }))));
    }
    for (const year of years) panel.append(element("p", text["note" + String(year).slice(2)], "muted"));
    if (years.includes(2021) && years.includes(2026)) panel.append(element("p", text.compare, "muted"));
  }

  function drawPanel() {
    const panel = $("explore-panel");
    panel.replaceChildren();
    if (state.uni !== null) universityPanel(panel);
    if (state.sub !== null) subfieldPanel(panel);
    if (state.uni === null && state.sub === null) panel.append(element("p", text.start, "muted"));
    panel.scrollTop = 0;
  }

  // ---- Controls ---------------------------------------------------------
  function options(select, first, items) {
    select.replaceChildren();
    if (first !== null) select.append(new Option(first, ""));
    for (const [label, value] of items) select.append(new Option(label, value));
  }

  function drawControls() {
    const uniView = state.view === "uni";
    for (const button of document.querySelectorAll("[data-view]")) {
      button.setAttribute("aria-pressed", String(button.dataset.view === state.view));
    }
    for (const button of document.querySelectorAll("[data-scale]")) {
      button.setAttribute("aria-pressed", String(button.dataset.scale === state.scale));
    }
    for (const button of document.querySelectorAll("[data-year]")) {
      const year = Number(button.dataset.year);
      button.disabled = uniView;
      button.setAttribute("aria-pressed", String(uniView ? year === 2026 : state.years.includes(year)));
    }
    $("years-hint").textContent = uniView ? text.uni_only : text.years_hint;
    $("explore-field").value = state.field;
    const items = visibleSubs().filter(i => uniView ? data.subs[i].years[2026] : state.years.some(y => data.subs[i].years[y]))
      .sort((a, b) => data.subs[a].label.localeCompare(data.subs[b].label, "tr")).map(i => [data.subs[i].label, i]);
    options($("explore-sub"), uniView ? null : text.any_subfield, items);
    $("explore-sub").value = state.sub === null ? "" : String(state.sub);
    $("explore-uni").value = state.uni === null ? "" : data.unis[state.uni];
    $("explore-error").textContent = "";
    $("graph-sub").hidden = uniView;
    $("graph-uni").hidden = !uniView;
    $("explore-caption").textContent = uniView ? text.medians : text.reference;
  }

  function render() {
    // Drop a subfield that the current filters no longer show.
    if (state.sub !== null) {
      const sub = data.subs[state.sub];
      const shown = state.view === "uni" ? sub.years[2026] : state.years.some(y => sub.years[y]);
      if (!shown || (state.field && sub.field !== state.field)) state.sub = null;
    }
    if (state.view === "uni" && state.sub === null) {
      state.sub = visibleSubs().filter(i => data.subs[i].years[2026])
        .sort((a, b) => data.subs[a].label.localeCompare(data.subs[b].label, "tr"))[0] ?? null;
      if (state.sub === null) state.view = "sub";
    }
    drawControls();
    drawPanel();
    writeUrl();
    if (models) state.view === "uni" ? drawUniversities() : drawSubfields();
  }

  window.explorePick = function (source, id) {
    if (source === "uni") state.uni = id; else state.sub = id;
    // Let Bokeh finish its own selection update before the sources are replaced.
    setTimeout(render, 0);
  };

  for (const button of document.querySelectorAll("[data-view]")) {
    button.addEventListener("click", () => { state.view = button.dataset.view; render(); });
  }
  for (const button of document.querySelectorAll("[data-scale]")) {
    button.addEventListener("click", () => { state.scale = button.dataset.scale; render(); });
  }
  for (const button of document.querySelectorAll("[data-year]")) {
    button.addEventListener("click", () => {
      const year = Number(button.dataset.year);
      const next = YEARS.filter(y => (y === year) !== state.years.includes(y));
      if (next.length) state.years = next;  // At least one year stays on.
      render();
    });
  }
  $("explore-field").addEventListener("change", event => { state.field = event.target.value; render(); });
  $("explore-sub").addEventListener("change", event => {
    state.sub = event.target.value === "" ? null : Number(event.target.value); render();
  });
  $("explore-uni").addEventListener("change", event => {
    if (!event.target.value.trim()) { state.uni = null; return render(); }
    const index = findUniversity(event.target.value);
    if (index === undefined) { $("explore-error").textContent = text.unknown; return; }
    state.uni = index; render();
  });
  $("explore-clear").addEventListener("click", () => {
    state.sub = state.uni = null; state.field = ""; state.view = "sub"; render();
  });

  options($("explore-field"), text.all, fields.map(f => [f, f]));
  fillUniversityNames();
  readUrl();
  render();

  (function waitForBokeh() {
    const ready = window.Bokeh && Bokeh.documents.find(d => d.get_model_by_name("src-links"));
    if (!ready) return setTimeout(waitForBokeh, 50);
    models = ready;
    render();
  })();
})();

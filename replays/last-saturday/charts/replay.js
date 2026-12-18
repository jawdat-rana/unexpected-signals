// The last shopping Saturday before Christmas, seen from the parking garages,
// next to the other December Saturdays. Every dot is a garage that sends live
// counts to RDW's open parking data; its colour shows how full it is, every
// 10 minutes, and full garages glow orange. The bars rank the biggest cities.
// Below, every Saturday is drawn on the same clock, with an ordinary weekday
// for scale, so you can see whether the last one beat Black Friday weekend.
//
// The runtime redraws on resize and theme change, so playback state lives on
// the chart element and survives a redraw.

import land from "./netherlands.js";
import { garages, cities, saturdays, weekday } from "./meta.js";

const SPEEDS = [
  { label: "1 Saturday = 20 s", ms: 200 },
  { label: "1 Saturday = 8 s", ms: 80 },
];
const FULL = 97; // % taken at which a garage counts as full
// A city's figure is shown only when garages with this share of its spaces report.
const MIN_COVER = 0.75;
const LABEL_AT = { Almere: [14, 4, "start"], Amsterdam: [-14, 4, "end"], Deventer: [12, 4, "start"],
  Apeldoorn: [-12, 4, "end"], Delft: [-12, 4, "end"], Rotterdam: [-14, 8, "end"],
  Utrecht: [0, 22, "middle"], Arnhem: [12, 0, "start"], Nijmegen: [12, 8, "start"],
  Roosendaal: [-10, 4, "end"], Tilburg: [0, -12, "middle"], Leeuwarden: [0, -14, "middle"] };
const PHONE_LABELS = new Set(["Amsterdam", "Utrecht", "Rotterdam", "Leeuwarden", "Arnhem", "Tilburg"]);

const when = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Amsterdam", weekday: "long",
  day: "numeric", month: "long" });
const clockFmt = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Amsterdam", hour: "2-digit",
  minute: "2-digit", hourCycle: "h23" });
const dayKey = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Amsterdam" });
const pct = (v) => (v === null || Number.isNaN(v) ? "–" : `${Math.round(v)}%`);
// Minutes after midnight, Amsterdam time.
const minuteOf = (t) => {
  const [h, m] = clockFmt.format(t).split(":").map(Number);
  return h * 60 + m;
};

export default function draw({ data, width, d3, theme, table, el, tooltip }) {
  const S = theme.stage;
  const narrow = width < 640;
  const state = (el._saturday ??= { day: saturdays.length - 1, i: 0, playing: false, speed: 0, timer: null });
  clearInterval(state.timer);
  state.timer = null;
  state.day = Math.min(state.day, saturdays.length - 1);

  const value = (row, g) => {
    const v = row[g.key];
    return v === null || v === undefined || v === "" ? null : +v;
  };
  const share = (set, row) => {
    let taken = 0;
    let have = 0;
    let all = 0;
    for (const g of set) {
      all += g.spaces;
      const v = value(row, g);
      if (v === null) continue;
      taken += (v / 100) * g.spaces;
      have += g.spaces;
    }
    return have && have / all >= MIN_COVER ? (taken / have) * 100 : null;
  };
  const byCity = d3.group(garages, (g) => g.city);

  // Each Saturday's rows, with the country's figure and the number of full garages.
  const days = saturdays.map((s) => {
    const rows = data.filter((d) => dayKey.format(d.t) === s.day);
    return {
      ...s,
      rows,
      national: rows.map((row) => share(garages, row)),
      full: rows.map((row) => garages.filter((g) => value(row, g) >= FULL).length),
    };
  });
  const current = () => days[state.day];

  const colour = d3.scaleLinear().domain([0, 50, 80, FULL - 0.01, FULL])
    .range([S.mid, S.low, S.high, S.peak, S.alert]).interpolate(d3.interpolateRgb).clamp(true);
  const r = d3.scaleSqrt().domain([0, d3.max(garages, (g) => g.spaces)]).range([0, narrow ? 9 : 13]);

  const root = document.createElement("div");
  root.style.cssText = `display:grid;gap:10px;font-family:var(--sans);color:${S.ink}`;

  // --- Controls -------------------------------------------------------------
  const button = (label, title = "") => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = label;
    if (title) b.title = title;
    b.style.cssText = `font:inherit;font-size:13px;padding:6px 10px;border-radius:4px;cursor:pointer;
      border:1px solid ${S.grid};background:${S.panel};color:${S.ink}`;
    return b;
  };
  const controls = document.createElement("div");
  controls.style.cssText = "display:flex;flex-wrap:wrap;gap:6px;align-items:center";
  const play = button("▶ Play");
  play.style.cssText += ";font-weight:600;min-width:84px";
  const speed = button(SPEEDS[state.speed].label, "Playback speed");
  controls.append(play, speed);
  const picker = document.createElement("div");
  picker.style.cssText = "display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12px";
  picker.innerHTML = `<span style="color:${S.muted}">Saturday</span>`;
  const dayButtons = days.map((d, k) => {
    const b = button(d.label);
    b.style.fontSize = "12px";
    b.setAttribute("aria-pressed", "false");
    b.addEventListener("click", () => {
      state.day = k;
      state.i = Math.min(state.i, days[k].rows.length - 1);
      update();
      start();
    });
    picker.append(b);
    return b;
  });

  // --- Clock and readout ------------------------------------------------------
  const head = document.createElement("div");
  head.style.cssText = "display:flex;flex-wrap:wrap;gap:6px 24px;align-items:baseline";
  const clock = document.createElement("div");
  clock.style.cssText = `font-size:${narrow ? 26 : 34}px;font-weight:600;font-variant-numeric:tabular-nums`;
  const dayLabel = document.createElement("div");
  dayLabel.style.cssText = `font-size:14px;color:${S.muted}`;
  const readout = document.createElement("div");
  readout.style.cssText = `font-size:13px;color:${S.muted};font-variant-numeric:tabular-nums;flex-basis:100%`;
  head.append(clock, dayLabel, readout);

  // --- Map and city bars ---------------------------------------------------------
  const inner = width - 24;
  const barsWidth = narrow ? inner : Math.min(300, Math.round(inner * 0.32));
  const mapWidth = narrow ? inner : inner - barsWidth - 16;
  const mapHeight = Math.round(narrow ? mapWidth : Math.min(600, mapWidth * 0.95));
  const stageRow = document.createElement("div");
  stageRow.style.cssText = "display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start";

  const projection = d3.geoMercator().fitExtent([[10, 10], [mapWidth - 10, mapHeight - 10]], land);
  const path = d3.geoPath(projection);
  const svg = d3.create("svg").attr("viewBox", `0 0 ${mapWidth} ${mapHeight}`)
    .attr("width", mapWidth).attr("height", mapHeight)
    .attr("role", "img").attr("aria-label", "Map of parking garages in the Netherlands, coloured by how full they are")
    .style("background", S.bg).style("border-radius", "4px");
  const glow = svg.append("defs").append("filter").attr("id", "saturday-glow")
    .attr("x", "-100%").attr("y", "-100%").attr("width", "300%").attr("height", "300%");
  glow.append("feGaussianBlur").attr("stdDeviation", 3).attr("result", "b");
  const merge = glow.append("feMerge");
  merge.append("feMergeNode").attr("in", "b");
  merge.append("feMergeNode").attr("in", "SourceGraphic");
  svg.append("g").selectAll("path").data(land.features).join("path")
    .attr("d", path)
    .attr("fill", (d) => (d.properties.kind === "land" ? S.land : S.bg))
    .attr("stroke", S.coast).attr("stroke-width", 0.8);

  const nodes = garages.map((g) => {
    const [x, y] = projection([g.lon, g.lat]);
    return { g, x, y, x0: x, y0: y };
  });
  d3.forceSimulation(nodes)
    .force("x", d3.forceX((d) => d.x0).strength(0.4))
    .force("y", d3.forceY((d) => d.y0).strength(0.4))
    .force("collide", d3.forceCollide((d) => r(d.g.spaces) + 0.8))
    .stop().tick(120);
  const dots = svg.append("g").selectAll("circle").data(nodes).join("circle")
    .attr("cx", (d) => d.x).attr("cy", (d) => d.y)
    .attr("r", (d) => Math.max(2, r(d.g.spaces)))
    .attr("stroke", S.bg).attr("stroke-width", 0.6);
  dots.on("pointermove", (event, d) => tooltip.show(event,
    `<b>${tooltip.esc(d.g.name)}</b>, ${tooltip.esc(d.g.city)}<br>${d.g.spaces.toLocaleString("en-GB")} spaces · ${pct(value(current().rows[state.i], d.g))} full`))
    .on("pointerleave", () => tooltip.hide());

  const cityLabels = svg.append("g").attr("font-size", 11).attr("pointer-events", "none")
    .selectAll("text").data(cities.filter((c) => !narrow || PHONE_LABELS.has(c)).map((c) => {
      const set = nodes.filter((d) => d.g.city === c);
      const [dx, dy, anchor] = LABEL_AT[c] ?? [0, -12, "middle"];
      const x0 = dx > 0 ? d3.max(set, (d) => d.x) : dx < 0 ? d3.min(set, (d) => d.x) : d3.mean(set, (d) => d.x);
      return { c, x: x0 + dx, y: d3.mean(set, (d) => d.y) + dy, anchor };
    })).join("text")
    .attr("x", (d) => d.x).attr("y", (d) => d.y).attr("text-anchor", (d) => d.anchor)
    .attr("fill", S.muted).attr("paint-order", "stroke").attr("stroke", S.bg).attr("stroke-width", 3)
    .text((d) => d.c);

  const rowH = 24;
  const barsHeight = cities.length * rowH + 22;
  const labelW = 86;
  const bx = d3.scaleLinear().domain([0, 100]).range([labelW, barsWidth - 36]);
  const bars = d3.create("svg").attr("viewBox", `0 0 ${barsWidth} ${barsHeight}`)
    .attr("width", barsWidth).attr("height", barsHeight);
  bars.append("text").attr("x", 0).attr("y", 12).attr("font-size", 12).attr("fill", S.muted)
    .text("Spaces taken, biggest cities");
  const ranked = bars.append("g").attr("transform", "translate(0,22)");
  for (const v of [50, 100]) {
    ranked.append("line").attr("x1", bx(v)).attr("x2", bx(v)).attr("y1", 0)
      .attr("y2", cities.length * rowH).attr("stroke", S.grid);
  }
  const rows = ranked.selectAll("g.row").data(cities).join("g").attr("class", "row");
  rows.append("text").attr("x", labelW - 6).attr("y", rowH / 2 + 4).attr("text-anchor", "end")
    .attr("font-size", 12).attr("fill", S.ink).text((c) => c);
  rows.append("rect").attr("x", bx(0)).attr("y", 4).attr("height", rowH - 8)
    .attr("width", bx(100) - bx(0)).attr("fill", S.panel);
  const fills = rows.append("rect").attr("x", bx(0)).attr("y", 4).attr("height", rowH - 8).attr("rx", 2);
  const values = rows.append("text").attr("y", rowH / 2 + 4).attr("font-size", 12)
    .attr("font-variant-numeric", "tabular-nums").attr("fill", S.ink);

  const barsBox = document.createElement("div");
  barsBox.style.cssText = `width:${barsWidth}px`;
  const legend = document.createElement("div");
  legend.style.cssText = `display:grid;gap:6px;font-size:12px;color:${S.muted};margin-top:12px`;
  const stops = [0, 50, 80, 96];
  const gradient = `linear-gradient(90deg, ${stops.map((v, i) =>
    `${colour(v)} ${(i / (stops.length - 1)) * 100}%`).join(",")})`;
  legend.innerHTML = `<span>Share of a garage's spaces taken</span>
    <span style="display:inline-flex;align-items:center;gap:6px">0%
      <span style="display:inline-block;width:120px;height:8px;border-radius:4px;background:${gradient}"></span>
      <span style="display:inline-flex;align-items:center;gap:4px"><span style="display:inline-block;
        width:9px;height:9px;border-radius:50%;background:${S.alert}"></span>full</span></span>
    <span>Dot size: number of spaces</span>`;
  barsBox.append(bars.node(), legend);
  stageRow.append(svg.node(), barsBox);

  // --- Every Saturday on one clock, with a playhead you can drag -------------------
  const tlHeight = narrow ? 170 : 190;
  const margin = { top: 22, right: narrow ? 8 : 110, bottom: 22, left: 30 };
  const tlWidth = inner;
  const x = d3.scaleLinear().domain([7 * 60, 24 * 60 - 10]).range([margin.left, tlWidth - margin.right]);
  const y = d3.scaleLinear().domain([0, 100]).range([tlHeight - margin.bottom, margin.top]);
  const tl = d3.create("svg").attr("viewBox", `0 0 ${tlWidth} ${tlHeight}`).attr("width", tlWidth)
    .attr("height", tlHeight).style("cursor", "pointer").style("touch-action", "none")
    .attr("role", "slider").attr("aria-label", "Time of day").attr("tabindex", 0);
  tl.append("text").attr("x", margin.left).attr("y", 12).attr("font-size", 11).attr("fill", S.muted)
    .text(narrow ? "Spaces taken, all garages, by time of day" : "All garages in the replay: share of spaces taken, by time of day");
  tl.append("g").attr("transform", `translate(0,${tlHeight - margin.bottom})`)
    .call(d3.axisBottom(x).tickValues(d3.range(8 * 60, 24 * 60, narrow ? 240 : 120))
      .tickFormat((m) => `${String(m / 60).padStart(2, "0")}:00`).tickSizeOuter(0))
    .call((g) => g.select(".domain").attr("stroke", S.grid))
    .call((g) => g.selectAll("line").attr("stroke", S.grid))
    .call((g) => g.selectAll("text").attr("fill", S.muted));
  tl.append("g").attr("transform", `translate(${margin.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 25, 50, 75, 100]).tickFormat((v) => `${v}%`).tickSize(-(tlWidth - margin.left - margin.right)))
    .call((g) => g.select(".domain").remove())
    .call((g) => g.selectAll("line").attr("stroke", S.grid).attr("stroke-opacity", 0.5))
    .call((g) => g.selectAll("text").attr("fill", S.muted));

  const line = d3.line().defined((d) => d[1] !== null).x((d) => x(d[0])).y((d) => y(d[1]));
  const weekdayPoints = Object.entries(weekday).map(([m, v]) => [+m, v]);
  tl.append("path").attr("fill", "none").attr("stroke", S.muted).attr("stroke-width", 1.2)
    .attr("stroke-dasharray", "3 3").attr("d", line(weekdayPoints));
  const peakWeekday = d3.max(weekdayPoints, (d) => d[1]);
  if (!narrow) {
    tl.append("text").attr("x", tlWidth - margin.right + 8).attr("y", tlHeight - margin.bottom - 4)
      .attr("font-size", 11).attr("fill", S.muted).text(`weekday: ${pct(peakWeekday)}`);
  }

  const points = (d) => d.rows.map((row, i) => [minuteOf(row.t), d.national[i]]);
  const others = tl.append("g").selectAll("path").data(days).join("path").attr("fill", "none")
    .attr("stroke-width", 1.3).attr("d", (d) => line(points(d)));
  const trail = tl.append("path").attr("fill", "none").attr("stroke", S.peak).attr("stroke-width", 2.5);
  const dot = tl.append("circle").attr("r", 4).attr("fill", S.peak).attr("stroke", S.bg);
  // Each Saturday's peak, named at the right edge on wide screens.
  const ends = tl.append("g").attr("font-size", 11).selectAll("text").data(narrow ? [] : days).join("text")
    .attr("x", tlWidth - margin.right + 8);
  const playhead = tl.append("line").attr("y1", margin.top - 2).attr("y2", tlHeight - margin.bottom)
    .attr("stroke", S.ink).attr("stroke-width", 1).attr("stroke-opacity", 0.6);

  const scrub = (event) => {
    const [px] = d3.pointer(event, tl.node());
    const m = x.invert(px);
    const mins = current().rows.map((row) => minuteOf(row.t));
    state.i = Math.max(0, Math.min(mins.length - 1, d3.bisector((v) => v).center(mins, m)));
    update();
  };
  tl.on("pointerdown", (event) => {
    stop();
    scrub(event);
    tl.node().setPointerCapture(event.pointerId);
    tl.on("pointermove", scrub);
  }).on("pointerup pointercancel", () => tl.on("pointermove", null));
  tl.on("keydown", (event) => {
    const n = current().rows.length;
    const step = event.shiftKey ? 6 : 1;
    if (event.key === "ArrowRight") state.i = Math.min(n - 1, state.i + step);
    else if (event.key === "ArrowLeft") state.i = Math.max(0, state.i - step);
    else if (event.key === " ") return (event.preventDefault(), state.playing ? stop() : start());
    else return;
    event.preventDefault();
    update();
  });

  // --- Playback -------------------------------------------------------------------
  function update() {
    const d = current();
    const i = Math.min(state.i, d.rows.length - 1);
    state.i = i;
    const row = d.rows[i];
    const t = row.t;
    clock.textContent = clockFmt.format(t);
    dayLabel.textContent = when.format(t);
    dayButtons.forEach((b, k) => {
      b.setAttribute("aria-pressed", String(k === state.day));
      b.style.borderColor = k === state.day ? S.peak : S.grid;
      b.style.fontWeight = k === state.day ? "600" : "400";
    });
    dots.attr("fill", (n) => {
      const v = value(row, n.g);
      return v === null ? S.grid : colour(v);
    }).attr("filter", (n) => (value(row, n.g) >= FULL ? "url(#saturday-glow)" : null));

    const now = new Map(cities.map((c) => [c, share(byCity.get(c), row)]));
    const order = cities.slice().sort((a, b) => (now.get(b) ?? -1) - (now.get(a) ?? -1));
    rows.transition().duration(state.playing ? SPEEDS[state.speed].ms : 250).ease(d3.easeLinear)
      .attr("transform", (c) => `translate(0,${order.indexOf(c) * rowH})`);
    fills.attr("width", (c) => (now.get(c) === null ? 0 : bx(now.get(c)) - bx(0)))
      .attr("fill", (c) => (now.get(c) === null ? S.grid : colour(now.get(c))));
    values.attr("x", (c) => bx(now.get(c) ?? 0) + 4).text((c) => pct(now.get(c)));
    cityLabels.attr("fill", (l) => (order.indexOf(l.c) < 3 && now.get(l.c) !== null ? S.ink : S.muted));

    readout.innerHTML = `All garages <b style="color:${S.ink}">${pct(d.national[i])}</b> full ·
      <b style="color:${S.alert}">${d.full[i]}</b> of ${garages.length} garages full ·
      fullest city <b style="color:${S.ink}">${order[0]}</b>`;

    // The chosen Saturday draws itself up to the playhead; the others stay faint.
    others.attr("stroke", (o) => (o === d ? S.grid : S.low)).attr("stroke-opacity", (o) => (o === d ? 0.8 : 0.9));
    const pts = points(d).slice(0, i + 1);
    trail.attr("d", line(pts));
    const m = minuteOf(t);
    dot.attr("cx", x(m)).attr("cy", y(d.national[i] ?? 0)).attr("opacity", d.national[i] === null ? 0 : 1);
    playhead.attr("x1", x(m)).attr("x2", x(m));
    const peaks = days.map((o) => d3.max(o.national) ?? 0);
    // Space the labels so close peaks don't overlap.
    const order2 = d3.range(days.length).sort((a, b) => peaks[b] - peaks[a]);
    const ys = [];
    for (const k of order2) {
      let yy = y(peaks[k]) + 4;
      for (const prev of ys) if (Math.abs(prev - yy) < 13) yy = prev + 13;
      ys[k] = yy;
    }
    ends.attr("y", (_, k) => ys[k]).attr("fill", (o) => (o === d ? S.peak : S.muted))
      .attr("font-weight", (o) => (o === d ? 600 : 400))
      .text((o, k) => `${o.label.split(",")[0]}: ${pct(peaks[k])}`);
    tl.attr("aria-valuetext", `${dayLabel.textContent} ${clock.textContent}`);
  }
  function start() {
    if (state.i >= current().rows.length - 1) state.i = 0;
    state.playing = true;
    play.textContent = "❚❚ Pause";
    clearInterval(state.timer);
    state.timer = setInterval(() => {
      if (!el.isConnected) return stop();
      state.i += 1;
      if (state.i >= current().rows.length - 1) {
        state.i = current().rows.length - 1;
        stop();
      }
      update();
    }, SPEEDS[state.speed].ms);
  }
  function stop() {
    state.playing = false;
    play.textContent = "▶ Play";
    clearInterval(state.timer);
    state.timer = null;
  }
  play.addEventListener("click", () => (state.playing ? stop() : start()));
  speed.addEventListener("click", () => {
    state.speed = (state.speed + 1) % SPEEDS.length;
    speed.textContent = SPEEDS[state.speed].label;
    if (state.playing) start();
  });

  root.append(controls, picker, head, stageRow, tl.node());
  if (!state.started) {
    state.started = true;
    // Open at 14:30 on the chosen Saturday, near the busiest moment of the day.
    const k = current().rows.findIndex((row) => minuteOf(row.t) >= 14 * 60 + 30);
    state.i = Math.max(0, k);
  }
  update();
  if (state.playing) start();

  // The numbers behind the chart: each Saturday's busiest moment.
  const summary = days.map((d) => {
    const top = d3.maxIndex(d.national);
    const most = d3.maxIndex(d.full);
    return { day: d.label, peak: Math.round(d.national[top]), at: clockFmt.format(d.rows[top].t),
      full: d.full[most], fullAt: clockFmt.format(d.rows[most].t) };
  });
  return [root, table(summary, [
    { key: "day", label: "Saturday" },
    { key: "peak", label: "Fullest (%)" },
    { key: "at", label: "At" },
    { key: "full", label: "Most garages full at once" },
    { key: "fullAt", label: "At" },
  ])];
}

// The shopping rush, seen from the parking garages. Every dot is a garage that
// sends live counts to RDW's open parking data; its colour shows how full it
// is, every 10 minutes. Garages that are full glow orange. The bars rank the
// biggest cities by how full their garages are, and the timeline below shows
// the whole country, so Black Friday weekend and Sinterklaas stand out.
//
// The runtime redraws on resize and theme change, so playback state lives on
// the chart element and survives a redraw.

import land from "./netherlands.js";
import { garages, cities, moments } from "./meta.js";

const SPEEDS = [
  { label: "1 day = 10 s", ms: 70 },
  { label: "1 day = 4 s", ms: 28 },
];
const FULL = 97; // % taken at which a garage counts as full
// A city's figure is shown only when garages with this share of its spaces report.
const MIN_COVER = 0.75;
// Where a city's label goes, so neighbours don't overlap: [dx, dy, anchor].
const LABEL_AT = { Almere: [14, 4, "start"], Amsterdam: [-14, 4, "end"], Deventer: [12, 4, "start"],
  Apeldoorn: [-12, 4, "end"], Delft: [-12, 4, "end"], Rotterdam: [-14, 8, "end"],
  Utrecht: [0, 22, "middle"], Arnhem: [12, 0, "start"], Nijmegen: [12, 8, "start"],
  Roosendaal: [-10, 4, "end"], Tilburg: [0, -12, "middle"], Leeuwarden: [0, -14, "middle"] };
// On phones only these get a label.
const PHONE_LABELS = new Set(["Amsterdam", "Utrecht", "Rotterdam", "Leeuwarden", "Arnhem", "Tilburg"]);

const when = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Amsterdam", weekday: "long",
  day: "numeric", month: "long" });
const clockFmt = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Amsterdam", hour: "2-digit",
  minute: "2-digit" });
const dayKey = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Amsterdam" });
const pct = (v) => (v === null || Number.isNaN(v) ? "–" : `${Math.round(v)}%`);

export default function draw({ data, width, d3, theme, table, el, tooltip }) {
  const S = theme.stage;
  const narrow = width < 640;
  const times = data.map((d) => d.t);
  const n = data.length;
  const state = (el._parking ??= { i: 0, playing: false, speed: 0, timer: null });
  clearInterval(state.timer);
  state.timer = null;
  if (state.i >= n) state.i = Math.min(n - 1, startIndex());

  const value = (g, i) => {
    const v = data[i][g.key];
    return v === null || v === undefined || v === "" ? null : +v;
  };
  // Share of spaces taken over a set of garages, counting only those that report.
  const share = (set, i) => {
    let taken = 0;
    let have = 0;
    let all = 0;
    for (const g of set) {
      all += g.spaces;
      const v = value(g, i);
      if (v === null) continue;
      taken += (v / 100) * g.spaces;
      have += g.spaces;
    }
    return have && have / all >= MIN_COVER ? (taken / have) * 100 : null;
  };
  const byCity = d3.group(garages, (g) => g.city);
  const national = data.map((_, i) => share(garages, i));
  const fullCount = data.map((_, i) => garages.filter((g) => value(g, i) >= FULL).length);

  // Empty garages sit dark; the fuller, the brighter; full ones turn orange.
  const colour = d3.scaleLinear().domain([0, 50, 80, FULL - 0.01, FULL])
    .range([S.mid, S.low, S.high, S.peak, S.alert]).interpolate(d3.interpolateRgb).clamp(true);
  const r = d3.scaleSqrt().domain([0, d3.max(garages, (g) => g.spaces)])
    .range([0, narrow ? 9 : 13]);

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
  const jumps = document.createElement("div");
  jumps.style.cssText = "display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12px";
  jumps.innerHTML = `<span style="color:${S.muted}">Jump to</span>`;
  for (const m of moments) {
    const b = button(m.label);
    b.style.fontSize = "12px";
    b.addEventListener("click", () => {
      const target = times.findIndex((t) => +t >= +new Date(m.t));
      if (target < 0) return;
      state.i = target;
      update();
      start();
    });
    jumps.append(b);
  }

  // --- Clock and readout ------------------------------------------------------
  const head = document.createElement("div");
  head.style.cssText = "display:flex;flex-wrap:wrap;gap:6px 24px;align-items:baseline";
  const clock = document.createElement("div");
  clock.style.cssText = `font-size:${narrow ? 26 : 34}px;font-weight:600;font-variant-numeric:tabular-nums`;
  const day = document.createElement("div");
  day.style.cssText = `font-size:14px;color:${S.muted}`;
  const readout = document.createElement("div");
  readout.style.cssText = `font-size:13px;color:${S.muted};font-variant-numeric:tabular-nums;
    flex-basis:100%`;
  head.append(clock, day, readout);

  // --- Map and city bars side by side (stacked on phones) -----------------------
  const inner = width - 24;
  const barsWidth = narrow ? inner : Math.min(300, Math.round(inner * 0.32));
  const mapWidth = narrow ? inner : inner - barsWidth - 16;
  const mapHeight = Math.round(narrow ? mapWidth * 1.0 : Math.min(620, mapWidth * 0.95));
  const stageRow = document.createElement("div");
  stageRow.style.cssText = `display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start`;

  const projection = d3.geoMercator().fitExtent([[10, 10], [mapWidth - 10, mapHeight - 10]], land);
  const path = d3.geoPath(projection);
  const svg = d3.create("svg").attr("viewBox", `0 0 ${mapWidth} ${mapHeight}`)
    .attr("width", mapWidth).attr("height", mapHeight)
    .attr("role", "img").attr("aria-label", "Map of parking garages in the Netherlands, coloured by how full they are")
    .style("background", S.bg).style("border-radius", "4px");
  const glow = svg.append("defs").append("filter").attr("id", "parking-glow")
    .attr("x", "-100%").attr("y", "-100%").attr("width", "300%").attr("height", "300%");
  glow.append("feGaussianBlur").attr("stdDeviation", 3).attr("result", "b");
  const merge = glow.append("feMerge");
  merge.append("feMergeNode").attr("in", "b");
  merge.append("feMergeNode").attr("in", "SourceGraphic");
  svg.append("g").selectAll("path").data(land.features).join("path")
    .attr("d", path)
    .attr("fill", (d) => (d.properties.kind === "land" ? S.land : S.bg))
    .attr("stroke", S.coast).attr("stroke-width", 0.8);

  // Garages in a town sit on top of each other at this scale, so nudge them
  // apart with a short force layout around their real spot.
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
    `<b>${tooltip.esc(d.g.name)}</b>, ${tooltip.esc(d.g.city)}<br>${d.g.spaces.toLocaleString("en-GB")} spaces · ${pct(value(d.g, state.i))} full`))
    .on("pointerleave", () => tooltip.hide());

  // Labels for the ranked cities, at the middle of their garages.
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

  // --- City bars ------------------------------------------------------------------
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

  // --- Timeline: the whole country, with a playhead you can drag ------------------
  const tlHeight = 104;
  const margin = { top: 16, right: 8, bottom: 20, left: 30 };
  const tlWidth = inner;
  const x = d3.scaleTime().domain([times[0], times[n - 1]]).range([margin.left, tlWidth - margin.right]);
  const y = d3.scaleLinear().domain([0, 100]).range([tlHeight - margin.bottom, margin.top]);
  const tl = d3.create("svg").attr("viewBox", `0 0 ${tlWidth} ${tlHeight}`).attr("width", tlWidth)
    .attr("height", tlHeight).style("cursor", "pointer").style("touch-action", "none")
    .attr("role", "slider").attr("aria-label", "Replay time").attr("tabindex", 0);
  // Weekends shaded; Black Friday marked.
  let blackFriday = null;
  const days = d3.timeDay.range(d3.timeDay.floor(times[0]), times[n - 1]);
  for (const d of days) {
    const local = new Date(+d + 12 * 3600e3);
    const wd = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Amsterdam", weekday: "short" })
      .format(local);
    const key = dayKey.format(local);
    if (wd !== "Sat" && wd !== "Sun" && key !== "2026-11-27") continue;
    const from = times.find((t) => dayKey.format(t) === key);
    const to = times.findLast((t) => dayKey.format(t) === key);
    if (!from || !to) continue;
    tl.append("rect").attr("x", x(from)).attr("width", x(to) - x(from))
      .attr("y", margin.top).attr("height", tlHeight - margin.top - margin.bottom)
      .attr("fill", key === "2026-11-27" ? S.alert : S.panel).attr("opacity", key === "2026-11-27" ? 0.18 : 1);
    if (key === "2026-11-27") blackFriday = from;
  }
  // Drawn after the weekend bands, so the Saturday band doesn't cover it.
  if (blackFriday && !narrow) {
    tl.append("text").attr("x", x(blackFriday) + 3).attr("y", margin.top + 10).attr("font-size", 10)
      .attr("fill", S.alert).text("Black Friday");
  }
  tl.append("g").attr("transform", `translate(0,${tlHeight - margin.bottom})`)
    .call(d3.axisBottom(x).ticks(narrow ? 4 : 10).tickFormat(d3.timeFormat("%-d %b")).tickSizeOuter(0))
    .call((g) => g.select(".domain").attr("stroke", S.grid))
    .call((g) => g.selectAll("line").attr("stroke", S.grid))
    .call((g) => g.selectAll("text").attr("fill", S.muted));
  tl.append("g").attr("transform", `translate(${margin.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 50, 100]).tickFormat((v) => `${v}%`).tickSize(3))
    .call((g) => g.select(".domain").remove())
    .call((g) => g.selectAll("line").attr("stroke", S.grid))
    .call((g) => g.selectAll("text").attr("fill", S.muted));
  tl.append("path").attr("fill", "none").attr("stroke", S.high).attr("stroke-width", 1.3)
    .attr("d", d3.line().defined((v) => v !== null).x((_, i) => x(times[i])).y((v) => y(v))(national));
  tl.append("text").attr("x", margin.left + 4).attr("y", margin.top - 4).attr("font-size", 11)
    .attr("fill", S.high).text("All garages in the replay: share of spaces taken");
  const playhead = tl.append("line").attr("y1", margin.top - 2).attr("y2", tlHeight - margin.bottom)
    .attr("stroke", S.ink).attr("stroke-width", 1.5);
  const scrub = (event) => {
    const [px] = d3.pointer(event, tl.node());
    state.i = Math.max(0, Math.min(n - 1, d3.bisector((d) => d).center(times, x.invert(px))));
    update();
  };
  tl.on("pointerdown", (event) => {
    stop();
    scrub(event);
    tl.node().setPointerCapture(event.pointerId);
    tl.on("pointermove", scrub);
  }).on("pointerup pointercancel", () => tl.on("pointermove", null));
  tl.on("keydown", (event) => {
    const step = event.shiftKey ? 36 : 6;
    if (event.key === "ArrowRight") state.i = Math.min(n - 1, state.i + step);
    else if (event.key === "ArrowLeft") state.i = Math.max(0, state.i - step);
    else if (event.key === " ") return (event.preventDefault(), state.playing ? stop() : start());
    else return;
    event.preventDefault();
    update();
  });

  // --- Playback -------------------------------------------------------------------
  function startIndex() {
    // Open on Black Friday morning, so the first frame already says what this is.
    const t = moments.find((m) => m.label === "Black Friday");
    const i = t ? times.findIndex((d) => +d >= +new Date(t.t)) : 0;
    return Math.max(0, i);
  }
  let order = cities.slice();
  function update() {
    const i = state.i;
    const t = times[i];
    clock.textContent = clockFmt.format(t);
    day.textContent = when.format(t);
    dots.attr("fill", (d) => {
      const v = value(d.g, i);
      return v === null ? S.grid : colour(v);
    }).attr("filter", (d) => (value(d.g, i) >= FULL ? "url(#parking-glow)" : null));

    const now = new Map(cities.map((c) => [c, share(byCity.get(c), i)]));
    order = cities.slice().sort((a, b) => (now.get(b) ?? -1) - (now.get(a) ?? -1));
    const ease = state.playing ? 0 : 250;
    rows.transition().duration(state.playing ? SPEEDS[state.speed].ms * 4 : ease).ease(d3.easeLinear)
      .attr("transform", (c) => `translate(0,${order.indexOf(c) * rowH})`);
    fills.attr("width", (c) => (now.get(c) === null ? 0 : bx(now.get(c)) - bx(0)))
      .attr("fill", (c) => (now.get(c) === null ? S.grid : colour(now.get(c))));
    values.attr("x", (c) => bx(now.get(c) ?? 0) + 4).text((c) => pct(now.get(c)));
    cityLabels.attr("fill", (d) => (order.indexOf(d.c) < 3 && now.get(d.c) !== null ? S.ink : S.muted));

    readout.innerHTML = `All garages <b style="color:${S.ink}">${pct(national[i])}</b> full ·
      <b style="color:${S.alert}">${fullCount[i]}</b> of ${garages.length} garages full ·
      fullest city <b style="color:${S.ink}">${order[0]}</b>`;
    playhead.attr("x1", x(t)).attr("x2", x(t));
    tl.attr("aria-valuetext", `${day.textContent} ${clock.textContent}`);
  }
  function start() {
    if (state.i >= n - 1) state.i = 0;
    state.playing = true;
    play.textContent = "❚❚ Pause";
    clearInterval(state.timer);
    state.timer = setInterval(() => {
      if (!el.isConnected) return stop();
      state.i += 1;
      if (state.i >= n - 1) {
        state.i = n - 1;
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

  root.append(controls, jumps, head, stageRow, tl.node());
  if (!state.started) {
    state.started = true;
    state.i = startIndex();
  }
  update();
  if (state.playing) start();

  // The numbers behind the bars: each city's busiest moment.
  const peaks = cities.map((c) => {
    const series = data.map((_, i) => share(byCity.get(c), i));
    const top = d3.maxIndex(series);
    return { city: c, garages: byCity.get(c).length, spaces: d3.sum(byCity.get(c), (g) => g.spaces),
      peak: Math.round(series[top]), when: `${when.format(times[top])} ${clockFmt.format(times[top])}` };
  });
  return [root, table(peaks, [
    { key: "city", label: "City" },
    { key: "garages", label: "Garages" },
    { key: "spaces", label: "Spaces" },
    { key: "peak", label: "Fullest (%)" },
    { key: "when", label: "When" },
  ])];
}

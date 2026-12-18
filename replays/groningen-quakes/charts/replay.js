// Groningen, replayed week by week from 2003 to now. Blue dots are the gas
// field's production clusters: the more gas they send out that month, the
// bigger and brighter they glow. Orange rings are quakes of magnitude 1.5 and
// up: each one ripples out when it happens and then fades to a faint mark, so
// the shaking builds up on the map as the gas comes out, and keeps going after
// the taps close.
//
// The runtime redraws on resize and theme change, so playback state lives on
// the chart element and survives a redraw.

import land from "./land.js";
import { start as startDay, months, clusters, quakes, outline, places, moments } from "./meta.js";

const SPEEDS = [
  { label: "1 year = 6 s", ms: 115 },
  { label: "1 year = 2 s", ms: 38 },
];
const DAY = 864e5;
const WEEK = 7 * DAY;
const fmtMonth = new Intl.DateTimeFormat("en-GB", { month: "long", year: "numeric", timeZone: "UTC" });
const fmtDay = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric",
  timeZone: "UTC" });

export default function draw({ data, width, d3, theme, table, el }) {
  const S = theme.stage;
  const GAS = S.high;
  const QUAKE = S.alert;
  const narrow = width < 600;
  const n = data.length;
  const t0 = Date.parse(`${startDay}T00:00:00Z`);
  const weekOf = (ms) => Math.floor((ms - t0) / WEEK);
  const state = (el._groningen ??= { i: 0, playing: false, speed: 0, timer: null });
  clearInterval(state.timer);
  state.timer = null;
  if (state.i >= n) state.i = 0;

  const qs = quakes.map((q) => {
    const ms = Date.parse(`${q.t}:00Z`);
    return { ...q, ms, w: weekOf(ms) };
  });
  const monthIndex = new Map(months.map((m, j) => [m, j]));
  const monthOfWeek = (i) => {
    const d = data[i].week;
    return monthIndex.get(`${d.getUTCFullYear()}-${String(d.getUTCMonth() + 1).padStart(2, "0")}`);
  };
  const maxGas = d3.max(clusters, (c) => d3.max(c.gas));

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
    const b = button(m.label, m.note);
    b.style.fontSize = "12px";
    b.addEventListener("click", () => {
      // Start half a year early so the build-up is visible.
      state.i = Math.max(0, Math.min(n - 1, weekOf(Date.parse(`${m.t}T00:00:00Z`)) - 26));
      update();
      start();
    });
    jumps.append(b);
  }

  // --- Clock and readout --------------------------------------------------------
  const head = document.createElement("div");
  head.style.cssText = "display:flex;flex-wrap:wrap;gap:6px 24px;align-items:baseline";
  const clock = document.createElement("div");
  clock.style.cssText = `font-size:${narrow ? 26 : 34}px;font-weight:600;font-variant-numeric:tabular-nums`;
  const note = document.createElement("div");
  note.style.cssText = `font-size:14px;color:${S.muted}`;
  const readout = document.createElement("div");
  readout.style.cssText = `font-size:13px;color:${S.muted};font-variant-numeric:tabular-nums;flex-basis:100%`;
  head.append(clock, note, readout);

  // --- Map ----------------------------------------------------------------------
  const mapWidth = width - 24;
  const mapHeight = Math.round(narrow ? mapWidth * 1.0 : Math.min(620, mapWidth * 0.62));
  const field = { type: "Feature", geometry: { type: "Polygon", coordinates: outline } };
  const projection = d3.geoMercator()
    .fitExtent([[narrow ? 16 : 60, 24], [mapWidth - (narrow ? 16 : 60), mapHeight - 24]], field);
  const path = d3.geoPath(projection);
  const svg = d3.create("svg").attr("viewBox", `0 0 ${mapWidth} ${mapHeight}`)
    .attr("width", mapWidth).attr("height", mapHeight)
    .style("background", S.bg).style("border-radius", "4px").style("touch-action", "manipulation");
  const defs = svg.append("defs");
  const glow = defs.append("filter").attr("id", "gq-glow").attr("x", "-100%").attr("y", "-100%")
    .attr("width", "300%").attr("height", "300%");
  glow.append("feGaussianBlur").attr("stdDeviation", 3).attr("result", "b");
  const merge = glow.append("feMerge");
  merge.append("feMergeNode").attr("in", "b");
  merge.append("feMergeNode").attr("in", "SourceGraphic");

  svg.append("clipPath").attr("id", "gq-clip").append("rect").attr("width", mapWidth).attr("height", mapHeight);
  const map = svg.append("g").attr("clip-path", "url(#gq-clip)");
  map.append("g").selectAll("path").data(land.features.filter((f) => f.properties.kind === "land"))
    .join("path").attr("d", path).attr("fill", S.land).attr("stroke", S.coast).attr("stroke-width", 0.8);
  map.append("g").selectAll("path").data(land.features.filter((f) => f.properties.kind === "border"))
    .join("path").attr("d", path).attr("fill", "none").attr("stroke", S.muted)
    .attr("stroke-width", 1).attr("stroke-dasharray", "4 3").attr("opacity", 0.7);
  map.append("path").datum(field).attr("d", path).attr("fill", S.mid).attr("fill-opacity", 0.7)
    .attr("stroke", S.muted).attr("stroke-width", 1).attr("stroke-dasharray", "2 3");
  const fieldLabel = projection([6.93, 53.1]);
  map.append("text").attr("x", fieldLabel[0]).attr("y", fieldLabel[1]).attr("font-size", 11)
    .attr("fill", S.muted).attr("text-anchor", "middle").text("Groningen gas field");

  const placeG = map.append("g").attr("font-size", narrow ? 10 : 11).attr("fill", S.muted);
  for (const p of places) {
    const [x, y] = projection([p.lon, p.lat]);
    if (narrow && !["Groningen", "Loppersum", "Delfzijl", "Slochteren"].includes(p.name)) continue;
    placeG.append("circle").attr("cx", x).attr("cy", y).attr("r", 1.5).attr("fill", S.muted);
    placeG.append("text").attr("x", x + 4).attr("y", y - 4).text(p.name)
      .attr("paint-order", "stroke").attr("stroke", S.bg).attr("stroke-width", 3);
  }

  const rMax = narrow ? 11 : 16;
  const gasR = d3.scaleSqrt().domain([0, maxGas]).range([0, rMax]);
  const clusterG = map.append("g");
  const clusterDots = clusterG.selectAll("circle").data(clusters).join("circle")
    .attr("cx", (c) => projection([c.lon, c.lat])[0]).attr("cy", (c) => projection([c.lon, c.lat])[1])
    .attr("filter", "url(#gq-glow)");
  clusterDots.append("title");

  const magR = (m) => (narrow ? 1.6 : 2) + Math.max(0, m - 1.5) * (narrow ? 2.6 : 3.4);
  const quakeG = map.append("g");
  const ripples = quakeG.append("g").selectAll("circle").data(qs).join("circle")
    .attr("cx", (q) => projection([q.lon, q.lat])[0]).attr("cy", (q) => projection([q.lon, q.lat])[1])
    .attr("fill", "none").attr("stroke", QUAKE);
  const marks = quakeG.append("g").selectAll("circle").data(qs).join("circle")
    .attr("cx", (q) => projection([q.lon, q.lat])[0]).attr("cy", (q) => projection([q.lon, q.lat])[1])
    .attr("r", (q) => magR(q.m)).attr("fill", QUAKE);
  marks.append("title").text((q) => `${q.place}, ${fmtDay.format(q.ms)}: magnitude ${q.m.toFixed(1)}`);
  const bigLabels = quakeG.append("g").selectAll("text").data(qs.filter((q) => q.m >= 3)).join("text")
    .attr("x", (q) => projection([q.lon, q.lat])[0] + magR(q.m) + 4)
    .attr("y", (q) => projection([q.lon, q.lat])[1] + 4)
    .attr("font-size", 12).attr("font-weight", 600).attr("fill", QUAKE)
    .attr("paint-order", "stroke").attr("stroke", S.bg).attr("stroke-width", 3)
    .text((q) => `${q.m.toFixed(1)} ${q.place}`);

  // --- Legend -------------------------------------------------------------------
  const legend = document.createElement("div");
  legend.style.cssText = `display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;font-size:12px;color:${S.muted}`;
  const dot = (c, r, ring = false) => `<span style="display:inline-block;width:${2 * r}px;height:${2 * r}px;
    border-radius:50%;vertical-align:middle;${ring ? `border:1px solid ${c}` : `background:${c}`}"></span>`;
  legend.innerHTML = `<span>${dot(GAS, 7)} production cluster, sized by gas that month
    (${dot(S.muted, 3, true)} idle)</span>
    <span>${dot(QUAKE, 3)} ${dot(QUAKE, 6)} quake, magnitude 1.5 to 3.6; it fades over a year
    to a faint mark that stays</span>`;

  // --- Timeline: gas per month on top, quakes below, with a playhead ------------
  const tlHeight = narrow ? 120 : 132;
  const margin = { top: 16, right: 8, bottom: 20, left: 8 };
  const split = margin.top + (tlHeight - margin.top - margin.bottom) * 0.55;
  const x = d3.scaleUtc().domain([data[0].week, new Date(+data[n - 1].week + WEEK)])
    .range([margin.left, mapWidth - margin.right]);
  const yGas = d3.scaleLinear().domain([0, d3.max(data, (d) => d.gas ?? 0)]).range([split - 2, margin.top]);
  const yMag = d3.scaleLinear().domain([1.5, 3.6]).range([split + 4, tlHeight - margin.bottom - 2]);
  const tl = d3.create("svg").attr("viewBox", `0 0 ${mapWidth} ${tlHeight}`).attr("width", mapWidth)
    .attr("height", tlHeight).style("cursor", "pointer").style("touch-action", "none")
    .attr("role", "slider").attr("aria-label", "Replay time").attr("tabindex", 0);
  tl.append("path").attr("fill", GAS).attr("fill-opacity", 0.35).attr("stroke", GAS).attr("stroke-width", 1)
    .attr("d", d3.area().defined((d) => d.gas !== null).x((d) => x(d.week)).y0(split - 2)
      .y1((d) => yGas(d.gas)).curve(d3.curveStepAfter)(data));
  tl.append("g").selectAll("line").data(qs.filter((q) => q.ms >= t0)).join("line")
    .attr("x1", (q) => x(q.ms)).attr("x2", (q) => x(q.ms)).attr("y1", split + 4).attr("y2", (q) => yMag(q.m))
    .attr("stroke", QUAKE).attr("stroke-width", 1).attr("opacity", 0.8);
  tl.append("g").attr("transform", `translate(0,${tlHeight - margin.bottom})`)
    .call(d3.axisBottom(x).ticks(narrow ? 5 : 12).tickSizeOuter(0))
    .call((g) => g.select(".domain").attr("stroke", S.grid))
    .call((g) => g.selectAll("line").attr("stroke", S.grid))
    .call((g) => g.selectAll("text").attr("fill", S.muted));
  tl.append("text").attr("x", margin.left + 2).attr("y", margin.top - 4).attr("font-size", 11)
    .attr("fill", GAS).text("Gas from the field, per month");
  tl.append("text").attr("x", margin.left + 2).attr("y", tlHeight - margin.bottom - 4)
    .attr("font-size", 11).attr("fill", QUAKE).text("Quakes (longer line = stronger)");
  const playhead = tl.append("line").attr("y1", margin.top - 2).attr("y2", tlHeight - margin.bottom)
    .attr("stroke", S.ink).attr("stroke-width", 1.5);
  const scrub = (event) => {
    const [px] = d3.pointer(event, tl.node());
    state.i = Math.max(0, Math.min(n - 1, weekOf(+x.invert(px))));
    update();
  };
  tl.on("pointerdown", (event) => {
    stop();
    scrub(event);
    tl.node().setPointerCapture(event.pointerId);
    tl.on("pointermove", scrub);
  }).on("pointerup pointercancel", () => tl.on("pointermove", null));
  tl.on("keydown", (event) => {
    const step = event.shiftKey ? 52 : 4;
    if (event.key === "ArrowRight") state.i = Math.min(n - 1, state.i + step);
    else if (event.key === "ArrowLeft") state.i = Math.max(0, state.i - step);
    else if (event.key === " ") return (event.preventDefault(), state.playing ? stop() : start());
    else return;
    event.preventDefault();
    update();
  });

  // --- Drawing one week -----------------------------------------------------------
  function update() {
    const i = state.i;
    const d = data[i];
    const mi = monthOfWeek(i);
    const end = +d.week + WEEK; // quakes up to the end of this week are shown
    clock.textContent = fmtMonth.format(d.week);
    const live = moments.filter((m) => Math.abs(weekOf(Date.parse(`${m.t}T00:00:00Z`)) - i) <= 10);
    note.textContent = live.length ? live[0].note : "";

    clusterDots
      .attr("r", (c) => (mi !== undefined && c.gas[mi] > 0 ? Math.max(2.5, gasR(c.gas[mi])) : 3))
      .attr("fill", (c) => (mi !== undefined && c.gas[mi] > 0 ? GAS : "none"))
      .attr("fill-opacity", 0.85)
      .attr("stroke", (c) => (mi !== undefined && c.gas[mi] > 0 ? GAS : S.muted))
      .attr("stroke-width", 1);
    clusterDots.select("title").text((c) => `${c.name} (${c.wells} wells): ${
      mi !== undefined ? c.gas[mi].toFixed(1) : "–"} million m³ a day`);

    // Age in weeks of each quake at this frame.
    const age = (q) => Math.max(0, (end - q.ms) / WEEK);
    marks.attr("display", (q) => (q.ms < end ? null : "none"))
      .attr("opacity", (q) => Math.max(0.14, 1 - age(q) / 52));
    ripples.attr("display", (q) => (q.ms < end && age(q) < 8 ? null : "none"))
      .attr("r", (q) => magR(q.m) * (1.5 + age(q) * 0.9))
      .attr("stroke-width", (q) => 1 + (q.m - 1.5))
      .attr("opacity", (q) => Math.max(0, 1 - age(q) / 8));
    bigLabels.attr("display", (q) => (q.ms < end && age(q) < 30 ? null : "none"))
      .attr("opacity", (q) => Math.max(0.3, 1 - age(q) / 30));

    const gas = d.gas;
    const year = qs.filter((q) => q.ms < end && q.ms >= end - 365.25 * DAY).length;
    const total = qs.filter((q) => q.ms < end).length;
    readout.innerHTML = `Gas from the field <b style="color:${GAS}">${
      gas === null ? "not yet published" : gas === 0 ? "none"
        : `${gas < 10 ? gas.toFixed(1) : Math.round(gas)} million m³ a day`}</b> ·
      Quakes in the past 12 months <b style="color:${QUAKE}">${year}</b> ·
      Since the first in 1991 <b style="color:${S.ink}">${total}</b>`;
    playhead.attr("x1", x(d.week)).attr("x2", x(d.week));
    tl.attr("aria-valuetext", clock.textContent);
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

  root.append(controls, jumps, head, svg.node(), legend, tl.node());
  update();
  if (state.playing) start();

  // The numbers behind the replay: gas and quakes per year.
  const years = d3.range(2003, new Date(+data[n - 1].week).getUTCFullYear() + 1).map((yr) => {
    // Billion m3 in the year: each month's daily rate times its days.
    const ms = months.map((m, j) => [m, j]).filter(([m]) => +m.slice(0, 4) === yr);
    const bn = d3.sum(ms, ([m, j]) => d3.sum(clusters, (c) => c.gas[j])
      * new Date(Date.UTC(yr, +m.slice(5), 0)).getUTCDate()) / 1000;
    const ys = qs.filter((q) => new Date(q.ms).getUTCFullYear() === yr);
    return {
      year: String(yr),
      gas: ms.length ? bn.toFixed(1) : "–",
      quakes: ys.length,
      big: ys.filter((q) => q.m >= 2.5).length,
      max: ys.length ? d3.max(ys, (q) => q.m).toFixed(1) : "–",
    };
  });
  return [root, table(years, [
    { key: "year", label: "Year" },
    { key: "gas", label: "Gas, billion m³" },
    { key: "quakes", label: "Quakes, magnitude 1.5+" },
    { key: "big", label: "Of which 2.5+" },
    { key: "max", label: "Strongest" },
  ])];
}

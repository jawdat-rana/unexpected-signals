// New Year's night, hour by hour, in the air. Every dot is a station that
// measures fine dust: Dutch ones from RIVM's Luchtmeetnet, German ones from the
// Umweltbundesamt. Two maps play the same clock side by side: the last New
// Year with consumer fireworks on sale in the Netherlands, and the first one
// under the ban. Germany has no ban, so its stations are the control group
// across the border. The timeline below shows the typical station on each side.
//
// Values are hourly averages; between two hours the colours blend, so the
// smoke visibly rolls in and out. The runtime redraws on resize and theme
// change, so playback state lives on the chart element and survives a redraw.

import region from "./region.js";
import { stations, seasons, wind, medians } from "./meta.js";

const HOURS = 25; // noon to noon, one hourly average each
const SPEEDS = [
  { label: "1 hour = 1 s", step: 0.04 },
  { label: "1 hour = ½ s", step: 0.08 },
];
const TICK = 40; // ms per frame
const POLLUTANTS = {
  PM25: { label: "PM2.5", long: "fine dust (PM2.5)", stops: [5, 25, 75, 200, 500] },
  PM10: { label: "PM10", long: "fine dust (PM10)", stops: [8, 40, 110, 300, 800] },
};
const MOMENTS = [
  { label: "Evening, 20:00", h: 8 },
  { label: "Midnight", h: 12 },
  { label: "02:00", h: 14 },
  { label: "Morning, 08:00", h: 20 },
];
const CITIES = [
  ["Amsterdam", 4.9, 52.37], ["Rotterdam", 4.48, 51.92], ["Utrecht", 5.12, 52.09],
  ["Eindhoven", 5.48, 51.44], ["Groningen", 6.57, 53.22], ["Essen", 7.01, 51.46],
  ["Cologne", 6.96, 50.94], ["Münster", 7.63, 51.96], ["Bremen", 8.8, 53.08],
  ["Düsseldorf", 6.78, 51.23],
];

const fmtTime = (h) => `${String((12 + Math.floor(h)) % 24).padStart(2, "0")}:00`;
const ug = (v) => (v === null || v === undefined || Number.isNaN(v) ? "–" : `${Math.round(v)}`);

export default function draw({ data, width, d3, theme, table, el, tooltip }) {
  const S = theme.stage;
  const narrow = width < 700;
  const state = (el._nyAir ??= { h: 12, playing: false, speed: 0, timer: null, formula: "PM25" });
  clearInterval(state.timer);
  state.timer = null;

  // frames[season][formula] = 25 rows in time order.
  const frames = {};
  for (const d of data) {
    ((frames[d.season] ??= {})[d.formula] ??= []).push(d);
  }
  for (const s of Object.values(frames)) {
    for (const f of Object.values(s)) f.sort((a, b) => a.t - b.t);
  }
  const last = seasons.find((s) => s.season === 2025) ?? seasons[0];
  const banYear = 2026;
  const ban = seasons.find((s) => s.season === banYear) ?? null;
  const panels = [
    { season: last.season, title: "New Year 2025/26", note: "Fireworks on sale in both countries" },
    { season: banYear, title: "New Year 2026/27", note: "Dutch ban on consumer fireworks; Germany still sells", missing: !ban },
  ];

  const value = (season, key, h) => {
    const rows = frames[season]?.[state.formula];
    if (!rows) return null;
    const i = Math.floor(h);
    const a = rows[Math.min(i, HOURS - 1)]?.[key];
    const b = rows[Math.min(i + 1, HOURS - 1)]?.[key];
    if (a === null || a === undefined) return null;
    if (b === null || b === undefined) return a;
    return a + (b - a) * (h - i);
  };
  const median = (season, country, h) => {
    const line = medians[`${season}-${state.formula}-${country}`];
    if (!line) return null;
    const i = Math.floor(h);
    const a = line[Math.min(i, HOURS - 1)];
    const b = line[Math.min(i + 1, HOURS - 1)];
    if (a === null) return null;
    return b === null ? a : a + (b - a) * (h - i);
  };

  const P = () => POLLUTANTS[state.formula];
  // Clean air sits dark; smoke goes blue, cyan, pale and finally orange.
  const colourFor = () => d3.scaleLog().domain(P().stops)
    .range([S.mid, S.low, S.high, S.peak, S.alert]).interpolate(d3.interpolateRgb).clamp(true);
  let colour = colourFor();

  const root = document.createElement("div");
  root.style.cssText = `display:grid;gap:10px;font-family:var(--sans);color:${S.ink}`;

  // --- Controls ---------------------------------------------------------------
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
  const pollutant = document.createElement("div");
  pollutant.style.cssText = "display:inline-flex;gap:0;margin-left:8px";
  const pButtons = Object.entries(POLLUTANTS).map(([key, p]) => {
    const b = button(p.label, `Show ${p.long}`);
    b.dataset.key = key;
    b.addEventListener("click", () => {
      state.formula = key;
      colour = colourFor();
      drawLegend();
      drawTimeline();
      update();
    });
    pollutant.append(b);
    return b;
  });
  controls.append(play, speed, pollutant);
  const jumps = document.createElement("div");
  jumps.style.cssText = "display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12px";
  jumps.innerHTML = `<span style="color:${S.muted}">Jump to</span>`;
  for (const m of MOMENTS) {
    const b = button(m.label);
    b.style.fontSize = "12px";
    b.addEventListener("click", () => {
      state.h = m.h;
      update();
      start();
    });
    jumps.append(b);
  }

  // --- Clock --------------------------------------------------------------------
  const head = document.createElement("div");
  head.style.cssText = "display:flex;flex-wrap:wrap;gap:6px 18px;align-items:baseline";
  const clock = document.createElement("div");
  clock.style.cssText = `font-size:${narrow ? 26 : 34}px;font-weight:600;font-variant-numeric:tabular-nums`;
  const day = document.createElement("div");
  day.style.cssText = `font-size:14px;color:${S.muted}`;
  head.append(clock, day);

  // --- Two maps -------------------------------------------------------------------
  const inner = width - (narrow ? 32 : 24);
  const gap = 16;
  const mapWidth = narrow ? inner : Math.floor((inner - gap) / 2);
  // A Mercator fitted to the map's corners, as tall as that makes it.
  const corners = { type: "MultiPoint", coordinates: [[3.3, 50.65], [9.1, 53.62]] };
  const projection = d3.geoMercator().fitWidth(mapWidth - 8, corners);
  const [[, y0], [, y1]] = d3.geoPath(projection).bounds(corners);
  const mapHeight = Math.round(y1 - y0 + 8);
  projection.translate([projection.translate()[0] + 4, projection.translate()[1] - y0 + 4]);
  const path = d3.geoPath(projection);
  const radius = narrow ? 3.6 : 4.6;

  // Stations in one town sit on top of each other at this scale; nudge them
  // apart around their real spot.
  const nodes = stations.map((s) => {
    const [x, y] = projection([s.lon, s.lat]);
    return { s, x, y, x0: x, y0: y };
  });
  d3.forceSimulation(nodes)
    .force("x", d3.forceX((d) => d.x0).strength(0.5))
    .force("y", d3.forceY((d) => d.y0).strength(0.5))
    .force("collide", d3.forceCollide(radius + 0.6))
    .stop().tick(120);

  const mapsRow = document.createElement("div");
  mapsRow.style.cssText = `display:flex;flex-wrap:wrap;gap:${gap}px;align-items:flex-start`;
  const views = panels.map((panel, pi) => {
    const box = document.createElement("div");
    box.style.cssText = `width:${mapWidth}px;display:grid;gap:4px`;
    const title = document.createElement("div");
    title.innerHTML = `<b style="font-size:15px">${panel.title}</b>
      <span style="font-size:12px;color:${S.muted};margin-left:6px">${panel.note}</span>`;
    const svg = d3.create("svg").attr("viewBox", `0 0 ${mapWidth} ${mapHeight}`)
      .attr("width", mapWidth).attr("height", mapHeight)
      .attr("role", "img")
      .attr("aria-label", `Map of fine dust stations in the Netherlands and western Germany, ${panel.title}`)
      .style("background", S.bg).style("border-radius", "4px");
    const id = `nyair-glow-${pi}`;
    const glow = svg.append("defs").append("filter").attr("id", id)
      .attr("x", "-150%").attr("y", "-150%").attr("width", "400%").attr("height", "400%");
    glow.append("feGaussianBlur").attr("stdDeviation", 4).attr("result", "b");
    const merge = glow.append("feMerge");
    merge.append("feMergeNode").attr("in", "b");
    merge.append("feMergeNode").attr("in", "SourceGraphic");
    svg.append("g").selectAll("path").data(region.features).join("path")
      .attr("d", path)
      .attr("fill", (d) => (d.properties.kind === "lake" ? S.bg
        : d.properties.country === "NLD" || d.properties.country === "DEU" ? S.land : S.bg))
      .attr("stroke", S.coast).attr("stroke-width", (d) => (d.properties.kind === "lake" ? 0.5 : 0.9));
    // Country names.
    const label = (text, lon, lat) => {
      const [x, y] = projection([lon, lat]);
      svg.append("text").attr("x", x).attr("y", y).attr("text-anchor", "middle")
        .attr("font-size", narrow ? 10 : 11).attr("letter-spacing", "0.12em").attr("fill", S.muted)
        .attr("opacity", 0.8).text(text);
    };
    label("NETHERLANDS", 5.6, 52.75);
    label("GERMANY", 8.2, 52.45);
    label("BELGIUM", 4.4, 50.85);
    if (!narrow) {
      svg.append("g").attr("pointer-events", "none").selectAll("text")
        .data(CITIES).join("text")
        .attr("x", (d) => projection([d[1], d[2]])[0] + 7).attr("y", (d) => projection([d[1], d[2]])[1] + 3)
        .attr("font-size", 10).attr("fill", S.muted).attr("paint-order", "stroke")
        .attr("stroke", S.bg).attr("stroke-width", 2.5).text((d) => d[0]);
    }
    const dots = svg.append("g").selectAll("circle").data(nodes).join("circle")
      .attr("cx", (d) => d.x).attr("cy", (d) => d.y).attr("r", radius)
      .attr("stroke", S.bg).attr("stroke-width", 0.6);
    dots.on("pointermove", (event, d) => {
      const both = panels.map((p) => `${p.title.replace("New Year ", "")}: <b>${ug(value(p.season, d.s.key, state.h))}</b>`).join(" · ");
      tooltip.show(event, `<b>${tooltip.esc(d.s.name)}</b>${d.s.city ? `, ${tooltip.esc(d.s.city)}` : ""}
        <br>${d.s.country === "nl" ? "Netherlands" : "Germany"}${d.s.type ? `, ${tooltip.esc(d.s.type)} station` : ""}
        <br>${P().label} at ${fmtTime(state.h)}, µg/m³: ${both}`);
    }).on("pointerleave", () => tooltip.hide());
    let overlay = null;
    if (panel.missing) {
      overlay = svg.append("g");
      overlay.append("rect").attr("x", mapWidth / 2 - 150).attr("y", mapHeight / 2 - 34)
        .attr("width", 300).attr("height", 68).attr("rx", 6).attr("fill", S.panel).attr("opacity", 0.94);
      overlay.append("text").attr("x", mapWidth / 2).attr("y", mapHeight / 2 - 6).attr("text-anchor", "middle")
        .attr("font-size", 14).attr("font-weight", 600).attr("fill", S.ink).text("This night hasn't happened yet");
      overlay.append("text").attr("x", mapWidth / 2).attr("y", mapHeight / 2 + 16).attr("text-anchor", "middle")
        .attr("font-size", 12).attr("fill", S.muted).text("The measurements arrive on 1 January 2027");
    }
    const readout = document.createElement("div");
    readout.style.cssText = `font-size:13px;color:${S.muted};font-variant-numeric:tabular-nums;min-height:1.4em`;
    box.append(title, svg.node(), readout);
    mapsRow.append(box);
    return { panel, dots, readout };
  });

  // --- Legend ---------------------------------------------------------------------
  const legend = document.createElement("div");
  legend.style.cssText = `display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12px;color:${S.muted};align-items:center`;
  function drawLegend() {
    const stops = P().stops;
    const gradient = `linear-gradient(90deg, ${stops.map((v, i) =>
      `${colour(v)} ${(i / (stops.length - 1)) * 100}%`).join(",")})`;
    legend.innerHTML = `<span>${P().label}, µg/m³, hourly average</span>
      <span style="display:inline-flex;align-items:center;gap:6px">${stops[0]}
        <span style="display:inline-block;width:150px;height:8px;border-radius:4px;background:${gradient}"></span>
        ${stops.at(-1)}+</span>
      <span style="display:inline-flex;align-items:center;gap:4px"><span style="display:inline-block;width:9px;
        height:9px;border-radius:50%;background:${S.grid}"></span>no data that night</span>`;
    for (const b of pButtons) {
      const on = b.dataset.key === state.formula;
      b.style.background = on ? S.ink : S.panel;
      b.style.color = on ? S.bg : S.ink;
    }
  }

  // --- Timeline: the typical station on each side of the border ------------------
  const tlHeight = narrow ? 150 : 170;
  const margin = { top: 26, right: 10, bottom: 22, left: 36 };
  const tlWidth = inner;
  const x = d3.scaleLinear().domain([0, HOURS - 1]).range([margin.left, tlWidth - margin.right]);
  const tl = d3.create("svg").attr("viewBox", `0 0 ${tlWidth} ${tlHeight}`).attr("width", tlWidth)
    .attr("height", tlHeight).style("cursor", "pointer").style("touch-action", "none")
    .attr("role", "slider").attr("aria-label", "Replay time").attr("tabindex", 0);
  const tlBody = tl.append("g");
  const playhead = tl.append("line").attr("y1", margin.top - 4).attr("y2", tlHeight - margin.bottom)
    .attr("stroke", S.ink).attr("stroke-width", 1.5);
  const COUNTRY = { nl: { name: "Netherlands", colour: S.alert }, de: { name: "Germany", colour: S.high } };
  function drawTimeline() {
    tlBody.selectAll("*").remove();
    const lines = [];
    for (const p of panels) {
      for (const c of ["nl", "de"]) {
        const line = medians[`${p.season}-${state.formula}-${c}`];
        if (line) lines.push({ season: p.season, c, line });
      }
    }
    const top = d3.max(lines, (l) => d3.max(l.line)) ?? 100;
    const y = d3.scaleLinear().domain([0, top * 1.05]).nice().range([tlHeight - margin.bottom, margin.top]);
    // Midnight marker.
    tlBody.append("line").attr("x1", x(12)).attr("x2", x(12)).attr("y1", margin.top)
      .attr("y2", tlHeight - margin.bottom).attr("stroke", S.grid).attr("stroke-dasharray", "2 3");
    tlBody.append("g").attr("transform", `translate(0,${tlHeight - margin.bottom})`)
      .call(d3.axisBottom(x).tickValues(d3.range(0, HOURS, narrow ? 4 : 2)).tickFormat((h) => fmtTime(h))
        .tickSizeOuter(0))
      .call((g) => g.select(".domain").attr("stroke", S.grid))
      .call((g) => g.selectAll("line").attr("stroke", S.grid))
      .call((g) => g.selectAll("text").attr("fill", S.muted));
    tlBody.append("g").attr("transform", `translate(${margin.left},0)`)
      .call(d3.axisLeft(y).ticks(4).tickSize(3))
      .call((g) => g.select(".domain").remove())
      .call((g) => g.selectAll("line").attr("stroke", S.grid))
      .call((g) => g.selectAll("text").attr("fill", S.muted));
    for (const l of lines) {
      const newest = l.season === banYear;
      tlBody.append("path").attr("fill", "none").attr("stroke", COUNTRY[l.c].colour)
        .attr("stroke-width", newest ? 2.2 : 1.3).attr("stroke-dasharray", newest ? null : "4 3")
        .attr("opacity", newest ? 1 : 0.75)
        .attr("d", d3.line().defined((v) => v !== null).x((_, i) => x(i)).y((v) => y(v))(l.line));
    }
    const key = tlBody.append("g").attr("font-size", 11);
    let kx = margin.left + 4;
    const item = (text, colour, dash) => {
      key.append("line").attr("x1", kx).attr("x2", kx + 18).attr("y1", 12).attr("y2", 12)
        .attr("stroke", colour).attr("stroke-width", dash ? 1.3 : 2.2).attr("stroke-dasharray", dash ? "4 3" : null);
      key.append("text").attr("x", kx + 22).attr("y", 16).attr("fill", S.muted).text(text);
      kx += 22 + text.length * 6.3 + 14; // the svg isn't in the page yet, so estimate
    };
    key.append("text").attr("x", kx).attr("y", 16).attr("fill", S.ink)
      .text(narrow ? "Typical station:" : `Typical station, ${P().label} µg/m³:`);
    kx += narrow ? 96 : 190;
    item("Netherlands", S.alert, false);
    item("Germany", S.high, false);
    item(narrow ? "2025/26" : "dashed: 2025/26", S.muted, true);
  }
  const scrub = (event) => {
    const [px] = d3.pointer(event, tl.node());
    state.h = Math.max(0, Math.min(HOURS - 1, x.invert(px)));
    update();
  };
  tl.on("pointerdown", (event) => {
    stop();
    scrub(event);
    tl.node().setPointerCapture(event.pointerId);
    tl.on("pointermove", scrub);
  }).on("pointerup pointercancel", () => tl.on("pointermove", null));
  tl.on("keydown", (event) => {
    if (event.key === "ArrowRight") state.h = Math.min(HOURS - 1, Math.floor(state.h) + 1);
    else if (event.key === "ArrowLeft") state.h = Math.max(0, Math.ceil(state.h) - 1);
    else if (event.key === " ") return (event.preventDefault(), state.playing ? stop() : start());
    else return;
    event.preventDefault();
    stop();
    update();
  });

  // --- Playback -------------------------------------------------------------------
  function update() {
    const h = state.h;
    clock.textContent = fmtTime(h);
    day.textContent = `${h < 12 ? "New Year's Eve, 31 December" : "New Year's Day, 1 January"} · hourly average from ${fmtTime(h)} · Amsterdam and Berlin time`;
    const glowAt = P().stops[3];
    for (const v of views) {
      const season = v.panel.season;
      const missing = v.panel.missing;
      v.dots.attr("fill", (d) => {
        const val = missing ? null : value(season, d.s.key, h);
        return val === null ? S.grid : colour(val);
      }).attr("filter", (d) => (!missing && value(season, d.s.key, h) >= glowAt ? `url(#nyair-glow-${views.indexOf(v)})` : null))
        .attr("opacity", (d) => (!missing && value(season, d.s.key, h) !== null ? 1 : 0.5));
      if (missing) {
        v.readout.textContent = "Waiting for the night of 31 December 2026.";
        continue;
      }
      const w = wind[season]?.[Math.round(h)];
      v.readout.innerHTML = `Typical station: Netherlands <b style="color:${S.alert}">${ug(median(season, "nl", h))}</b>
        · Germany <b style="color:${S.high}">${ug(median(season, "de", h))}</b> µg/m³
        ${w === null || w === undefined ? "" : ` · wind ${w.toFixed(1)} m/s`}`;
    }
    playhead.attr("x1", x(h)).attr("x2", x(h));
    tl.attr("aria-valuetext", `${day.textContent}, ${clock.textContent}`);
  }
  function start() {
    if (state.h >= HOURS - 1) state.h = 0;
    state.playing = true;
    play.textContent = "❚❚ Pause";
    clearInterval(state.timer);
    state.timer = setInterval(() => {
      if (!el.isConnected) return stop();
      state.h += SPEEDS[state.speed].step;
      if (state.h >= HOURS - 1) {
        state.h = HOURS - 1;
        stop();
      }
      update();
    }, TICK);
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

  root.append(controls, jumps, head, mapsRow, legend, tl.node());
  drawLegend();
  drawTimeline();
  update();
  if (state.playing) start();

  // The numbers behind the timeline: the typical station, hour by hour.
  const rows = d3.range(HOURS).map((i) => {
    const row = { hour: fmtTime(i) };
    for (const p of panels) {
      for (const c of ["nl", "de"]) {
        const line = medians[`${p.season}-${state.formula}-${c}`];
        row[`${p.season}-${c}`] = line?.[i] ?? "";
      }
    }
    return row;
  });
  const cols = [{ key: "hour", label: "Hour from" }];
  for (const p of panels) {
    const label = p.title.replace("New Year ", "");
    cols.push({ key: `${p.season}-nl`, label: `${label} NL` }, { key: `${p.season}-de`, label: `${label} DE` });
  }
  return [root, table(rows, cols)];
}

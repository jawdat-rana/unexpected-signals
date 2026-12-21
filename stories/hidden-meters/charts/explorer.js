// Every data centre in RVO's published 2025 reports on a map. Click or tap a
// site (or pick it from the list) for its report card: what it published and
// what it left blank. Sites sit at the centre of their municipality, because
// RVO gives a municipality code, not an address.

import outline from "./netherlands.js";

const FIELDS = [
  ["it_power_kw", "Installed IT power", (v) => fmtPower(v)],
  ["energy_kwh", "Energy used in 2025", (v) => fmtEnergy(v)],
  ["it_energy_kwh", "of which by the IT equipment", (v) => fmtEnergy(v)],
  ["renewable_kwh", "Renewable energy", (v) => fmtEnergy(v)],
  ["water_m3", "Water used", (v) => `${Math.round(v).toLocaleString("en-GB")} m³`],
  ["heat_reused_kwh", "Waste heat passed on for reuse", (v) => fmtEnergy(v)],
  ["floor_m2", "Floor area", (v) => `${Math.round(v).toLocaleString("en-GB")} m²`],
  ["computer_room_m2", "Computer room floor area", (v) => `${Math.round(v).toLocaleString("en-GB")} m²`],
];
const STATUS = { all: "Published all 8 figures", some: "Published some", none: "Published none" };

let selected = "NL-AMSESG1";

function fmtEnergy(kwh) {
  if (kwh === 0) return "0";
  const gwh = kwh / 1e6;
  return gwh >= 10 ? `${Math.round(gwh).toLocaleString("en-GB")} GWh`
    : gwh >= 1 ? `${gwh.toFixed(1)} GWh` : `${Math.round(kwh / 1e3).toLocaleString("en-GB")} MWh`;
}
function fmtPower(kw) {
  return kw >= 1000 ? `${(kw / 1000).toFixed(kw >= 10000 ? 0 : 1)} MW` : `${Math.round(kw)} kW`;
}
const status = (d) => (d.published === 8 ? "all" : d.published === 0 ? "none" : "some");
const blank = (v) => v === null || v === undefined || v === "";

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const publishedGwh = d3.sum(data, (d) => (blank(d.energy_kwh) ? 0 : d.energy_kwh)) / 1e6;
  const wide = width >= 760;
  const mapW = wide ? Math.round(width * 0.52) : width;
  const mapH = Math.round(Math.min(640, Math.max(420, mapW * 1.12)));
  const r = mapW < 420 ? 4 : 5;

  const wrap = document.createElement("div");
  wrap.style.cssText = `display:grid;gap:16px 24px;grid-template-columns:${wide ? `${mapW}px minmax(0,1fr)` : "minmax(0,1fr)"};align-items:start`;

  // --- the picker ------------------------------------------------------------
  const pick = document.createElement("label");
  pick.style.cssText = "display:flex;flex-direction:column;gap:4px;font-size:13px;color:var(--ink-2);grid-column:1/-1";
  pick.textContent = "Find a data centre";
  const select = document.createElement("select");
  select.style.cssText = "font:inherit;font-size:15px;padding:6px 8px;max-width:100%;background:var(--paper);color:var(--ink);border:1px solid var(--rule);border-radius:4px";
  const groups = d3.group([...data].sort((a, b) => a.group.localeCompare(b.group) || a.name.localeCompare(b.name)), (d) => d.group);
  for (const [name, sites] of groups) {
    const og = document.createElement("optgroup");
    og.label = name;
    for (const s of sites) {
      const o = document.createElement("option");
      o.value = s.id;
      o.textContent = `${s.name} (${s.municipality})`;
      og.append(o);
    }
    select.append(og);
  }
  pick.append(select);

  // --- the map ---------------------------------------------------------------
  const projection = d3.geoMercator().fitExtent([[8, 8], [mapW - 8, mapH - 8]], outline.features[0]);
  const path = d3.geoPath(projection);
  const nodes = data.map((d) => {
    const [x, y] = projection([d.longitude, d.latitude]);
    return { ...d, x, y, tx: x, ty: y };
  });
  // Spread sites in the same municipality into a small cluster around its centre.
  const sim = d3.forceSimulation(nodes)
    .force("x", d3.forceX((d) => d.tx).strength(0.25))
    .force("y", d3.forceY((d) => d.ty).strength(0.25))
    .force("collide", d3.forceCollide(r + 1.2))
    .stop();
  for (let i = 0; i < 220; i++) sim.tick();

  const svg = d3.create("svg").attr("viewBox", [0, 0, mapW, mapH]).attr("width", mapW)
    .attr("role", "img")
    .attr("aria-label", `Map of ${data.length} Dutch data centres in RVO's 2025 reports. `
      + `${data.filter((d) => status(d) === "none").length} published none of the key figures. Use the list above to open a site's report card.`);
  svg.append("path").attr("d", path(outline.features[0])).attr("fill", theme.paper2)
    .attr("stroke", theme.rule).attr("stroke-width", 0.75);
  svg.append("path").attr("d", path(outline.features[1])).attr("fill", theme.paper)
    .attr("stroke", theme.rule).attr("stroke-width", 0.5);

  const towns = [["Amsterdam", 52.372, 4.895, 26, -24, "start"], ["Middenmeer", 52.806, 5.002, 10, -8, "start"],
    ["Eemshaven", 53.44, 6.83, -10, -8, "end"], ["Rotterdam", 51.92, 4.48, -14, 26, "end"],
    ["Groningen", 53.219, 6.566, -10, 16, "end"], ["Eindhoven", 51.44, 5.48, 10, 14, "start"]];
  svg.append("g").style("pointer-events", "none").selectAll("text").data(towns).join("text")
    .attr("class", "annotation").attr("x", (t) => projection([t[2], t[1]])[0] + t[3])
    .attr("y", (t) => projection([t[2], t[1]])[1] + t[4]).attr("text-anchor", (t) => t[5])
    .attr("paint-order", "stroke").attr("stroke", theme.paper2).attr("stroke-width", 3)
    .attr("fill", theme.ink2).text((t) => t[0]);

  const fill = (d) => ({ all: theme.context, some: theme.paper2, none: theme.signal })[status(d)];
  const stroke = (d) => ({ all: theme.paper2, some: theme.signal, none: theme.paper2 })[status(d)];
  const dots = svg.append("g").selectAll("circle").data(nodes).join("circle")
    .attr("cx", (d) => d.x).attr("cy", (d) => d.y).attr("r", r)
    .attr("fill", fill).attr("stroke", stroke).attr("stroke-width", (d) => (status(d) === "some" ? 1.6 : 1))
    .style("cursor", "pointer")
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${tooltip.esc(d.name)}</strong><span class="muted">${tooltip.esc(d.group)}, ${tooltip.esc(d.municipality)}</span><br>`
      + `${d.published} of 8 key figures published<br><span class="muted">Click for the report card</span>`))
    .on("pointerleave", () => tooltip.hide())
    .on("click", (event, d) => choose(d.id));
  const ring = svg.append("circle").attr("r", r + 4).attr("fill", "none")
    .attr("stroke", theme.ink).attr("stroke-width", 2).style("pointer-events", "none");

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 14px;margin:0 0 6px;font-size:13px;color:var(--ink-2)";
  const dot = (f, s) => `<svg width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="4.6" fill="${f}" stroke="${s}" stroke-width="1.6"/></svg>`;
  key.innerHTML = [["all", theme.context, theme.context], ["some", theme.paper2, theme.signal], ["none", theme.signal, theme.signal]]
    .map(([k, f, s]) => `<span style="display:inline-flex;gap:6px;align-items:center">${dot(f, s)}${STATUS[k]} (${data.filter((d) => status(d) === k).length})</span>`)
    .join("");
  const mapBox = document.createElement("div");
  mapBox.append(key, svg.node());

  // --- the report card -------------------------------------------------------
  const card = document.createElement("article");
  card.setAttribute("aria-live", "polite");
  card.style.cssText = "box-sizing:border-box;min-width:0;max-width:100%;border:1px solid var(--rule);border-top:3px solid var(--ink);background:var(--paper);padding:14px 16px;font-size:14px;color:var(--ink)";

  function render(d) {
    const esc = tooltip.esc;
    const st = status(d);
    const rowsHtml = FIELDS.map(([k, label, f]) => {
      const v = d[k];
      const value = blank(v)
        ? `<span style="color:var(--signal-ink);font-style:italic">Not published</span>`
        : `<span style="font-variant-numeric:tabular-nums">${f(v)}</span>`;
      return `<tr><th scope="row" style="text-align:left;font-weight:400;color:var(--ink-2);padding:5px 12px 5px 0;border:0;border-top:1px solid var(--rule)">${label}</th>`
        + `<td style="text-align:right;padding:5px 0;border:0;border-top:1px solid var(--rule)">${value}</td></tr>`;
    }).join("");
    const notes = [];
    if (!blank(d.energy_kwh)) {
      const gwh = d.energy_kwh / 1e6;
      const share = gwh / publishedGwh;
      notes.push(`<li><strong>${(100 * share).toFixed(share >= 0.1 ? 0 : 1)}%</strong> of all the energy use published in RVO's file (${publishedGwh.toLocaleString("en-GB", { maximumFractionDigits: 0 })} GWh)</li>`);
    }
    if (!blank(d.pue)) notes.push(`<li>Power usage effectiveness <strong>${d.pue.toFixed(2)}</strong>: for every kWh the servers use, ${(d.pue - 1).toFixed(2)} kWh more goes on cooling and the building</li>`);
    if (!blank(d.renewable_pct)) notes.push(`<li><strong>${d.renewable_pct}%</strong> of its energy reported as renewable (mostly certificates and contracts, not on-site)</li>`);
    if (!d.over_500kw) notes.push(`<li>Says it has under 500 kW of IT power, so it isn't obliged to report</li>`);
    const badge = { all: ["var(--ink-2)", "All 8 key figures published"],
      some: ["var(--signal-ink)", `${d.published} of 8 key figures published`],
      none: ["var(--signal-ink)", "None of the 8 key figures published"] }[st];
    card.innerHTML = `
      <p style="margin:0 0 2px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)">RVO report ${esc(d.id)} · data for 2025</p>
      <h3 style="margin:0 0 4px;font-size:20px;line-height:1.2">${esc(d.name)}</h3>
      <p style="margin:0 0 10px;color:var(--ink-2)">${esc(d.operator)}<br>${esc(d.municipality)}, ${esc(d.province)}${d.opened ? ` · in use since ${d.opened}` : ""}<br>${esc(d.type)}</p>
      <p style="margin:0 0 8px;font-weight:600;color:${badge[0]}">${badge[1]}</p>
      <table style="width:100%;border-collapse:collapse;font-size:14px">${rowsHtml}</table>
      ${notes.length ? `<ul style="margin:10px 0 0;padding-left:18px;color:var(--ink-2)">${notes.join("")}</ul>` : ""}
      <p style="margin:10px 0 0;font-size:12px;color:var(--muted)">"Not published": the operator marked the figure confidential or left it empty. RVO's file doesn't say which.</p>`;
  }

  function choose(id) {
    const d = nodes.find((n) => n.id === id) || nodes[0];
    selected = d.id;
    select.value = d.id;
    ring.attr("cx", d.x).attr("cy", d.y);
    dots.attr("opacity", (n) => (n.id === d.id ? 1 : 0.85));
    render(d);
  }
  select.addEventListener("change", () => choose(select.value));

  wrap.append(pick, mapBox, card);
  choose(selected);

  return [wrap, table([...data].sort((a, b) => a.group.localeCompare(b.group) || a.name.localeCompare(b.name)), [
    { key: "name", label: "Site" },
    { key: "group", label: "Operator" },
    { key: "municipality", label: "Municipality" },
    { key: "published", label: "Key figures published (of 8)" },
    { key: "energy_kwh", label: "Energy (GWh)", format: (v) => (blank(v) ? "–" : (v / 1e6).toFixed(1)) },
    { key: "water_m3", label: "Water (m³)", format: (v) => (blank(v) ? "–" : Math.round(v).toLocaleString("en-GB")) },
  ])];
}

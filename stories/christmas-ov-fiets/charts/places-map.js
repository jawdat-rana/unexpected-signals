// The bigger OV-fiets pick-up points (normally 20+ bikes), sized by how many
// bikes they hold and coloured by how much of the daytime they stood empty.
// A toggle switches between normal weekdays, the Christmas holidays and New Year's Eve.

import outline from "./netherlands.js";

const MODES = {
  dry_holiday: { label: "Christmas holidays", span: "19 to 30 December" },
  dry_nye: { label: "New Year's Eve", span: "31 December" },
  dry_normal_weekday: { label: "Normal weekdays", span: "weekdays 24 November to 18 December" },
};
const BINS = [0.001, 0.05, 0.15];
const NAMES = ["Never", "Under 5%", "5–15%", "15% or more"];
let mode = null;

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const modes = Object.fromEntries(Object.entries(MODES).filter(([k]) => data.some((d) => d[k] != null)));
  if (!mode || !modes[mode]) mode = Object.keys(modes)[0];
  const def = modes[mode];
  const narrow = width < 560;
  const height = Math.round(Math.min(720, Math.max(420, width * 1.1)));
  const projection = d3.geoMercator().fitExtent([[8, 8], [width - 8, height - 8]], outline.features[0]);
  const path = d3.geoPath(projection);
  const pct = d3.format(".0%");

  const ramp = [theme.context, d3.interpolateLab(theme.context, theme.signal)(0.45), theme.signal];
  const dark = d3.hsl(theme.paper).l < 0.5;
  ramp.push((dark ? d3.color(theme.signal).brighter(0.7) : d3.color(theme.signal).darker(0.9)).formatHex());
  const color = d3.scaleThreshold(BINS, ramp);
  const r = d3.scaleSqrt([0, d3.max(data, (d) => d.size)], [0, narrow ? 11 : 16]);
  const rows = data.filter((d) => d[mode] != null)
    .map((d) => ({ ...d, xy: projection([d.longitude, d.latitude]) }))
    .sort((a, b) => a[mode] - b[mode] || b.size - a.size);

  const head = document.createElement("div");
  head.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;margin:0 0 6px;font-size:13px;color:var(--ink-2)";
  if (Object.keys(modes).length > 1) {
    const toggle = document.createElement("div");
    toggle.setAttribute("role", "group");
    toggle.setAttribute("aria-label", "Show");
    toggle.style.cssText = "display:inline-flex;border:1px solid var(--rule-strong);border-radius:3px;overflow:hidden";
    for (const [key, m] of Object.entries(modes)) {
      const button = document.createElement("button");
      const on = key === mode;
      button.type = "button";
      button.textContent = m.label;
      button.setAttribute("aria-pressed", String(on));
      button.style.cssText = "font:inherit;font-size:13px;padding:5px 10px;border:0;cursor:pointer;"
        + `background:${on ? "var(--ink)" : "transparent"};color:${on ? "var(--paper)" : "var(--ink)"}`;
      button.addEventListener("click", () => {
        if (mode === key) return;
        mode = key;
        const el = head.parentElement;
        el.replaceChildren(...draw({ data, width, d3, theme, tooltip, table }), tooltip.node);
      });
      toggle.append(button);
    }
    head.append(toggle);
  }
  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px";
  key.innerHTML = ramp.map((c, i) => `<span style="display:inline-flex;align-items:center;gap:5px">`
    + `<svg width="10" height="10" aria-hidden="true"><circle cx="5" cy="5" r="4.5" fill="${c}"/></svg>${NAMES[i]}</span>`).join("");
  const caption = document.createElement("div");
  caption.style.cssText = "width:100%;font-size:12px;color:var(--muted)";
  caption.textContent = `Share of daytime (07:00–20:00) with no bikes, ${def.span}. Circle size: bikes the point normally holds.`;
  head.append(key, caption);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", `Map of ${rows.length} bigger OV-fiets pick-up points, coloured by how often they stood empty in the daytime (${def.label.toLowerCase()}).`);
  svg.append("path").attr("d", path(outline.features[0])).attr("fill", theme.paper2).attr("stroke", theme.rule).attr("stroke-width", 0.75);
  svg.append("path").attr("d", path(outline.features[1])).attr("fill", theme.paper).attr("stroke", theme.rule).attr("stroke-width", 0.5);

  svg.append("g").selectAll("circle").data(rows).join("circle")
    .attr("cx", (d) => d.xy[0]).attr("cy", (d) => d.xy[1]).attr("r", (d) => Math.max(2.5, r(d.size)))
    .attr("fill", (d) => color(d[mode])).attr("fill-opacity", 0.9)
    .attr("stroke", theme.paper2).attr("stroke-width", 1)
    .style("cursor", "pointer")
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${tooltip.esc(d.name)}</strong>`
      + `Normally holds about ${d.size} bikes<br>`
      + `Empty ${pct(d.dry_normal_weekday)} of weekday daytime before Christmas`
      + (d.dry_holiday != null ? `<br>Empty ${pct(d.dry_holiday)} of daytime, 19 to 30 December` : "")
      + (d.dry_nye != null ? `<br>Empty ${pct(d.dry_nye)} of daytime on New Year's Eve` : "")))
    .on("pointerleave", () => tooltip.hide());

  const cols = [
    { key: "name", label: "Pick-up point" },
    { key: "size", label: "Normally holds" },
    { key: "dry_normal_weekday", label: "Empty, normal weekdays", format: pct },
  ];
  const dash = (v) => (v == null ? "–" : pct(v));
  if (modes.dry_holiday) cols.push({ key: "dry_holiday", label: "Empty, 19–30 Dec", format: dash });
  if (modes.dry_nye) cols.push({ key: "dry_nye", label: "Empty, New Year's Eve", format: dash });
  return [head, svg.node(), table([...data].sort((a, b) => b[mode] - a[mode]), cols)];
}

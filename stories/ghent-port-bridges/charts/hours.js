// Live openings in each hour of the day at the two road bridges over the
// Gent–Terneuzen canal, averaged over a week. Rush hours shaded.

const NAME = { sluiskil: "Sluiskil", sas_van_gent: "Sas van Gent" };

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 240 : 280;
  const m = { top: 16, right: 12, bottom: 30, left: 36 };
  const x = d3.scaleBand(d3.range(24), [m.left, width - m.right]).padding(0.12);
  const inner = d3.scaleBand(["sluiskil", "sas_van_gent"], [0, x.bandwidth()]).padding(0.08);
  const y = d3.scaleLinear([0, d3.max(data, (d) => d.openings_per_day)], [height - m.bottom, m.top]).nice();
  const fill = { sluiskil: theme.signal, sas_van_gent: theme.context };

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart of openings by hour at the Sluiskil and Sas van Gent bridges. Both open about once an hour around the clock, with no dip in the rush hours.");
  for (const [a, b] of [[7, 9], [16, 18]]) {
    svg.append("rect").attr("x", x(a)).attr("width", x(b - 1) + x.bandwidth() - x(a)).attr("y", m.top)
      .attr("height", height - m.bottom - m.top).attr("fill", theme.grid).attr("opacity", 0.6);
  }
  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(6));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 6, 12, 18] : d3.range(0, 24, 3)).tickSize(0).tickPadding(8)
      .tickFormat((h) => `${String(h).padStart(2, "0")}:00`));

  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", (d) => x(d.hour) + inner(d.crossing)).attr("width", inner.bandwidth())
    .attr("y", (d) => y(d.openings_per_day)).attr("height", (d) => y(0) - y(d.openings_per_day))
    .attr("rx", 1).attr("fill", (d) => fill[d.crossing])
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${NAME[d.crossing]}, `
      + `${String(d.hour).padStart(2, "0")}:00–${String(d.hour).padStart(2, "0")}:59</strong>`
      + `${d.openings_per_day} openings a day`))
    .on("pointerleave", () => tooltip.hide());

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 16px;margin:0 0 6px;font-size:13px;color:var(--ink-2)";
  const sw = (c) => `<svg width="12" height="12" aria-hidden="true"><rect width="12" height="12" rx="2" fill="${c}"/></svg>`;
  key.innerHTML = Object.entries(NAME).map(([k, v]) =>
    `<span style="display:inline-flex;gap:6px;align-items:center">${sw(fill[k])}${v} bridge</span>`).join("")
    + `<span style="display:inline-flex;gap:6px;align-items:center">${sw(theme.grid)}Rush hours</span>`;

  return [key, svg.node(), table(data, [
    { key: "crossing", label: "Bridge", format: (v) => NAME[v] },
    { key: "hour", label: "Hour", format: (h) => `${String(h).padStart(2, "0")}:00` },
    { key: "openings_per_day", label: "Openings a day" },
  ])];
}

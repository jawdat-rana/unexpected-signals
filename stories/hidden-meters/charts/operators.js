// Operators with two or more data centres in RVO's 2025 reports: one square per
// site, grey if it published its electricity use, signal colour if it didn't.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 520;
  const rows = [...data].sort((a, b) => b.without_energy / b.sites - a.without_energy / a.sites
    || b.sites - a.sites);
  const labelW = narrow ? Math.min(150, width * 0.42) : 220;
  const size = narrow ? 11 : 13, gap = 3, rowH = size + 11;
  const height = rows.length * rowH + 8;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "One square per data centre for each operator with two or more sites. "
      + rows.filter((r) => r.with_energy === 0).map((r) => `${r.group}: none of ${r.sites} published`).join("; "));

  const g = svg.selectAll("g.row").data(rows).join("g")
    .attr("transform", (d, i) => `translate(0,${i * rowH + 4})`);
  g.append("text").attr("class", "annotation").attr("x", labelW - 10).attr("y", size - 1)
    .attr("text-anchor", "end").attr("fill", theme.ink)
    .text((d) => (narrow && d.group.length > 22 ? d.group.slice(0, 21) + "…" : d.group));
  g.each(function (d) {
    const cells = d3.range(d.sites).map((i) => ({ i, shown: i < d.with_energy, d }));
    d3.select(this).selectAll("rect").data(cells).join("rect")
      .attr("x", (c) => labelW + c.i * (size + gap)).attr("y", 0)
      .attr("width", size).attr("height", size).attr("rx", 2)
      .attr("fill", (c) => (c.shown ? theme.context : theme.signal));
    d3.select(this).append("text").attr("class", "annotation")
      .attr("x", labelW + d.sites * (size + gap) + 6).attr("y", size - 1)
      .text(d.with_energy === 0 ? `none of ${d.sites}` : d.with_energy === d.sites ? "all" : `${d.with_energy} of ${d.sites}`);
    d3.select(this).append("rect").attr("x", 0).attr("y", -4).attr("width", width).attr("height", rowH)
      .attr("fill", "transparent")
      .on("pointerenter pointermove", (event) => tooltip.show(event,
        `<strong>${tooltip.esc(d.group)}</strong><br>${d.sites} sites in the register<br>`
        + `${d.with_energy} published their electricity use`
        + (d.gwh ? `<br>${d.gwh.toLocaleString("en-GB")} GWh published` : "")))
      .on("pointerleave", () => tooltip.hide());
  });

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 16px;margin:0 0 8px;font-size:13px;color:var(--ink-2)";
  const sq = (c) => `<svg width="12" height="12" aria-hidden="true"><rect width="12" height="12" rx="2" fill="${c}"/></svg>`;
  key.innerHTML = `<span style="display:inline-flex;gap:6px;align-items:center">${sq(theme.context)}Published its electricity use</span>`
    + `<span style="display:inline-flex;gap:6px;align-items:center">${sq(theme.signal)}Did not</span>`;

  return [key, svg.node(), table(rows, [
    { key: "group", label: "Operator" },
    { key: "sites", label: "Sites" },
    { key: "with_energy", label: "Published electricity" },
    { key: "gwh", label: "GWh published" },
  ])];
}

// How exposed each European exporter is to all its former colonies together:
// its exports to them as a share of its total, divided by their share of everyone else's trade.
const COL = { NLD: "#ff7a45", PRT: "#3ad6e8", FRA: "#a78bfa", GBR: "#8b9aab", ESP: "#e9c46a" };
export default function draw({ data, width, d3, theme, tooltip, table }) {
  const s = theme.stage;
  const rows = data.filter((r) => r.direction === "export");
  const height = Math.max(300, Math.min(420, width * 0.5));
  const m = { top: 20, right: 96, bottom: 30, left: 44 };
  const x = d3.scaleLinear([2000, 2020], [m.left, width - m.right]);
  const y = d3.scaleLog([0.15, 8], [height - m.bottom, m.top]);
  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width).attr("role", "img")
    .attr("aria-label", "Lines, 2000 to 2020: Portugal and France sell several times more to their former colonies than a neutral exporter would; the Netherlands, UK and Spain sell less.");
  svg.append("g").attr("transform", `translate(0,${height - m.bottom})`).call(d3.axisBottom(x).tickFormat(d3.format("d")).ticks(6))
    .call((a) => a.select(".domain").attr("stroke", s.grid));
  svg.append("g").attr("transform", `translate(${m.left},0)`).call(d3.axisLeft(y).tickValues([0.2, 0.5, 1, 2, 5]).tickFormat((v) => `${v}×`).tickSize(-(width - m.left - m.right)))
    .call((a) => a.selectAll("line").attr("stroke", s.grid)).call((a) => a.select(".domain").remove());
  svg.append("line").attr("x1", m.left).attr("x2", width - m.right).attr("y1", y(1)).attr("y2", y(1)).attr("stroke", s.peak).attr("stroke-dasharray", "4 3");
  for (const [code, c] of Object.entries(COL)) {
    const pts = rows.filter((r) => r.colonizer === code);
    svg.append("path").datum(pts).attr("fill", "none").attr("stroke", c).attr("stroke-width", code === "NLD" || code === "PRT" ? 2.8 : 1.6)
      .attr("d", d3.line((r) => x(r.year), (r) => y(r.intensity)));
    const last = pts[pts.length - 1];
    svg.append("text").attr("x", width - m.right + 6).attr("y", y(last.intensity) + 4 + (code === "ESP" ? -7 : code === "GBR" ? 7 : 0)).attr("fill", c).text(last.colonizer_name);
  }
  svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", width - m.left - m.right).attr("height", height - m.top - m.bottom)
    .attr("fill", "transparent").on("pointermove", (e) => {
      const yr = Math.max(2000, Math.min(2020, Math.round(x.invert(d3.pointer(e)[0]))));
      const list = rows.filter((r) => r.year === yr).sort((a, b) => b.intensity - a.intensity)
        .map((r) => `${tooltip.esc(r.colonizer_name)}: ${d3.format(".2f")(r.intensity)}× (${d3.format(".1%")(r.share)} of its exports)`).join("<br>");
      tooltip.show(e, `<strong>${yr}</strong><br>${list}`);
    }).on("pointerleave", () => tooltip.hide());
  const t = table(rows.filter((r) => [2000, 2010, 2020].includes(r.year)), [
    { key: "colonizer_name", label: "Exporter" }, { key: "year", label: "Year" },
    { key: "share", label: "Share of its exports to ex-colonies", format: (v) => `${(v * 100).toFixed(1)}%` },
    { key: "world_share", label: "Their share of others' trade", format: (v) => `${(v * 100).toFixed(1)}%` },
    { key: "intensity", label: "× neutral", format: (v) => v.toFixed(2) }]);
  return [svg.node(), t];
}

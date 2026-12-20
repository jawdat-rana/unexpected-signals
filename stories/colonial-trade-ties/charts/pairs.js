// Small multiples: the eight Dutch and Portuguese colonies, 2000-2020.
// Solid = what the colonizer sells to the colony, dashed = what it buys.
// Both log; the dashed grey line at 1 is a neutral share of trade.
export default function draw({ data, width, d3, theme, tooltip, table }) {
  const s = theme.stage;
  const order = ["IDN", "SUR", "BRA", "AGO", "MOZ", "GNB", "CPV", "STP"];
  const cols = width < 560 ? 2 : width < 900 ? 4 : 4;
  const w = Math.floor(width / cols), h = Math.round(w * 0.78);
  const rows = Math.ceil(order.length / cols);
  const svg = d3.create("svg").attr("viewBox", [0, 0, width, h * rows]).attr("width", width).attr("role", "img")
    .attr("aria-label", "Eight panels, one per former Dutch or Portuguese colony, showing the trade intensity from 2000 to 2020.");
  const x = d3.scaleLinear([2000, 2020], [30, w - 12]);
  const y = d3.scaleLog([0.05, 500], [h - 26, 34]);
  order.forEach((code, i) => {
    const g = svg.append("g").attr("transform", `translate(${(i % cols) * w},${Math.floor(i / cols) * h})`);
    const d = data.filter((r) => r.colony === code);
    const nl = d[0].colonizer === "NLD";
    const c = nl ? s.alert : s.high;
    g.append("text").attr("x", 30).attr("y", 14).attr("fill", s.ink).style("font-weight", 600).text(d[0].name);
    g.append("text").attr("x", 30).attr("y", 27).style("font-size", "10px").text(`${nl ? "Netherlands" : "Portugal"} · independent ${d[0].independence}`);
    g.append("g").attr("transform", `translate(0,${h - 26})`).call(d3.axisBottom(x).tickValues([2000, 2010, 2020]).tickFormat(d3.format("d")).tickSize(3))
      .call((a) => a.select(".domain").attr("stroke", s.grid)).call((a) => a.selectAll("text").style("font-size", "10px"));
    g.append("g").attr("transform", "translate(30,0)").call(d3.axisLeft(y).tickValues([0.1, 1, 10, 100]).tickFormat((v) => `${v}×`).tickSize(-(w - 42)))
      .call((a) => a.selectAll("line").attr("stroke", s.grid)).call((a) => a.select(".domain").remove()).call((a) => a.selectAll("text").style("font-size", "10px"));
    g.append("line").attr("x1", 30).attr("x2", w - 12).attr("y1", y(1)).attr("y2", y(1)).attr("stroke", s.peak).attr("stroke-dasharray", "3 3");
    for (const dir of ["export", "import"]) {
      const pts = d.filter((r) => r.direction === dir && r.intensity > 0);
      g.append("path").datum(pts).attr("fill", "none").attr("stroke", c).attr("stroke-width", dir === "export" ? 2.2 : 1.5)
        .attr("stroke-dasharray", dir === "export" ? null : "4 3").attr("opacity", dir === "export" ? 1 : 0.8)
        .attr("d", d3.line((r) => x(r.year), (r) => y(r.intensity)));
    }
    g.append("rect").attr("x", 30).attr("y", 30).attr("width", w - 42).attr("height", h - 56).attr("fill", "transparent")
      .on("pointermove", (e) => {
        const yr = Math.max(2000, Math.min(2020, Math.round(x.invert(d3.pointer(e)[0]))));
        const ex = d.find((r) => r.year === yr && r.direction === "export"), im = d.find((r) => r.year === yr && r.direction === "import");
        const f = (r) => (r && r.intensity > 0 ? `${d3.format(".2~f")(r.intensity)}× · $${d3.format(",.0f")(r.usd_m)}M` : "no reported trade");
        tooltip.show(e, `<strong>${tooltip.esc(d[0].name)}, ${yr}</strong><br>Sells: ${f(ex)}<br>Buys: ${f(im)}`);
      }).on("pointerleave", () => tooltip.hide());
  });
  const t = table(data.filter((r) => [2000, 2010, 2020].includes(r.year)), [
    { key: "name", label: "Former colony" }, { key: "year", label: "Year" }, { key: "direction", label: "Flow of the colonizer" },
    { key: "intensity", label: "× neutral share", format: (v) => (Number.isFinite(v) ? v.toFixed(2) : "–") },
    { key: "usd_m", label: "US$ millions", format: (v) => Math.round(v) }]);
  return [svg.node(), t];
}

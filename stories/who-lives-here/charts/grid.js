// "Out of 100 people living there": one 10x10 dot grid per country.
export default function draw({ data, width, d3, theme, tooltip, table }) {
  const rows = [...data].sort((a, b) => b.shown_pct - a.shown_pct);
  const cols = width < 520 ? 2 : width < 800 ? 3 : 5;
  const cell = Math.floor(width / cols);
  const gridW = cell - 24, step = gridW / 10, r = step * 0.36;
  const rowH = gridW + 54;
  const height = Math.ceil(rows.length / cols) * rowH;
  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width).attr("role", "img")
    .attr("aria-label", "Ten grids of 100 dots. Dots in the signal colour are residents who are foreign-born or non-citizens: Qatar and the UAE about three quarters, Kuwait 68, Bahrain 53, Oman 43, Saudi Arabia 42, Australia 30, Netherlands 16, USA 15, Denmark 14.");
  rows.forEach((d, i) => {
    const g = svg.append("g").attr("transform", `translate(${(i % cols) * cell + 12},${Math.floor(i / cols) * rowH})`);
    const n = Math.round(d.shown_pct);
    g.append("text").attr("y", 14).attr("fill", theme.ink).attr("font-weight", 600).text(d.country);
    g.append("text").attr("x", gridW).attr("y", 14).attr("text-anchor", "end").attr("fill", theme.signal).attr("font-weight", 600).text(`${n}%`);
    g.selectAll("circle").data(d3.range(100)).join("circle")
      .attr("cx", (k) => (k % 10) * step + step / 2).attr("cy", (k) => 26 + Math.floor(k / 10) * step + step / 2)
      .attr("r", r).attr("fill", (k) => (k < n ? theme.signal : theme.context));
    g.append("text").attr("y", 26 + gridW + 14).attr("fill", theme.muted).attr("font-size", 11)
      .text(d.basis === "born abroad" ? "born abroad" : d.basis.startsWith("UN") ? "UN estimate" : "non-citizens");
    g.append("rect").attr("width", gridW).attr("height", gridW + 40).attr("fill", "transparent")
      .on("pointermove", (e) => tooltip.show(e, `<strong>${tooltip.esc(d.country)}</strong>${n} of every 100 residents<br>${tooltip.esc(d.basis)}<br>UN foreign-born: ${d.foreign_born_pct}%`))
      .on("pointerleave", () => tooltip.hide());
  });
  return [svg.node(), table(rows, [
    { key: "country", label: "Country" }, { key: "shown_pct", label: "% shown", format: (v) => v.toFixed(1) },
    { key: "basis", label: "Basis" }, { key: "foreign_born_pct", label: "UN foreign-born %", format: (v) => v.toFixed(1) },
  ])];
}

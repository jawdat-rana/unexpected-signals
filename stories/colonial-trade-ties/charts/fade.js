// Every former colony in the study: how far above a neutral share its colonizer
// still trades with it, against years since independence. Both axes are log.
// Toggle: what the colonizer sells to the colony, or buys from it.
const COL = { Netherlands: "#ff7a45", Portugal: "#3ad6e8", France: "#a78bfa", "United Kingdom": "#8b9aab", Spain: "#e9c46a" };

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const s = theme.stage;
  const root = document.createElement("div");
  const bar = document.createElement("div");
  bar.style.cssText = "display:flex;gap:.5rem;margin:0 0 .5rem;font:13px/1 var(--sans)";
  const holder = document.createElement("div");
  root.append(bar, holder);
  let dir = "export_intensity";
  const label = (k) => (k === "export_intensity" ? "What the colonizer sells to the colony" : "What the colonizer buys from the colony");
  const render = () => {
    bar.replaceChildren(...["export_intensity", "import_intensity"].map((k) => {
      const b = document.createElement("button");
      b.textContent = label(k); b.setAttribute("aria-pressed", String(k === dir));
      b.style.cssText = `padding:.35rem .7rem;border-radius:4px;cursor:pointer;border:1px solid ${s.grid};color:${k === dir ? "#0b1016" : s.ink};background:${k === dir ? s.high : "transparent"}`;
      b.onclick = () => { dir = k; render(); };
      return b;
    }));
    holder.replaceChildren(svg());
  };
  function svg() {
    const rows = data.filter((d) => d[dir] > 0);
    const height = Math.max(380, Math.min(560, width * 0.56));
    const m = { top: 24, right: 20, bottom: 44, left: 52 };
    const x = d3.scaleLog([6, 260], [m.left, width - m.right]);
    const y = d3.scaleLog([0.1, 500], [height - m.bottom, m.top]);
    const root = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
      .attr("role", "img")
      .attr("aria-label", "Scatter of intensity of trade with each former colony against years since independence; Portuguese African colonies sit far above neutral, Indonesia far below.");
    root.append("g").attr("transform", `translate(0,${height - m.bottom})`)
      .call(d3.axisBottom(x).tickValues([10, 20, 50, 100, 200]).tickFormat(d3.format("d")).tickSize(-(height - m.top - m.bottom)))
      .call((g) => g.selectAll("line").attr("stroke", s.grid)).call((g) => g.select(".domain").remove());
    root.append("g").attr("transform", `translate(${m.left},0)`)
      .call(d3.axisLeft(y).tickValues([0.1, 0.3, 1, 3, 10, 30, 100, 300]).tickFormat((v) => `${v}×`).tickSize(-(width - m.left - m.right)))
      .call((g) => g.selectAll("line").attr("stroke", s.grid)).call((g) => g.select(".domain").remove());
    root.append("line").attr("x1", m.left).attr("x2", width - m.right).attr("y1", y(1)).attr("y2", y(1)).attr("stroke", s.peak).attr("stroke-dasharray", "4 3");
    root.append("text").attr("x", x(7)).attr("y", y(1) - 6).attr("text-anchor", "start").attr("fill", s.peak).text("1× = a neutral share of trade");
    root.append("text").attr("x", (m.left + width - m.right) / 2).attr("y", height - 8).attr("text-anchor", "middle").text("Years since independence (2019), log scale");
    root.append("text").attr("x", 4).attr("y", 14).text("Over- or under-trading with the ex-colony, log scale");
    const dots = root.append("g");
    dots.selectAll("circle").data(rows).join("circle")
      .attr("cx", (d) => x(d.years_since)).attr("cy", (d) => y(d[dir]))
      .attr("r", (d) => (d.colonizer === "NLD" || d.colonizer === "PRT" ? 6 : 4))
      .attr("fill", (d) => COL[d.colonizer_name]).attr("fill-opacity", (d) => (d.colonizer === "NLD" || d.colonizer === "PRT" ? 0.95 : 0.55))
      .attr("stroke", s.bg).on("pointermove", (e, d) => tooltip.show(e, `<strong>${tooltip.esc(d.colony_name)}</strong><br>${tooltip.esc(d.colonizer_name)}, independent ${d.independence}<br>${d3.format(".2~f")(d[dir])}× a neutral share`))
      .on("pointerleave", () => tooltip.hide());
    root.append("g").selectAll("text").data(rows.filter((d) => ["IDN", "SUR", "BRA", "AGO", "CPV", "STP", "TUN", "MAR", "IND"].includes(d.colony)))
      .join("text").attr("x", (d) => x(d.years_since) + 9).attr("y", (d) => y(d[dir]) + 4).attr("fill", s.ink).style("font-size", "11px").text((d) => d.colony_name);
    const key = root.append("g").attr("transform", `translate(${m.left + 8},${m.top + 4})`);
    Object.entries(COL).forEach(([k, c], i) => {
      key.append("circle").attr("cx", 4).attr("cy", i * 16).attr("r", 4.5).attr("fill", c);
      key.append("text").attr("x", 14).attr("y", i * 16 + 4).attr("fill", s.ink).text(k);
    });
    return root.node();
  }
  render();
  const t = table(data.map((d) => ({ ...d })), [
    { key: "colonizer_name", label: "Colonizer" }, { key: "colony_name", label: "Former colony" },
    { key: "independence", label: "Independent" },
    { key: "export_intensity", label: "Sells to it (× neutral)", format: (v) => v.toFixed(2) },
    { key: "import_intensity", label: "Buys from it (× neutral)", format: (v) => v.toFixed(2) }]);
  return [root, t];
}

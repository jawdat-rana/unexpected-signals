// How much of the electricity CBS counts for data centres in 2025 can be traced
// to a named site in RVO's published reports.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const height = 34 + 34 + 18 + 3 * 18;
  const barY = 34, barH = 34;
  const total = d3.sum(data, (d) => d.gwh);
  const x = d3.scaleLinear([0, total], [0, width]);
  const fill = [theme.ink2, theme.context, theme.signal];
  let x0 = 0;
  const parts = data.map((d, i) => {
    const p = { ...d, x0, x1: x0 + d.gwh, fill: fill[i] };
    x0 += d.gwh;
    return p;
  });

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", `Of ${total.toLocaleString("en-GB")} GWh used by Dutch data centres in 2025, `
      + parts.map((p) => `${p.part}: ${p.pct}%`).join("; "));

  svg.append("text").attr("class", "annotation").attr("x", 0).attr("y", 16)
    .text(`${total.toLocaleString("en-GB")} GWh: all electricity delivered to Dutch data centres in 2025 (CBS)`);

  svg.append("g").selectAll("rect").data(parts).join("rect")
    .attr("x", (d) => x(d.x0) + (d.x0 ? 1 : 0)).attr("y", barY)
    .attr("width", (d) => Math.max(0, x(d.x1) - x(d.x0) - (d.x0 ? 1 : 0)))
    .attr("height", barH).attr("rx", 2).attr("fill", (d) => d.fill)
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${tooltip.esc(d.part)}</strong><br>${d.gwh.toLocaleString("en-GB")} GWh, ${d.pct}%`))
    .on("pointerleave", () => tooltip.hide());

  // Labels under each part; on narrow screens stack them.
  const lab = svg.append("g");
  parts.forEach((d, i) => {
    const y = barY + barH + 20 + i * 18;
    const g = lab.append("text").attr("x", 0).attr("y", y);
    g.append("tspan").attr("fill", d.fill).text("■ ");
    g.append("tspan").attr("class", i === 2 ? "label-strong" : "annotation").attr("fill", theme.ink).text(`${d.pct}%`);
    g.append("tspan").attr("class", "annotation").text(` ${d.part}`);
  });

  return [svg.node(), table(data, [
    { key: "part", label: "Part" },
    { key: "gwh", label: "GWh" },
    { key: "pct", label: "Share (%)" },
  ])];
}

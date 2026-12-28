// Where the 2025 rise in official reserves came from: three bars and the total.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const m = { top: 8, right: 70, bottom: 8, left: narrow ? 150 : 220 };
  const row = 38;
  const height = m.top + m.bottom + row * data.length;
  const x = d3.scaleLinear([0, d3.max(data, (d) => d.bn)], [m.left, width - m.right]);
  const y = d3.scaleBand(data.map((d) => d.part), [m.top, height - m.bottom]).padding(0.28);
  const fill = (d) => (d.part.startsWith("Gold already") ? theme.signal
    : d.part === "Total change" ? theme.ink2 : theme.context);
  const total = data.find((d) => d.part === "Total change").bn;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart: of a $2.03 trillion rise in official reserves in 2025, $1.20 trillion came from the higher price of gold already held, $45 billion from gold bought and $786 billion from everything else.");
  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", x(0)).attr("width", (d) => x(d.bn) - x(0))
    .attr("y", (d) => y(d.part)).attr("height", y.bandwidth()).attr("fill", fill)
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${d.part}</strong>$${d3.format(",.0f")(d.bn)} billion` +
      (d.part === "Total change" ? "" : ` (${Math.round((d.bn / total) * 100)}% of the rise)`)))
    .on("pointerleave", () => tooltip.hide());
  svg.append("g").selectAll("text.l").data(data).join("text")
    .attr("x", m.left - 8).attr("y", (d) => y(d.part) + y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("text-anchor", "end").attr("fill", theme.ink).text((d) => d.part);
  svg.append("g").selectAll("text.v").data(data).join("text")
    .attr("x", (d) => x(d.bn) + 6).attr("y", (d) => y(d.part) + y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("fill", theme.muted).style("font-variant-numeric", "tabular-nums")
    .text((d) => (d.bn >= 1000 ? `$${(d.bn / 1000).toFixed(2)}tn` : `$${Math.round(d.bn)}bn`));

  return [svg.node(), table(data, [
    { key: "part", label: "Part of the change" },
    { key: "bn", label: "US$ billion" },
  ])];
}

// How concentrated the foreign-born are: share from the single largest origin country.
export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const rows = [...data].sort((a, b) => b.top_origin_pct - a.top_origin_pct);
  const bar = 24, m = { top: 22, right: narrow ? 90 : 130, bottom: 24, left: narrow ? 92 : 110 };
  const height = m.top + m.bottom + rows.length * bar;
  const x = d3.scaleLinear([0, 50], [m.left, width - m.right]);
  const y = d3.scaleBand(rows.map((d) => d.country), [m.top, height - m.bottom]).padding(0.25);
  const gulf = new Set(["Qatar", "UAE", "Kuwait", "Bahrain", "Oman", "Saudi Arabia"]);
  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width).attr("role", "img")
    .attr("aria-label", "Bar chart of the share of foreign-born residents who come from the single largest origin country. India supplies 40 percent in the UAE and Bahrain, 37 in Kuwait, 35 in Oman; Denmark's largest origin, Poland, supplies 6 percent.");
  svg.append("g").selectAll("line").data([0, 10, 20, 30, 40, 50]).join("line").attr("x1", x).attr("x2", x)
    .attr("y1", m.top).attr("y2", height - m.bottom).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom + 4})`)
    .call(d3.axisBottom(x).tickValues([0, 25, 50]).tickFormat((v) => v + "%").tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("text").attr("x", x(0)).attr("y", 12).attr("fill", theme.muted).text("Share of foreign residents from the largest origin");
  svg.append("g").selectAll("rect").data(rows).join("rect").attr("x", x(0)).attr("y", (d) => y(d.country))
    .attr("height", y.bandwidth()).attr("width", (d) => x(d.top_origin_pct) - x(0)).attr("rx", 2)
    .attr("fill", (d) => (gulf.has(d.country) ? theme.signal : theme.context));
  svg.append("g").selectAll("text").data(rows).join("text").attr("x", m.left - 8).attr("y", (d) => y(d.country) + y.bandwidth() / 2)
    .attr("dy", "0.32em").attr("text-anchor", "end").attr("fill", theme.ink).text((d) => d.country);
  svg.append("g").selectAll("text").data(rows).join("text").attr("x", (d) => x(d.top_origin_pct) + 6)
    .attr("y", (d) => y(d.country) + y.bandwidth() / 2).attr("dy", "0.32em").attr("fill", theme.ink)
    .text((d) => `${Math.round(d.top_origin_pct)}% ${d.top_origin}`);
  svg.append("g").selectAll("rect").data(rows).join("rect").attr("x", 0).attr("width", width)
    .attr("y", (d) => y(d.country) - (y.step() - y.bandwidth()) / 2).attr("height", y.step()).attr("fill", "transparent")
    .on("pointermove", (e, d) => tooltip.show(e, `<strong>${tooltip.esc(d.country)}</strong>${d.top_origin_pct}% of foreign residents come from ${tooltip.esc(d.top_origin)}`))
    .on("pointerleave", () => tooltip.hide());
  return [svg.node(), table(rows, [{ key: "country", label: "Country" }, { key: "top_origin", label: "Largest origin" },
    { key: "top_origin_pct", label: "% of foreign residents", format: (v) => v.toFixed(1) }])];
}

// For the same 20 countries: the share of emigrants who live in one country,
// the largest destination. Coloured by that destination.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const rows = data.filter((d) => d.top_destination).sort((a, b) => b.top_destination_pct - a.top_destination_pct);
  const bar = 24;
  const m = { top: 22, right: narrow ? 96 : 130, bottom: 24, left: narrow ? 104 : 124 };
  const height = m.top + m.bottom + rows.length * bar;
  const x = d3.scaleLinear([0, 100], [m.left, width - m.right]);
  const y = d3.scaleBand(rows.map((d) => d.country), [m.top, height - m.bottom]).padding(0.25);
  const colour = (d) => (d.top_destination === "United States" ? theme.signal
    : d.top_destination === "Russia" ? theme.categorical[0] : theme.context);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart of the share of each country's emigrants living in its largest destination. Lesotho 96 percent in South Africa, Guatemala 89 percent and El Salvador 86 percent in the United States, Tajikistan 81 percent in Russia.");
  const ticks = [0, 25, 50, 75, 100];
  svg.append("g").selectAll("line").data(ticks).join("line")
    .attr("x1", x).attr("x2", x).attr("y1", m.top).attr("y2", height - m.bottom).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom + 4})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 50, 100] : ticks).tickFormat((d) => d + "%").tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("text").attr("x", x(0)).attr("y", 12).attr("fill", theme.muted)
    .text("Share of emigrants in the largest destination");

  svg.append("g").selectAll("rect").data(rows).join("rect")
    .attr("x", x(0)).attr("y", (d) => y(d.country)).attr("height", y.bandwidth())
    .attr("width", (d) => x(d.top_destination_pct) - x(0)).attr("rx", 2).attr("fill", colour);
  svg.append("g").selectAll("text").data(rows).join("text")
    .attr("x", m.left - 8).attr("y", (d) => y(d.country) + y.bandwidth() / 2).attr("dy", "0.32em")
    .attr("text-anchor", "end").attr("fill", theme.ink).text((d) => d.country);
  svg.append("g").selectAll("text").data(rows).join("text")
    .attr("x", (d) => x(d.top_destination_pct) + 6).attr("y", (d) => y(d.country) + y.bandwidth() / 2)
    .attr("dy", "0.32em").attr("fill", theme.ink)
    .text((d) => `${Math.round(d.top_destination_pct)}% ${narrow && d.top_destination === "United States" ? "US" : d.top_destination}`);

  svg.append("g").selectAll("rect").data(rows).join("rect")
    .attr("x", 0).attr("width", width).attr("y", (d) => y(d.country) - (y.step() - y.bandwidth()) / 2)
    .attr("height", y.step()).attr("fill", "transparent")
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${tooltip.esc(d.country)}</strong>`
      + `${Math.round(d.top_destination_pct)}% of people born here who live abroad are in ${tooltip.esc(d.top_destination)}<br>`
      + `Remittances: ${Math.round(d.pct_gdp)}% of GDP (${d.year})`))
    .on("pointerleave", () => tooltip.hide());

  return [svg.node(), table(rows, [
    { key: "country", label: "Country" },
    { key: "top_destination", label: "Largest destination" },
    { key: "top_destination_pct", label: "% of emigrants there", format: (v) => v.toFixed(1) },
  ])];
}

// The 20 low- and middle-income countries where money sent home by migrants is
// largest relative to the economy. Red: remittances bring in more than all of
// the country's exports of goods and services together.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const rows = [...data].sort((a, b) => b.pct_gdp - a.pct_gdp);
  const bar = 24;
  const m = { top: 22, right: narrow ? 36 : 48, bottom: 24, left: narrow ? 104 : 124 };
  const height = m.top + m.bottom + rows.length * bar;
  const x = d3.scaleLinear([0, 60], [m.left, width - m.right]);
  const y = d3.scaleBand(rows.map((d) => d.country), [m.top, height - m.bottom]).padding(0.25);
  const red = (d) => d.pct_exports > 100;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart of personal remittances as a share of GDP. Tajikistan leads with 58 percent, then Tonga 39, Nepal 32 and Honduras 30. In seven countries remittances are larger than all exports.");
  const ticks = narrow ? [0, 20, 40, 60] : [0, 10, 20, 30, 40, 50, 60];
  svg.append("g").selectAll("line").data(ticks).join("line")
    .attr("x1", x).attr("x2", x).attr("y1", m.top).attr("y2", height - m.bottom).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom + 4})`)
    .call(d3.axisBottom(x).tickValues(ticks).tickFormat((d) => d + "%").tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("text").attr("x", x(0)).attr("y", 12).attr("fill", theme.muted)
    .text("Remittances as % of GDP");

  svg.append("g").selectAll("rect").data(rows).join("rect")
    .attr("x", x(0)).attr("y", (d) => y(d.country)).attr("height", y.bandwidth())
    .attr("width", (d) => x(d.pct_gdp) - x(0)).attr("rx", 2)
    .attr("fill", (d) => (red(d) ? theme.signal : theme.context));
  svg.append("g").selectAll("text").data(rows).join("text")
    .attr("x", m.left - 8).attr("y", (d) => y(d.country) + y.bandwidth() / 2).attr("dy", "0.32em")
    .attr("text-anchor", "end").attr("fill", theme.ink)
    .attr("class", (d) => (red(d) ? "label-strong" : null)).text((d) => d.country);
  svg.append("g").selectAll("text").data(rows).join("text")
    .attr("x", (d) => x(d.pct_gdp) + 6).attr("y", (d) => y(d.country) + y.bandwidth() / 2).attr("dy", "0.32em")
    .attr("fill", theme.ink).attr("class", (d) => (red(d) ? "label-strong" : null))
    .text((d) => Math.round(d.pct_gdp) + "%");

  const bn = (v) => "$" + (v / 1e9 >= 10 ? d3.format(".0f")(v / 1e9) : d3.format(".1f")(v / 1e9)) + "bn";
  svg.append("g").selectAll("rect").data(rows).join("rect")
    .attr("x", 0).attr("width", width).attr("y", (d) => y(d.country) - (y.step() - y.bandwidth()) / 2)
    .attr("height", y.step()).attr("fill", "transparent")
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${tooltip.esc(d.country)}, ${d.year}</strong>`
      + `Remittances ${bn(d.remittances)}, ${Math.round(d.pct_gdp)}% of GDP<br>`
      + `${Math.round(d.pct_exports)}% of all exports of goods and services`
      + (d.top_destination ? `<br>${Math.round(d.top_destination_pct)}% of emigrants live in ${tooltip.esc(d.top_destination)}` : "")))
    .on("pointerleave", () => tooltip.hide());

  return [svg.node(), table(rows, [
    { key: "country", label: "Country" },
    { key: "year", label: "Year" },
    { key: "remittances", label: "Remittances", format: bn },
    { key: "pct_gdp", label: "% of GDP", format: (v) => v.toFixed(1) },
    { key: "pct_exports", label: "% of exports", format: (v) => Math.round(v) },
  ])];
}

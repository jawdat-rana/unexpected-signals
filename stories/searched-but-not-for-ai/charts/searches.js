// The 41 trending searches that named AI, by Google's rough traffic bucket. One dot per search.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const countries = ["Netherlands", "Belgium", "Germany", "United Kingdom", "United States"];
  const rows = data.map((d) => ({ ...d, t: +d.traffic_min }));
  const narrow = width < 560;
  const m = { top: 10, right: 16, bottom: 30, left: narrow ? 70 : 118 };
  const band = 46;
  const height = m.top + m.bottom + band * countries.length;
  const x = d3.scaleLog([80, 7000], [m.left, width - m.right]);
  const y = d3.scaleBand(countries, [m.top, height - m.bottom]).padding(0.1);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Most searches that named AI had the smallest traffic buckets, 100 to 200 searches. The largest, 5,000+, was the Dutch row over De Toppers' press photo.");

  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues([100, 200, 500, 1000, 2000, 5000]).tickSize(0).tickPadding(8)
      .tickFormat((v) => `${d3.format(",")(v)}+`));
  svg.append("g").selectAll("text").data(countries).join("text")
    .attr("x", m.left - 10).attr("y", (d) => y(d) + y.bandwidth() / 2).attr("dy", "0.35em").attr("text-anchor", "end")
    .attr("fill", theme.ink).style("font-size", "12px").text((d) => (narrow ? d.replace("United ", "U. ") : d));
  svg.append("g").selectAll("line").data(countries).join("line")
    .attr("x1", m.left).attr("x2", width - m.right).attr("y1", (d) => y(d) + y.bandwidth() / 2)
    .attr("y2", (d) => y(d) + y.bandwidth() / 2).attr("stroke", theme.rule);

  // Spread dots in the same bucket so each stays visible.
  const groups = d3.group(rows, (d) => d.country, (d) => d.t);
  for (const [, byT] of groups) {
    for (const [, list] of byT) {
      list.forEach((d, i) => { d.dy = (i - (list.length - 1) / 2) * 8; });
    }
  }
  svg.append("g").selectAll("circle").data(rows).join("circle")
    .attr("cx", (d) => x(d.t)).attr("cy", (d) => y(d.country) + y.bandwidth() / 2 + d.dy).attr("r", 4.5)
    .attr("fill", theme.signal).attr("stroke", theme.paper).attr("stroke-width", 1)
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>“${tooltip.esc(d.query)}”</strong>`
      + `${tooltip.esc(d.country)}, ${tooltip.esc(d.traffic)} searches, from ${tooltip.esc(d.started instanceof Date ? d.started.toISOString().slice(0, 10) : d.started)}<br>`
      + `<span class="muted">${tooltip.esc(d.headline)}</span>`))
    .on("pointerleave", () => tooltip.hide());

  const top = rows.find((d) => d.t === 5000);
  if (top && !narrow) {
    svg.append("text").attr("class", "annotation").attr("x", x(top.t) - 10).attr("y", y(top.country) + 8)
      .attr("text-anchor", "end").text("De Toppers' photo");
  }

  return [svg.node(), table(rows, [
    { key: "country", label: "Country" },
    { key: "query", label: "Search" },
    { key: "traffic", label: "Traffic" },
    { key: "started", label: "From", format: (v) => (v instanceof Date ? v.toISOString().slice(0, 10) : v) },
    { key: "headline", label: "News Google linked" },
  ])];
}

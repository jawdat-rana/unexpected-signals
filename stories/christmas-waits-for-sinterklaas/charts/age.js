// Christmas songs in each country's Apple Music top 100 on the night of
// 17 December, split by the year Apple gives for the release.

const PARTS = [
  { key: "released_before_2000", label: "Before 2000" },
  { key: "released_2000_2019", label: "2000–2019" },
  { key: "released_since_2020", label: "Since 2020" },
];

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const rows = [...data].sort((a, b) => b.christmas_songs - a.christmas_songs);
  const bar = 28;
  const m = { top: 32, right: 34, bottom: 24, left: narrow ? 96 : 118 };
  const height = m.top + m.bottom + rows.length * bar;
  const x = d3.scaleLinear([0, 100], [m.left, width - m.right]);
  const y = d3.scaleBand(rows.map((d) => d.country), [m.top, height - m.bottom]).padding(0.25);
  const colour = [theme.context, theme.categorical[2], theme.signal];

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Stacked bars of Christmas songs in each top 100. UK 60, of which 4 released since 2020; Germany 58, of which 15 since 2020; Netherlands 56, 4 since 2020; US 38, 5 since 2020; Belgium 15, 1 since 2020.");

  let lx = narrow ? 0 : m.left;
  PARTS.forEach((p, i) => {
    const g = svg.append("g").attr("transform", `translate(${lx},8)`);
    g.append("rect").attr("width", 10).attr("height", 10).attr("rx", 2).attr("fill", colour[i]);
    g.append("text").attr("x", 14).attr("y", 9).attr("fill", theme.ink).style("font-size", "12px").text(p.label);
    lx += 14 + p.label.length * 6.4 + 16;
  });

  svg.append("g").selectAll("line").data([0, 25, 50, 75, 100]).join("line")
    .attr("x1", x).attr("x2", x).attr("y1", m.top).attr("y2", height - m.bottom).attr("stroke", theme.grid);
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom + 4})`)
    .call(d3.axisBottom(x).tickValues([0, 25, 50, 75, 100]).tickSize(0))
    .call((g) => g.select(".domain").remove());

  for (const d of rows) {
    let x0 = 0;
    PARTS.forEach((p, i) => {
      svg.append("rect").attr("x", x(x0)).attr("width", x(x0 + d[p.key]) - x(x0))
        .attr("y", y(d.country)).attr("height", y.bandwidth()).attr("fill", colour[i]);
      x0 += d[p.key];
    });
    svg.append("text").attr("x", m.left - 8).attr("y", y(d.country) + y.bandwidth() / 2).attr("dy", "0.32em")
      .attr("text-anchor", "end").attr("class", d.country === "Germany" ? "label-strong" : null).text(d.country);
    svg.append("text").attr("x", x(d.christmas_songs) + 6).attr("y", y(d.country) + y.bandwidth() / 2)
      .attr("dy", "0.32em").attr("fill", theme.ink).style("font-size", "12px").text(d.christmas_songs);
    svg.append("rect").attr("x", 0).attr("width", width).attr("y", y(d.country) - (y.step() - y.bandwidth()) / 2)
      .attr("height", y.step()).attr("fill", "transparent")
      .on("pointermove", (event) => tooltip.show(event, `<strong>${tooltip.esc(d.country)}</strong>`
        + `${d.christmas_songs} Christmas songs in the top 100<br>Before 2000: ${d.released_before_2000}<br>`
        + `2000–2019: ${d.released_2000_2019}<br>Since 2020: ${d.released_since_2020}<br>`
        + `<span class="muted">Newest: ${tooltip.esc(d.newest)}</span>`))
      .on("pointerleave", () => tooltip.hide());
  }

  return [svg.node(), table(rows, [
    { key: "country", label: "Country" },
    { key: "christmas_songs", label: "Christmas songs" },
    { key: "released_before_2000", label: "Before 2000" },
    { key: "released_2000_2019", label: "2000–2019" },
    { key: "released_since_2020", label: "Since 2020" },
    { key: "newest", label: "Newest" },
  ])];
}

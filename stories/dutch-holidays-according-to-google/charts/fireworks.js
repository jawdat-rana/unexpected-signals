// Weekly "vuurwerk" searches from early November to New Year, on one scale
// (100 = the busiest week since December 2021). 2026, the first season with the
// consumer ban, in the signal colour.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 260 : 300;
  const m = { top: 20, right: narrow ? 14 : 70, bottom: 30, left: 36 };
  const x = d3.scaleLinear([0, 74], [m.left, width - m.right]); // days from 1 Nov
  const y = d3.scaleLinear([0, 100], [height - m.bottom, m.top]);
  const seasons = d3.group(data, (d) => d.season);
  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Weekly fireworks searches rise slowly through November and December and jump in the week of New Year. In November 2026 they ran at about 60% of the level of earlier years.");

  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(6));
  const fmt = d3.utcFormat("%-d %b");
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 30, 61] : [0, 15, 30, 45, 61]).tickSize(0).tickPadding(8)
      .tickFormat((d) => fmt(new Date(Date.UTC(2025, 10, 1 + d)))));
  // New Year's Eve
  svg.append("line").attr("x1", x(60)).attr("x2", x(60)).attr("y1", m.top).attr("y2", height - m.bottom)
    .attr("stroke", theme.rule).attr("stroke-dasharray", "3 3");

  const line = d3.line((d) => x(d.day + 3), (d) => y(d.value)); // mid-week
  for (const [season, rows] of seasons) {
    const now = season === 2026;
    svg.append("path").datum(rows).attr("fill", "none")
      .attr("stroke", now ? theme.signal : theme.context).attr("stroke-width", now ? 2.8 : 1.5)
      .attr("d", line);
    if (now) {
      const last = rows[rows.length - 1];
      svg.append("text").attr("class", "label-strong").attr("x", x(last.day + 3) + 6).attr("y", y(last.value))
        .attr("dy", "0.35em").text("2026");
    }
  }

  svg.append("text").attr("class", "annotation").attr("x", narrow ? x(50) : x(74) + 4).attr("y", y(85))
    .attr("text-anchor", narrow ? "end" : "start").attr("dy", "0.35em").text("2022–2025");

  svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", width - m.left - m.right)
    .attr("height", height - m.top - m.bottom).attr("fill", "transparent")
    .on("pointerleave", () => tooltip.hide())
    .on("pointermove", (event) => {
      const day = x.invert(d3.pointer(event)[0]) - 3;
      const rows = [...seasons.values()].map((rs) => d3.least(rs, (r) => Math.abs(r.day - day)))
        .filter((r) => r && Math.abs(r.day - day) <= 4);
      if (!rows.length) return tooltip.hide();
      tooltip.show(event, "<strong>Week starting</strong><br>" +
        rows.map((r) => `${r.start}: ${r.value}`).join("<br>"));
    });

  return [svg.node(), table(data, [
    { key: "season", label: "Season" },
    { key: "start", label: "Week starting" },
    { key: "value", label: "Searches (index)" },
  ])];
}

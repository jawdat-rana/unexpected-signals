// One day on the Gent–Terneuzen canal: every live opening at the locks in
// Terneuzen and at the two road bridges further south, on a 24-hour line.

const ROWS = [
  ["terneuzen_locks", "Terneuzen locks"],
  ["sluiskil", "Sluiskil bridge"],
  ["sas_van_gent", "Sas van Gent bridge"],
];

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const m = { top: 22, right: 12, bottom: 28, left: narrow ? 96 : 140 };
  const height = m.top + m.bottom + (narrow ? 44 : 52) * ROWS.length;
  const x = d3.scaleLinear([0, 24], [m.left, width - m.right]);
  const y = d3.scaleBand(ROWS.map((r) => r[0]), [m.top, height - m.bottom]).padding(0.3);
  const label = Object.fromEntries(ROWS);
  const t = (h) => `${String(Math.floor(h)).padStart(2, "0")}:${String(Math.floor((h % 1) * 60)).padStart(2, "0")}`;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Timeline of one Tuesday on the Gent–Terneuzen canal. Openings at the Terneuzen locks, the Sluiskil bridge and the Sas van Gent bridge are spread over all 24 hours, including the rush hours and the night.");

  for (const [a, b] of [[7, 9], [16, 18]]) {
    svg.append("rect").attr("x", x(a)).attr("width", x(b) - x(a)).attr("y", m.top - 4)
      .attr("height", height - m.bottom - m.top + 4).attr("fill", theme.grid).attr("opacity", 0.6);
    svg.append("text").attr("class", "annotation").attr("x", x((a + b) / 2)).attr("y", m.top - 8)
      .attr("text-anchor", "middle").text("rush");
  }
  svg.append("g").selectAll("line").data(ROWS).join("line")
    .attr("x1", x(0)).attr("x2", x(24))
    .attr("y1", (r) => y(r[0]) + y.bandwidth() / 2).attr("y2", (r) => y(r[0]) + y.bandwidth() / 2)
    .attr("stroke", theme.context).attr("stroke-width", 1);
  svg.append("g").selectAll("text").data(ROWS).join("text")
    .attr("x", m.left - 8).attr("y", (r) => y(r[0]) + y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("text-anchor", "end").attr("fill", theme.ink).style("font-size", "12px")
    .text((r) => (narrow ? r[1].replace(" bridge", "") : r[1]));

  // The four lock bridges overlap, so their marks are translucent; the two road
  // bridges are the signal.
  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", (d) => x(d.start_hour)).attr("width", (d) => Math.max(2, x(d.end_hour) - x(d.start_hour)))
    .attr("y", (d) => y(d.crossing)).attr("height", y.bandwidth()).attr("rx", 1)
    .attr("fill", (d) => (d.crossing === "terneuzen_locks" ? theme.context : theme.signal))
    .attr("fill-opacity", (d) => (d.crossing === "terneuzen_locks" ? 0.55 : 0.9))
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${label[d.crossing]}</strong>`
      + `Open ${t(d.start_hour)}–${t(d.end_hour)}`))
    .on("pointerleave", () => tooltip.hide());

  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 6, 12, 18, 24] : d3.range(0, 25, 3))
      .tickSize(0).tickPadding(8).tickFormat((h) => `${String(h % 24).padStart(2, "0")}:00`));

  return [svg.node(), table(data, [
    { key: "crossing", label: "Where", format: (v) => label[v] },
    { key: "start_hour", label: "Opens", format: t },
    { key: "end_hour", label: "Closes", format: t },
  ])];
}

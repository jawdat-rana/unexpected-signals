// Share of General Assembly seats left empty on the average recorded vote, per
// regular session since 1946. Grey bars, the 2025–26 session in red.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 260 : 320;
  const m = { top: 30, right: 8, bottom: 26, left: 34 };
  const x = d3.scaleBand(data.map((d) => d.start_year), [m.left, width - m.right]).paddingInner(0.2);
  const y = d3.scaleLinear([0, 20], [height - m.bottom, m.top]);
  const last = data[data.length - 1];
  const peak = data.reduce((a, b) => (b.empty_share > a.empty_share ? b : a));

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", `Bar chart of the share of General Assembly seats left empty on the average recorded vote, per session from 1946 to 2025. It rises from about 5 percent in the 1950s to a peak of ${peak.empty_share} percent in ${peak.label} and is ${last.empty_share} percent in ${last.label}, about ${Math.round(last.empty_avg)} of 193 seats.`);

  svg.append("g").selectAll("line").data([5, 10, 15, 20]).join("line")
    .attr("x1", m.left).attr("x2", width - m.right).attr("y1", y).attr("y2", y).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 5, 10, 15, 20]).tickFormat((d) => `${d}%`).tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(data.map((d) => d.start_year).filter((v) => v % (narrow ? 20 : 10) === 0)).tickSize(0))
    .call((g) => g.select(".domain").attr("stroke", theme.rule)).attr("color", theme.muted);

  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", (d) => x(d.start_year)).attr("width", x.bandwidth())
    .attr("y", (d) => y(d.empty_share)).attr("height", (d) => y(0) - y(d.empty_share))
    .attr("fill", (d) => (d === last ? theme.signal : theme.context))
    .on("pointerenter pointermove", (event, d) => tooltip.show(event, `<strong>Session ${d.session} (${d.label})</strong>`
      + `${d.empty_avg} of ${d.members} seats empty on the average vote (${d.empty_share}%)<br>`
      + `${d.votes} recorded votes`))
    .on("pointerleave", () => tooltip.hide());

  const note = svg.append("g").style("pointer-events", "none");
  note.append("text").attr("x", x(peak.start_year) + x.bandwidth() / 2).attr("y", y(peak.empty_share) - 6)
    .attr("text-anchor", "middle").attr("fill", theme.ink2)
    .text(narrow ? `${peak.start_year}: ${Math.round(peak.empty_avg)} seats` : `${peak.label}: ${Math.round(peak.empty_avg)} of ${peak.members} seats empty`);
  note.append("text").attr("class", "label-strong").attr("x", x(last.start_year) + x.bandwidth()).attr("y", y(last.empty_share) - 6)
    .attr("text-anchor", "end").attr("fill", theme.signal)
    .text(`2025–26: ${Math.round(last.empty_avg)} of 193`);

  return [svg.node(), table([...data].reverse(), [
    { key: "label", label: "Session" },
    { key: "votes", label: "Recorded votes" },
    { key: "members", label: "Members" },
    { key: "empty_avg", label: "Empty seats per vote" },
    { key: "empty_share", label: "Empty (%)" },
  ])];
}

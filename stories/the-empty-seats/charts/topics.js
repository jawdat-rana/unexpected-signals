// Recurring General Assembly resolutions, 2015 on: empty seats on the average
// recorded vote on each, against the typical vote of the same sessions.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const rows = [...data].sort((a, b) => b.empty_avg - a.empty_avg);
  const bar = narrow ? 40 : 28;
  const m = { top: 26, right: 40, bottom: 8, left: narrow ? 8 : 250 };
  const height = m.top + m.bottom + rows.length * bar;
  const x = d3.scaleLinear([0, 65], [m.left, width - m.right]);
  const y = d3.scaleBand(rows.map((d) => d.topic), [m.top, height - m.bottom]).padding(0.28);
  const typical = d3.mean(rows, (d) => d.session_avg);
  const barTop = (d) => y(d.topic) + (narrow ? y.bandwidth() * 0.45 : 0);
  const barH = narrow ? y.bandwidth() * 0.55 : y.bandwidth();

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", `Bar chart of empty seats on the average recorded vote on eleven recurring resolutions since 2015, against about ${Math.round(typical)} on a typical vote. Most empty: the situation in Afghanistan, 62; financing the UN force in Lebanon, 51; Crimea, 47; the Law of the Sea, 46. Fullest: ending the US embargo on Cuba, 3.`);

  const fill = (d) => (d.empty_avg >= 2 * d.session_avg ? theme.signal : theme.context);
  svg.append("g").selectAll("rect").data(rows).join("rect")
    .attr("x", x(0)).attr("y", barTop).attr("height", barH)
    .attr("width", (d) => x(d.empty_avg) - x(0)).attr("rx", 2).attr("fill", fill);
  svg.append("g").selectAll("text").data(rows).join("text")
    .attr("x", narrow ? m.left : m.left - 8).attr("y", (d) => (narrow ? y(d.topic) + 6 : y(d.topic) + y.bandwidth() / 2))
    .attr("dy", "0.32em").attr("text-anchor", narrow ? "start" : "end").style("font-size", narrow ? "12px" : null)
    .text((d) => d.topic);
  svg.append("g").selectAll("text").data(rows).join("text")
    .attr("x", (d) => x(d.empty_avg) + 5).attr("y", (d) => barTop(d) + barH / 2).attr("dy", "0.32em")
    .attr("class", (d) => (fill(d) === theme.signal ? "label-strong" : null)).text((d) => Math.round(d.empty_avg));

  svg.append("line").attr("x1", x(typical)).attr("x2", x(typical)).attr("y1", m.top - 4).attr("y2", height - m.bottom)
    .attr("stroke", theme.ink).attr("stroke-dasharray", "3 3");
  svg.append("text").attr("x", x(typical) + 4).attr("y", m.top - 10).attr("fill", theme.ink2).style("font-size", "12px")
    .text(`A typical vote: ${Math.round(typical)} empty seats`);

  svg.append("g").selectAll("rect").data(rows).join("rect")
    .attr("x", 0).attr("width", width).attr("y", (d) => y(d.topic) - (y.step() - y.bandwidth()) / 2)
    .attr("height", y.step()).attr("fill", "transparent")
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${tooltip.esc(d.topic)}</strong>`
      + `${d.empty_avg} empty seats on the average of ${d.votes} recorded votes (${d.first}–${d.last})<br>`
      + `Typical vote in the same sessions: ${d.session_avg}`))
    .on("pointerleave", () => tooltip.hide());

  return [svg.node(), table(rows, [
    { key: "topic", label: "Resolution" },
    { key: "votes", label: "Recorded votes" },
    { key: "empty_avg", label: "Empty seats (average)" },
    { key: "session_avg", label: "Typical vote, same sessions" },
  ])];
}

// The gold held in the world's official reserves, per month, as one red area.
// "Everything else" is in the tooltip and table: it barely moves, and stacking
// it underneath would flatten the gold layer into a thin band.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const height = Math.max(240, Math.min(360, width * 0.5));
  const m = { top: 30, right: 16, bottom: 28, left: 40 };
  const x = d3.scaleUtc(d3.extent(data, (d) => d.month), [m.left, width - m.right]);
  const y = d3.scaleLinear([0, d3.max(data, (d) => d.gold_bn) * 1.12], [height - m.bottom, m.top]).nice();
  const tn = (v) => `$${(v / 1000).toFixed(2)} trillion`;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Area chart: the gold in 70 economies' official reserves rose from $1.35 trillion in January 2024 to $3.52 trillion in February 2026, then fell to $2.69 trillion in October 2026.");
  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(5).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(5).tickSize(0).tickPadding(8).tickFormat((v) => v / 1000));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).ticks(width < 500 ? 4 : 8).tickSizeOuter(0));
  svg.append("text").attr("x", m.left - 34).attr("y", m.top - 16).text("US$ trillion");

  svg.append("path").datum(data).attr("fill", theme.signal)
    .attr("d", d3.area((d) => x(d.month), y(0), (d) => y(d.gold_bn)).curve(d3.curveMonotoneX));

  const peak = d3.greatest(data, (d) => d.gold_bn);
  const px = x(peak.month);
  const left = px > width * 0.6;
  svg.append("text").attr("class", "annotation label-strong")
    .attr("x", px + (left ? -8 : 8)).attr("y", y(peak.gold_bn) - 8)
    .attr("text-anchor", left ? "end" : "start")
    .text(`Peak: ${tn(peak.gold_bn)}, ${d3.utcFormat("%B %Y")(peak.month)}`);

  const focus = svg.append("g").style("display", "none");
  focus.append("line").attr("stroke", theme.ink).attr("y1", m.top).attr("y2", height - m.bottom);
  const month = d3.utcFormat("%B %Y");
  svg.append("rect").attr("x", m.left).attr("y", m.top)
    .attr("width", width - m.left - m.right).attr("height", height - m.top - m.bottom)
    .attr("fill", "transparent")
    .on("pointerleave", () => { focus.style("display", "none"); tooltip.hide(); })
    .on("pointermove", (event) => {
      const i = d3.bisectCenter(data.map((d) => d.month), x.invert(d3.pointer(event)[0]));
      const d = data[i];
      focus.style("display", null).attr("transform", `translate(${x(d.month)},0)`);
      tooltip.show(event, `<strong>${month(d.month)}</strong>Gold ${tn(d.gold_bn)}<br>Everything else ${tn(d.other_bn)}`);
    });

  return [svg.node(), table(data, [
    { key: "month", label: "Month", format: month },
    { key: "gold_bn", label: "Gold (US$ bn)" },
    { key: "other_bn", label: "Everything else (US$ bn)" },
  ])];
}

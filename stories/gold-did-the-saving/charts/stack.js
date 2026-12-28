// Monthly reserves as two stacked areas: everything else (grey) and gold (red).
// Used for the world total and for Jordan; the CSV decides which.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const height = Math.max(260, Math.min(380, width * 0.55));
  const m = { top: 30, right: 16, bottom: 28, left: 46 };
  const total = (d) => d.gold_bn + d.other_bn;
  const big = d3.max(data, total) > 1000;
  const unit = big ? 1000 : 1; // world in trillions, Jordan in billions
  const fmt = (v) => (big ? `$${(v / 1000).toFixed(2)}tn` : `$${v.toFixed(1)}bn`);

  const x = d3.scaleUtc(d3.extent(data, (d) => d.month), [m.left, width - m.right]);
  const y = d3.scaleLinear([0, d3.max(data, total) * 1.08], [height - m.bottom, m.top]).nice();

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Stacked area chart of official reserves by month: gold on top of all other reserve assets. The gold layer swells through 2025, peaks in early 2026 and then shrinks.");

  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(5).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(5).tickSize(0).tickPadding(8).tickFormat((v) => v / unit));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).ticks(width < 500 ? 4 : 8).tickSizeOuter(0));
  svg.append("text").attr("x", m.left - 40).attr("y", m.top - 16).text(big ? "US$ trillion" : "US$ billion");

  const other = d3.area((d) => x(d.month), y(0), (d) => y(d.other_bn)).curve(d3.curveMonotoneX);
  const gold = d3.area((d) => x(d.month), (d) => y(d.other_bn), (d) => y(total(d))).curve(d3.curveMonotoneX);
  svg.append("path").datum(data).attr("fill", theme.context).attr("d", other);
  svg.append("path").datum(data).attr("fill", theme.signal).attr("d", gold);

  const last = data[data.length - 1];
  const lx = x(last.month) - 6;
  svg.append("text").attr("class", "label-strong").attr("x", lx).attr("text-anchor", "end")
    .attr("y", (y(last.other_bn) + y(total(last))) / 2).attr("dy", "0.35em")
    .style("fill", theme.paper).text("Gold");
  svg.append("text").attr("x", lx).attr("text-anchor", "end")
    .attr("y", (y(0) + y(last.other_bn)) / 2).attr("dy", "0.35em")
    .attr("fill", theme.ink).text("Everything else");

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
      const tonnes = d.tonnes ? `<br>${d.tonnes.toFixed(1)} tonnes of gold` : "";
      tooltip.show(event, `<strong>${month(d.month)}</strong>Gold ${fmt(d.gold_bn)}<br>Everything else ${fmt(d.other_bn)}${tonnes}`);
    });

  const cols = [
    { key: "month", label: "Month", format: month },
    { key: "gold_bn", label: "Gold (US$ bn)" },
    { key: "other_bn", label: "Everything else (US$ bn)" },
  ];
  if (data[0].tonnes !== undefined) cols.push({ key: "tonnes", label: "Gold (tonnes)" });
  return [svg.node(), table(data, cols)];
}

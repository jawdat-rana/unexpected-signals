// An average daytime Botlekbrug opening, seen by the traffic sensors: traffic
// on the bridge lanes and in the Botlektunnel as a share of normal for that
// hour, by minutes after NDW reports the opening.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 260 : 320;
  const m = { top: 24, right: 16, bottom: 34, left: 44 };
  const x = d3.scaleLinear([-15, 40], [m.left, width - m.right]);
  const y = d3.scaleLinear([0, 180], [height - m.bottom, m.top]);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Line chart. About five minutes after NDW reports a Botlekbrug opening, traffic on the bridge lanes falls to almost nothing for about ten minutes, then rises to about 1.7 times normal while the queue clears. Traffic in the Botlektunnel stays close to normal.");

  // The stretch when the bridge lanes carry under half their normal traffic.
  const shut = data.filter((d) => d.bridge_pct < 50);
  if (shut.length) {
    const a = d3.min(shut, (d) => d.minute) - 1.25, b = d3.max(shut, (d) => d.minute) + 1.25;
    svg.append("rect").attr("x", x(a)).attr("width", x(b) - x(a)).attr("y", m.top)
      .attr("height", height - m.bottom - m.top).attr("fill", theme.grid).attr("opacity", 0.7);
    svg.append("text").attr("x", (x(a) + x(b)) / 2).attr("y", m.top - 8).attr("text-anchor", "middle")
      .attr("font-size", 12).attr("fill", theme.muted).text("Barriers down");
  }
  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 50, 100, 150]).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 50, 100, 150]).tickSize(0).tickPadding(6).tickFormat((v) => `${v}%`));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [-10, 0, 10, 20, 30] : [-15, -10, -5, 0, 5, 10, 15, 20, 25, 30, 35, 40])
      .tickSize(0).tickPadding(8).tickFormat((v) => (v === 0 ? "Reported" : `${v > 0 ? "+" : ""}${v} min`)));
  svg.append("line").attr("x1", m.left).attr("x2", width - m.right).attr("y1", y(100)).attr("y2", y(100)).attr("stroke", theme.muted).attr("stroke-dasharray", "3 3");
  svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.top).attr("y2", height - m.bottom)
    .attr("stroke", theme.muted).attr("stroke-width", 1);

  const line = (key) => d3.line().x((d) => x(d.minute)).y((d) => y(d[key])).curve(d3.curveMonotoneX)(data);
  svg.append("path").attr("d", line("tunnel_pct")).attr("fill", "none").attr("stroke", theme.context).attr("stroke-width", 2.5);
  svg.append("path").attr("d", line("bridge_pct")).attr("fill", "none").attr("stroke", theme.signal).attr("stroke-width", 3);

  const last = data[data.length - 1];
  if (!narrow) {
    svg.append("text").attr("x", x(last.minute) - 4).attr("y", y(last.tunnel_pct) - 8).attr("text-anchor", "end")
      .attr("font-size", 12).attr("fill", theme.muted).text("Tunnel");
  }
  const peak = data.reduce((p, d) => (d.minute > 10 && d.bridge_pct > p.bridge_pct ? d : p), data[0]);
  svg.append("text").attr("x", x(peak.minute) + 6).attr("y", y(peak.bridge_pct) - 4)
    .attr("font-size", 12).attr("fill", theme.signal).text("Queue clears");

  svg.append("g").selectAll("circle").data(data).join("circle")
    .attr("cx", (d) => x(d.minute)).attr("cy", (d) => y(d.bridge_pct)).attr("r", 9).attr("fill", "transparent")
    .on("pointermove", (event, d) => tooltip.show(event,
      `<strong>${d.minute > 0 ? "+" : ""}${d.minute} min</strong>Bridge lanes: ${d.bridge_pct}% of normal<br>Tunnel: ${d.tunnel_pct}% of normal`))
    .on("pointerleave", () => tooltip.hide());

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 16px;margin:0 0 6px;font-size:13px;color:var(--ink-2)";
  const sw = (c) => `<svg width="16" height="10" aria-hidden="true"><rect y="3" width="16" height="4" rx="2" fill="${c}"/></svg>`;
  key.innerHTML = `<span style="display:inline-flex;gap:6px;align-items:center">${sw(theme.signal)}Bridge lanes</span>`
    + `<span style="display:inline-flex;gap:6px;align-items:center">${sw(theme.context)}Botlektunnel (A15 main lanes)</span>`;

  return [key, svg.node(), table(data, [
    { key: "minute", label: "Minutes after NDW's report" },
    { key: "bridge_pct", label: "Bridge lanes, % of normal" },
    { key: "tunnel_pct", label: "Tunnel, % of normal" },
    { key: "snapshots", label: "Snapshots" },
  ])];
}

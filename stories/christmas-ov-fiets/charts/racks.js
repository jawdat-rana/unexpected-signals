// Bikes waiting in OV-fiets racks across the country, every hour from
// 24 November. Weekdays dig deep troughs; the school holidays are shaded and
// drawn in the signal colour. Gaps are hours the feed didn't move.

const HOLIDAY_START = new Date(2026, 11, 19);

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 260 : 320;
  const m = { top: 26, right: 12, bottom: 26, left: 48 };
  const rows = data.map((d) => ({ t: d.t instanceof Date ? d.t : new Date(d.t), racks: d.racks }));
  const x = d3.scaleTime(d3.extent(rows, (d) => d.t), [m.left, width - m.right]);
  const y = d3.scaleLinear([0, 16000], [height - m.bottom, m.top]);
  const fmt = d3.format(",");
  const when = d3.timeFormat("%a %-d %b, %H:00");

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Line chart of OV-fiets bikes in racks nationwide, every hour. On weekdays the number falls from about 14,000 at night to between 2,500 and 8,000 in the day; at weekends it hardly moves. The Christmas holidays are shaded. On 31 December the racks empty in the evening and refill on New Year's Day.");

  const end = x.domain()[1];
  if (end > HOLIDAY_START) {
    svg.append("rect").attr("x", x(HOLIDAY_START)).attr("width", x(end) - x(HOLIDAY_START))
      .attr("y", m.top).attr("height", height - m.top - m.bottom).attr("fill", theme.grid).attr("opacity", 0.6);
    svg.append("text").attr("class", "annotation").attr("x", x(HOLIDAY_START) + 4).attr("y", m.top - 8)
      .text("School holidays");
  }

  svg.append("g").attr("class", "grid").selectAll("line").data([4000, 8000, 12000, 16000]).join("line")
    .attr("x1", m.left).attr("x2", width - m.right).attr("y1", y).attr("y2", y).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 4000, 8000, 12000, 16000]).tickFormat((v) => (v ? `${v / 1000}k` : "0")).tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).ticks(narrow ? 4 : 8).tickFormat(d3.timeFormat("%-d %b")).tickSize(0).tickPadding(8))
    .call((g) => g.select(".domain").attr("stroke", theme.rule)).attr("color", theme.muted);

  const line = d3.line().defined((d) => d.racks != null).x((d) => x(d.t)).y((d) => y(d.racks));
  svg.append("path").attr("d", line(rows.filter((d) => d.t <= HOLIDAY_START)))
    .attr("fill", "none").attr("stroke", theme.context).attr("stroke-width", 1.5);
  svg.append("path").attr("d", line(rows.filter((d) => d.t >= HOLIDAY_START)))
    .attr("fill", "none").attr("stroke", theme.signal).attr("stroke-width", 1.75);

  // Name the hole in the line, so nobody reads it as zero bikes.
  const gap = rows.filter((d) => d.racks == null);
  if (gap.length > 12) {
    const mid = gap[Math.floor(gap.length / 2)].t;
    svg.append("text").attr("class", "annotation").attr("x", x(mid)).attr("y", y(15000))
      .attr("text-anchor", "middle").text(narrow ? "no data" : "feed froze");
  }

  const bisect = d3.bisector((d) => d.t).center;
  const dot = svg.append("circle").attr("r", 3.5).attr("fill", theme.ink).attr("display", "none");
  svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", width - m.left - m.right)
    .attr("height", height - m.top - m.bottom).attr("fill", "transparent")
    .on("pointermove", (event) => {
      const d = rows[bisect(rows, x.invert(d3.pointer(event)[0]))];
      if (!d || d.racks == null) { dot.attr("display", "none"); tooltip.hide(); return; }
      dot.attr("display", null).attr("cx", x(d.t)).attr("cy", y(d.racks));
      tooltip.show(event, `<strong>${when(d.t)}</strong>${fmt(d.racks)} bikes in racks`);
    })
    .on("pointerleave", () => { dot.attr("display", "none"); tooltip.hide(); });

  return [svg.node(), table(rows.filter((d) => d.t.getHours() === 12 || d.t.getHours() === 4), [
    { key: "t", label: "Time", format: when },
    { key: "racks", label: "Bikes in racks", format: (v) => (v == null ? "no data" : fmt(v)) },
  ])];
}

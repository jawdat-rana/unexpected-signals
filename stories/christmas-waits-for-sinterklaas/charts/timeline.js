// Christmas songs in Apple Music's top 100, every saved snapshot, one panel per
// country. The Dutch panel also shows the Sinterklaas songs.

const ORDER = ["Netherlands", "Belgium", "Germany", "United Kingdom", "United States"];

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const panel = narrow ? 92 : 104;
  const m = { top: 10, right: 12, bottom: 26, left: narrow ? 30 : 34 };
  const gap = 30;
  const height = m.top + m.bottom + ORDER.length * (panel + gap) - gap;
  const x = d3.scaleTime(d3.extent(data, (d) => d.time), [m.left, width - m.right]);
  const y = d3.scaleLinear([0, 100], [panel, 0]);
  const byCountry = d3.group(data, (d) => d.country);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Five line charts of Christmas songs in Apple Music's top 100 from 23 November to 21 December 2026. Germany and the UK start high and pass 70, the US stays below 52, Belgium stays low with spikes on Sundays, and the Netherlands stays below 33 until the Sinterklaas songs spike on 5 December, then jumps above 60 the next day.");

  const sundays = d3.timeDay.range(x.domain()[0], x.domain()[1]).filter((d) => d.getDay() === 0);
  const fmt = d3.timeFormat("%a %-d %b, %H:%M");

  ORDER.forEach((country, i) => {
    const rows = byCountry.get(country) ?? [];
    const g = svg.append("g").attr("transform", `translate(0,${m.top + i * (panel + gap)})`);
    // Sundays shaded.
    g.append("g").selectAll("rect").data(sundays).join("rect")
      .attr("x", (d) => x(d)).attr("width", (d) => x(d3.timeDay.offset(d, 1)) - x(d))
      .attr("y", 0).attr("height", panel).attr("fill", theme.grid).attr("opacity", 0.5);
    g.append("g").selectAll("line").data([0, 50, 100]).join("line")
      .attr("x1", m.left).attr("x2", width - m.right).attr("y1", y).attr("y2", y)
      .attr("stroke", theme.grid);
    g.append("g").selectAll("text").data([0, 50, 100]).join("text")
      .attr("x", m.left - 6).attr("y", y).attr("dy", "0.32em").attr("text-anchor", "end")
      .attr("fill", theme.muted).style("font-size", "11px").text((d) => d);
    g.append("text").attr("x", m.left + 4).attr("y", 12).attr("class", "label-strong").text(country);

    const line = (key) => d3.line().x((d) => x(d.time)).y((d) => y(d[key])).curve(d3.curveMonotoneX)(rows);
    if (country === "Netherlands") {
      g.append("path").attr("d", line("stnicholas")).attr("fill", "none")
        .attr("stroke", theme.categorical[1]).attr("stroke-width", 2);
      const peak = d3.greatest(rows, (d) => d.stnicholas);
      g.append("text").attr("x", x(peak.time) - 6).attr("y", y(peak.stnicholas)).attr("dy", "0.32em")
        .attr("text-anchor", "end").attr("fill", theme.categorical[1]).style("font-size", "12px")
        .text(narrow ? "Sinterklaas" : "Sinterklaas songs");
    }
    g.append("path").attr("d", line("christmas")).attr("fill", "none")
      .attr("stroke", theme.signal).attr("stroke-width", 2);

    g.append("rect").attr("x", m.left).attr("width", width - m.left - m.right).attr("height", panel)
      .attr("fill", "transparent")
      .on("pointermove", (event) => {
        const t = x.invert(d3.pointer(event)[0]);
        const d = rows[d3.bisector((r) => r.time).center(rows, t)];
        if (!d) return;
        tooltip.show(event, `<strong>${tooltip.esc(country)}</strong>${fmt(d.time)} (Amsterdam time)<br>`
          + `${d.christmas} Christmas songs in the top 100`
          + (d.stnicholas ? `<br>${d.stnicholas} Sinterklaas or Nikolaus songs` : ""));
      })
      .on("pointerleave", () => tooltip.hide());
  });

  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).ticks(narrow ? d3.timeWeek.every(1) : d3.timeDay.every(4))
      .tickFormat(d3.timeFormat("%-d %b")).tickSize(0).tickPadding(8));

  const last = ORDER.map((c) => byCountry.get(c)).filter(Boolean)
    .flatMap((rows) => rows.filter((d) => d.time.getHours() === 0));
  return [svg.node(), table(last, [
    { key: "country", label: "Country" },
    { key: "time", label: "Snapshot (Amsterdam time)", format: d3.timeFormat("%-d %b %H:%M") },
    { key: "christmas", label: "Christmas songs" },
    { key: "stnicholas", label: "Sinterklaas / Nikolaus songs" },
  ])];
}

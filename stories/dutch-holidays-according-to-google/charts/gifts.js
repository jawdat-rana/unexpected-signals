// Gift searches in November and December, Sinterklaas against Christmas, on one
// Google Trends scale (all spellings summed). Christmas grew; Sinterklaas didn't.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 260 : 300;
  const m = { top: 20, right: narrow ? 14 : 130, bottom: 28, left: 36 };
  const x = d3.scaleLinear(d3.extent(data, (d) => d.year), [m.left, width - m.right]);
  const y = d3.scaleLinear([0, d3.max(data, (d) => d.christmas)], [height - m.bottom, m.top]).nice();
  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Christmas gift searches nearly doubled between 2016 and 2020 and stayed well above that level since; Sinterklaas gift searches stayed roughly flat.");

  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(6));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).ticks(narrow ? 5 : 10).tickFormat(d3.format("d")).tickSize(0).tickPadding(8));

  const series = [
    { key: "christmas", label: "Christmas gifts", color: theme.signal, w: 2.5 },
    { key: "sinterklaas", label: "Sinterklaas gifts", color: theme.ink, w: 2 },
  ];
  for (const s of series) {
    svg.append("path").datum(data).attr("fill", "none").attr("stroke", s.color).attr("stroke-width", s.w)
      .attr("d", d3.line((d) => x(d.year), (d) => y(d[s.key])));
    svg.append("g").selectAll("circle").data(data).join("circle")
      .attr("cx", (d) => x(d.year)).attr("cy", (d) => y(d[s.key])).attr("r", 3).attr("fill", s.color);
    const last = data[data.length - 1];
    svg.append("text").attr("class", s.key === "christmas" ? "label-strong" : "annotation")
      .attr("x", narrow ? x(last.year) : x(last.year) + 8).attr("y", narrow ? y(last[s.key]) - 12 : y(last[s.key]))
      .attr("text-anchor", narrow ? "end" : "start").attr("dy", "0.35em").text(s.label);
  }
  svg.append("text").attr("class", "annotation").attr("x", x(2020)).attr("y", y(data.find((d) => d.year === 2020).christmas) - 10)
    .attr("text-anchor", "middle").text("2020: the lockdown Christmas");

  svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", width - m.left - m.right)
    .attr("height", height - m.top - m.bottom).attr("fill", "transparent")
    .on("pointerleave", () => tooltip.hide())
    .on("pointermove", (event) => {
      const year = Math.round(x.invert(d3.pointer(event)[0]));
      const d = data.find((r) => r.year === year);
      if (!d) return;
      tooltip.show(event, `<strong>${year}</strong><br>Christmas gifts: ${d.christmas}<br>Sinterklaas gifts: ${d.sinterklaas}<br>
        ${Math.round(d.ratio * 100)} Sinterklaas searches per 100 Christmas ones`);
    });

  return [svg.node(), table(data, [
    { key: "year", label: "Year" },
    { key: "sinterklaas", label: "Sinterklaas gifts" },
    { key: "christmas", label: "Christmas gifts" },
    { key: "ratio", label: "Sinterklaas per 100 Christmas", format: (v) => Math.round(v * 100) },
  ])];
}

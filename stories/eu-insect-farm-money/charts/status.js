// Horizontal bars: EU money awarded to insect farms, by what has happened to the firm since.
// Confirmed failures in the signal colour, the unclear Syklus case in the second colour.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const rowH = narrow ? 56 : 40;
  const m = { top: 8, right: 110, bottom: 8, left: narrow ? 8 : 300 };
  const height = m.top + m.bottom + data.length * rowH;
  const x = d3.scaleLinear([0, d3.max(data, (d) => d.eur_million)], [m.left, width - m.right]);
  const band = d3.scaleBand(data.map((d) => d.status), [m.top, height - m.bottom]).padding(0.3);
  // On phones the label sits above its bar; the bar takes the lower part of the row.
  const barH = narrow ? 18 : band.bandwidth();
  const barY = (d) => (narrow ? m.top + data.indexOf(d) * rowH + 22 : band(d.status));
  const labelY = (d) => (narrow ? m.top + data.indexOf(d) * rowH + 14 : band(d.status) + barH / 2);
  const colour = (d) => (d.group === "failed" ? theme.signal : d.group === "unclear" ? theme.categorical[1] : theme.context);
  const eur = (v) => `€${d3.format(".1f")(v)}M`;
  const pct = d3.format(".0%");

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width);

  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", x(0)).attr("y", barY)
    .attr("width", (d) => x(d.eur_million) - x(0)).attr("height", barH).attr("rx", 1.5)
    .attr("fill", colour)
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${tooltip.esc(d.status)}</strong>${eur(d.eur_million)}, ${pct(d.share)} of €62.6M`))
    .on("pointerleave", () => tooltip.hide());

  svg.append("g").selectAll("text").data(data).join("text")
    .attr("class", "label")
    .attr("x", narrow ? x(0) : m.left - 10).attr("text-anchor", narrow ? "start" : "end")
    .attr("y", labelY).attr("dy", narrow ? 0 : "0.32em")
    .text((d) => d.status);

  svg.append("g").selectAll("text").data(data).join("text")
    .attr("class", (d) => (d.group === "context" ? "label" : "label-strong"))
    .attr("x", (d) => x(d.eur_million) + 6).attr("y", (d) => barY(d) + barH / 2).attr("dy", "0.32em")
    .text((d) => `${eur(d.eur_million)} · ${pct(d.share)}`);

  return [svg.node(), table(data, [
    { key: "status", label: "What happened to the firm" },
    { key: "eur_million", label: "EU money awarded (€ million)", format: d3.format(".1f") },
    { key: "share", label: "Share of €62.6M", format: pct },
  ])];
}

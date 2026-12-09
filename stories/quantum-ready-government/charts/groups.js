// Share of websites offering post-quantum key exchange, per kind of organisation.
// Banks and companies first as the yardstick, then government from central to local.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const m = { top: 8, right: 48, bottom: 8, left: narrow ? 150 : 190 };
  const row = 30;
  const height = m.top + m.bottom + row * data.length;
  const x = d3.scaleLinear([0, 100], [m.left, width - m.right]);
  const y = d3.scaleBand(data.map((d) => d.group), [m.top, height - m.bottom]).padding(0.25);
  const isGov = (d) => d.group !== "Bank" && d.group !== "Company";

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart: all banks and nine in ten big companies offer post-quantum key exchange on their websites, against 83% of central government websites and 22% of municipal websites.");

  svg.append("g").selectAll("rect.bg").data(data).join("rect")
    .attr("x", x(0)).attr("width", x(100) - x(0)).attr("y", (d) => y(d.group)).attr("height", y.bandwidth())
    .attr("fill", theme.paper2);
  svg.append("g").selectAll("rect.v").data(data).join("rect")
    .attr("x", x(0)).attr("width", (d) => x(d.share) - x(0)).attr("y", (d) => y(d.group)).attr("height", y.bandwidth())
    .attr("fill", (d) => (d.group === "Municipality" ? theme.signal : isGov(d) ? theme.ink2 : theme.context))
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${d.group}</strong>${d.ready} of ${d.reachable} websites ready (${d.share}%)`))
    .on("pointerleave", () => tooltip.hide());
  svg.append("g").selectAll("text.l").data(data).join("text")
    .attr("x", m.left - 8).attr("y", (d) => y(d.group) + y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("text-anchor", "end").attr("fill", theme.ink).text((d) => d.group);
  svg.append("g").selectAll("text.v").data(data).join("text")
    .attr("x", (d) => x(d.share) + 6).attr("y", (d) => y(d.group) + y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("fill", theme.muted).style("font-variant-numeric", "tabular-nums")
    .text((d) => `${Math.round(d.share)}%`);

  return [svg.node(), table(data, [
    { key: "group", label: "Organisations" },
    { key: "ready", label: "Ready" },
    { key: "reachable", label: "Websites checked" },
    { key: "share", label: "Share (%)" },
  ])];
}

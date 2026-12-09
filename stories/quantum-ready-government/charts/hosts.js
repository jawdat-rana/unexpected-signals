// Per hosting network: how many government websites it serves and how many of those
// offer post-quantum key exchange. Sorted by share ready, so the split is visible:
// some networks have nearly all sites ready, others none.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const rows = [...data].sort((a, b) => b.share - a.share || b.reachable - a.reachable);
  const narrow = width < 560;
  const m = { top: 24, right: 40, bottom: 8, left: narrow ? 140 : 190 };
  const row = 24;
  const height = m.top + m.bottom + row * rows.length;
  const x = d3.scaleLinear([0, d3.max(rows, (d) => d.reachable)], [m.left, width - m.right]);
  const y = d3.scaleBand(rows.map((d) => d.network), [m.top, height - m.bottom]).padding(0.2);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart of government websites per hosting network. On Cloudflare, Akamai, Google, Prolocation and Microsoft nearly all are ready; on several Dutch hosting companies and on Amazon almost none are.");

  svg.append("text").attr("x", m.left).attr("y", 12).attr("fill", theme.muted).attr("font-size", 12)
    .text("Government websites on this network: ready (red) and not ready (grey)");
  const g = svg.append("g").selectAll("g").data(rows).join("g")
    .attr("transform", (d) => `translate(0,${y(d.network)})`)
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${d.network}</strong>${d.ready} of ${d.reachable} websites ready (${d.share}%)`
      + (d.municipalities ? `<br>${d.municipalities} of them municipal` : "")))
    .on("pointerleave", () => tooltip.hide());
  g.append("rect").attr("x", x(0)).attr("width", (d) => x(d.reachable) - x(0)).attr("height", y.bandwidth())
    .attr("fill", theme.context);
  g.append("rect").attr("x", x(0)).attr("width", (d) => x(d.ready) - x(0)).attr("height", y.bandwidth())
    .attr("fill", theme.signal);
  g.append("text").attr("x", m.left - 8).attr("y", y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("text-anchor", "end").attr("fill", theme.ink).text((d) => d.network);
  g.append("text").attr("x", (d) => x(d.reachable) + 5).attr("y", y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("fill", theme.muted).style("font-variant-numeric", "tabular-nums")
    .text((d) => `${Math.round(d.share)}%`);

  return [svg.node(), table(rows, [
    { key: "network", label: "Hosting network" },
    { key: "ready", label: "Ready" },
    { key: "reachable", label: "Websites" },
    { key: "share", label: "Share (%)" },
    { key: "municipalities", label: "Of which municipal" },
  ])];
}

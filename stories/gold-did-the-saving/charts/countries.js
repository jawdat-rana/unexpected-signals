// Per emerging market: the 2025 change in reserves as % of end-2024 reserves,
// split into the gold price effect (red) and everything else (grey, can be
// negative). The dot is the net change.

const MIN_GOLD_PCT = 2; // show countries where gold price added at least this much

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const rows = data.filter((d) => d.gold_price_pct >= MIN_GOLD_PCT)
    .sort((a, b) => d3.descending(a.gold_price_pct, b.gold_price_pct));
  const narrow = width < 560;
  const m = { top: 26, right: 14, bottom: 8, left: narrow ? 96 : 130 };
  const row = narrow ? 22 : 24;
  const height = m.top + m.bottom + row * rows.length;
  const lo = d3.min(rows, (d) => Math.min(0, d.rest_pct));
  const hi = d3.max(rows, (d) => d.gold_price_pct + Math.max(0, d.rest_pct));
  const x = d3.scaleLinear([lo, hi], [m.left, width - m.right]).nice();
  const y = d3.scaleBand(rows.map((d) => d.country), [m.top, height - m.bottom]).padding(0.22);
  const falls = (d) => d.rest_pct < 0;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart per emerging market of the 2025 change in reserves. In Turkey, Egypt, the Philippines, Indonesia and Angola the gold price effect is positive while everything else is negative.");

  svg.append("g").attr("class", "grid").attr("transform", `translate(0,${m.top})`)
    .call(d3.axisTop(x).ticks(narrow ? 4 : 7).tickSize(-(height - m.top - m.bottom)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${m.top})`)
    .call(d3.axisTop(x).ticks(narrow ? 4 : 7).tickSize(0).tickPadding(6).tickFormat((v) => `${v > 0 ? "+" : ""}${v}%`));

  const g = svg.append("g").selectAll("g").data(rows).join("g")
    .attr("transform", (d) => `translate(0,${y(d.country)})`)
    .on("pointerenter pointermove", (event, d) => tooltip.show(event,
      `<strong>${d.country}</strong>Reserves ${d.change_bn >= 0 ? "+" : ""}$${d.change_bn.toFixed(1)}bn in 2025<br>` +
      `Gold price: +$${d.gold_price_bn.toFixed(1)}bn<br>Gold bought: ${d.gold_bought_bn >= 0 ? "+" : ""}$${d.gold_bought_bn.toFixed(1)}bn<br>` +
      `Everything else: ${d.other_bn >= 0 ? "+" : ""}$${d.other_bn.toFixed(1)}bn`))
    .on("pointerleave", () => tooltip.hide());
  // grey: everything else, from 0 (negative goes left) or stacked after the gold
  g.append("rect")
    .attr("x", (d) => (falls(d) ? x(d.rest_pct) : x(d.gold_price_pct)))
    .attr("width", (d) => Math.abs(x(d.rest_pct) - x(0)))
    .attr("height", y.bandwidth()).attr("fill", theme.context);
  g.append("rect").attr("x", x(0)).attr("width", (d) => x(d.gold_price_pct) - x(0))
    .attr("height", y.bandwidth()).attr("fill", theme.signal);
  g.append("circle").attr("cx", (d) => x(d.total_pct)).attr("cy", y.bandwidth() / 2).attr("r", 3.5)
    .attr("fill", theme.ink).attr("stroke", theme.paper).attr("stroke-width", 1.5);
  g.append("text").attr("x", m.left - 8).attr("y", y.bandwidth() / 2).attr("dy", "0.35em")
    .attr("text-anchor", "end").attr("fill", theme.ink)
    .attr("font-weight", (d) => (falls(d) ? 600 : null)).text((d) => d.country);
  svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.top).attr("y2", height - m.bottom)
    .attr("stroke", theme.ink);

  return [svg.node(), table(data, [
    { key: "country", label: "Country" },
    { key: "start_bn", label: "Reserves end-2024 (US$ bn)" },
    { key: "change_bn", label: "Change 2025 (US$ bn)" },
    { key: "gold_price_bn", label: "Gold price effect (US$ bn)" },
    { key: "gold_bought_bn", label: "Gold bought (US$ bn)" },
    { key: "other_bn", label: "Everything else (US$ bn)" },
    { key: "gold_share_end", label: "Gold share end-2025", format: (v) => `${Math.round(v * 100)}%` },
  ])];
}

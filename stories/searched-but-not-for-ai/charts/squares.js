// Every search that trended on Google in each country as one small square.
// Red: the search itself names AI. Red outline: the news Google linked to it was about AI.

const KINDS = [
  { key: "names_ai", label: "Search names AI" },
  { key: "ai_news", label: "News behind it was about AI" },
  { key: "nvidia", label: "About Nvidia" },
  { key: "other", label: "Everything else" },
];

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const countries = [...new Set(data.map((d) => d.country))];
  const size = width < 560 ? 4 : 5;
  const step = size + 1;
  const labelW = width < 560 ? 0 : 120;
  const perRow = Math.floor((width - labelW) / step);
  const fill = { names_ai: theme.signal, ai_news: theme.paper, nvidia: theme.context, other: theme.grid };
  const stroke = { names_ai: theme.signal, ai_news: theme.signal, nvidia: theme.context, other: theme.grid };

  const blocks = countries.map((country) => {
    const rows = data.filter((d) => d.country === country);
    const cells = KINDS.flatMap((k) => d3.range(+rows.find((r) => r.kind === k.key).searches).map(() => k.key));
    return { country, rows, cells, lines: Math.ceil(cells.length / perRow) };
  });
  const head = width < 560 ? 18 : 0;
  const legendH = 30;
  let yy = legendH;
  for (const b of blocks) { b.y = yy; yy += head + b.lines * step + 18; }
  const height = yy;

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Of about 11,500 searches that trended in five countries between 23 November and 7 December 2026, 41 named AI and 124 more were linked to AI news.");

  let lx = 0;
  for (const k of KINDS.slice(0, 3)) {
    const g = svg.append("g").attr("transform", `translate(${lx},10)`);
    g.append("rect").attr("width", 9).attr("height", 9).attr("y", -5).attr("fill", fill[k.key])
      .attr("stroke", stroke[k.key]).attr("stroke-width", 1.2);
    g.append("text").attr("x", 14).attr("dy", "0.35em").attr("fill", theme.ink).style("font-size", "12px").text(k.label);
    lx += 30 + k.label.length * 6.4;
    if (width < 560 && k.key === "ai_news") break;
  }

  for (const b of blocks) {
    const g = svg.append("g").attr("transform", `translate(0,${b.y})`);
    const named = +b.rows.find((r) => r.kind === "names_ai").searches;
    const news = +b.rows.find((r) => r.kind === "ai_news").searches;
    g.append("text").attr("x", 0).attr("y", head ? 10 : 8).attr("fill", theme.ink)
      .style("font-size", "12px").style("font-weight", 600).text(b.country);
    g.append("text").attr("x", 0).attr("y", head ? 10 : 24).attr("dx", head ? b.country.length * 7.5 + 6 : 0)
      .attr("fill", theme.muted).style("font-size", "11px").text(`${b.cells.length.toLocaleString("en")} searches`);
    g.append("g").attr("transform", `translate(${labelW},${head})`).selectAll("rect").data(b.cells).join("rect")
      .attr("x", (_, i) => (i % perRow) * step + 0.5).attr("y", (_, i) => Math.floor(i / perRow) * step + 0.5)
      .attr("width", size - 1).attr("height", size - 1)
      .attr("fill", (d) => fill[d]).attr("stroke", (d) => stroke[d]).attr("stroke-width", 1)
      .on("pointermove", (event) => tooltip.show(event, `<strong>${tooltip.esc(b.country)}</strong>`
        + `${b.cells.length.toLocaleString("en")} trending searches<br>${named} named AI, ${news} more were AI news`))
      .on("pointerleave", () => tooltip.hide());
  }

  return [svg.node(), table(data, [
    { key: "country", label: "Country" },
    { key: "kind", label: "Kind", format: (k) => KINDS.find((d) => d.key === k).label },
    { key: "searches", label: "Searches" },
    { key: "share", label: "Share", format: (v) => `${(v * 100).toFixed(1)}%` },
  ])];
}

// Share of people born in a country who live abroad, against GDP per head.
// Grey dots: countries with 1 million people or more. Red line: the median per
// income band. The poorest countries send the fewest people abroad.

const LABEL = new Set(["PAK", "IND", "NPL", "PHL", "TJK", "BIH", "NLD", "NER", "GTM", "USA", "CHN", "PSE"]);
const YMAX = 25; // a few countries above this sit on the top edge, marked with a triangle

export default function draw({ data, width, d3, theme, tooltip, table, el }) {
  const narrow = width < 560;
  const height = narrow ? 360 : 440;
  const m = { top: 24, right: 16, bottom: 36, left: 40 };
  const rows = data.filter((d) => d.gdp_pc_ppp > 0);
  const ymax = YMAX;
  const x = d3.scaleLog([800, 150000], [m.left, width - m.right]);
  const y = d3.scaleLinear([0, ymax], [height - m.bottom, m.top]);
  const r = d3.scaleSqrt([0, 1.5e9], [0, narrow ? 18 : 26]);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Scatter plot of the share of people living abroad against GDP per head. The median rises from about 2 percent in the poorest countries to 8 percent at 20 to 40 thousand dollars per head, then falls to about 4 percent in rich countries.");
  const xt = [1000, 2500, 5000, 10000, 20000, 40000, 80000];
  svg.append("g").selectAll("line").data(xt).join("line")
    .attr("x1", x).attr("x2", x).attr("y1", m.top).attr("y2", height - m.bottom).attr("stroke", theme.grid);
  svg.append("g").selectAll("line").data(y.ticks(5)).join("line")
    .attr("x1", m.left).attr("x2", width - m.right).attr("y1", y).attr("y2", y).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom + 4})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [1000, 5000, 20000, 80000] : xt)
      .tickFormat((d) => "$" + d3.format("~s")(d).replace("k", "k")).tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("g").attr("transform", `translate(${m.left - 6},0)`)
    .call(d3.axisLeft(y).ticks(5).tickFormat((d) => d + "%").tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("text").attr("x", width - m.right).attr("y", height - 2).attr("text-anchor", "end")
    .attr("fill", theme.muted).text("GDP per head, 2024 (PPP, log scale) →");
  svg.append("text").attr("x", m.left).attr("y", 12).attr("fill", theme.muted)
    .text("Share of people born there who live abroad");

  const over = rows.filter((d) => d.pct_abroad > ymax);
  svg.append("g").selectAll("path").data(over).join("path")
    .attr("transform", (d) => `translate(${x(d.gdp_pc_ppp)},${y(ymax) - 2})`)
    .attr("d", d3.symbol(d3.symbolTriangle, 40)).attr("fill", theme.muted);
  svg.append("g").selectAll("circle").data([...rows].filter((d) => d.pct_abroad <= ymax).sort((a, b) => b.population - a.population)).join("circle")
    .attr("cx", (d) => x(d.gdp_pc_ppp)).attr("cy", (d) => y(d.pct_abroad))
    .attr("r", (d) => Math.max(2.5, r(d.population))).attr("fill", theme.context).attr("fill-opacity", 0.55)
    .attr("stroke", theme.paper).attr("stroke-width", 0.6);

  // Median per income band, computed here from the same rows.
  const edges = [0, 2500, 5000, 10000, 20000, 40000, 80000, 1e9];
  const bands = edges.slice(0, -1).map((lo, i) => {
    const inBand = rows.filter((d) => d.gdp_pc_ppp >= lo && d.gdp_pc_ppp < edges[i + 1]);
    return { mid: Math.sqrt(Math.max(lo, 1000) * Math.min(edges[i + 1], 150000)),
      median: d3.median(inBand, (d) => d.pct_abroad), n: inBand.length };
  }).filter((b) => b.n >= 5);
  svg.append("path").datum(bands).attr("fill", "none").attr("stroke", theme.signal).attr("stroke-width", 3)
    .attr("d", d3.line((b) => x(b.mid), (b) => y(b.median)).curve(d3.curveMonotoneX));
  svg.append("g").selectAll("circle").data(bands).join("circle")
    .attr("cx", (b) => x(b.mid)).attr("cy", (b) => y(b.median)).attr("r", 4).attr("fill", theme.signal);
  const peak = bands.reduce((a, b) => (b.median > a.median ? b : a));
  svg.append("text").attr("x", x(peak.mid)).attr("y", y(peak.median) + 22).attr("text-anchor", "middle")
    .attr("class", "label-strong").attr("fill", theme.signal).text(`Median ${peak.median.toFixed(0)}%`);

  const labelled = rows.filter((d) => LABEL.has(d.iso3) && (!narrow || ["PAK", "IND", "NPL", "BIH", "NER"].includes(d.iso3)));
  svg.append("g").selectAll("text").data(labelled).join("text")
    .attr("x", (d) => x(d.gdp_pc_ppp) + Math.max(2.5, r(d.population)) + 3)
    .attr("y", (d) => y(Math.min(d.pct_abroad, ymax)) + (d.pct_abroad > ymax ? 6 : 0)).attr("dy", "0.32em").attr("fill", theme.ink)
    .attr("font-size", 12).text((d) => d.pct_abroad > ymax ? `${d.country} ${Math.round(d.pct_abroad)}%` : d.country);

  const pts = rows.map((d) => [x(d.gdp_pc_ppp), y(Math.min(d.pct_abroad, ymax)), d]);
  const delaunay = d3.Delaunay.from(pts, (p) => p[0], (p) => p[1]);
  svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", width - m.left - m.right)
    .attr("height", height - m.top - m.bottom).attr("fill", "transparent")
    .on("pointermove", (event) => {
      const [px, py] = d3.pointer(event);
      const d = pts[delaunay.find(px, py)][2];
      tooltip.show(event, `<strong>${tooltip.esc(d.country)}</strong>${d.pct_abroad.toFixed(1)}% live abroad`
        + ` (${d3.format(",.0f")(d.emigrants)} people)<br>GDP per head $${d3.format(",.0f")(d.gdp_pc_ppp)} (PPP)`);
    })
    .on("pointerleave", () => tooltip.hide());

  return [svg.node(), table([...rows].sort((a, b) => b.pct_abroad - a.pct_abroad), [
    { key: "country", label: "Country" },
    { key: "pct_abroad", label: "% living abroad", format: (v) => v.toFixed(1) },
    { key: "emigrants", label: "Living abroad", format: d3.format(",.0f") },
    { key: "gdp_pc_ppp", label: "GDP per head (PPP $)", format: d3.format(",.0f") },
  ])];
}

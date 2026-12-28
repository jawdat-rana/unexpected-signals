// Daily App Store rank of the big AI assistants and Meta's new Muse, one small panel per country.
// Rank 1 is at the top; the top 10 is shaded.

const APPS = ["Claude", "ChatGPT", "Gemini", "Muse"];
const COUNTRIES = ["Netherlands", "Belgium", "Germany", "United Kingdom", "United States"];
const MAX = 25;

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const rows = data.filter((d) => APPS.includes(d.app))
    .map((d) => ({ ...d, day: d.date instanceof Date ? d.date : d3.utcParse("%Y-%m-%d")(d.date), rank: +d.rank }));
  const colour = d3.scaleOrdinal(APPS, [...theme.categorical, theme.ink]);
  const cols = width < 560 ? 1 : width < 860 ? 2 : 3;
  const gap = 18;
  const pw = (width - gap * (cols - 1)) / cols;
  const ph = 150;
  const m = { top: 22, right: 46, bottom: 22, left: 26 };
  const nrows = Math.ceil(COUNTRIES.length / cols);
  const legendH = 26;
  const height = legendH + nrows * (ph + gap);
  const days = d3.extent(rows, (d) => d.day);
  const x = d3.scaleUtc(days, [m.left, pw - m.right]);
  const y = d3.scaleLinear([1, MAX], [m.top, ph - m.bottom]);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "In all five countries at least one AI assistant stayed in the App Store top 10 every day. Claude ranked about 3rd in the Netherlands, Belgium and Germany; ChatGPT about 4th to 5th in the UK and US. Meta's Muse went straight to 1st after launching: in the UK from 25 November, in the Netherlands, Belgium and Germany from 8 December. In the US it ranked 2nd or 3rd throughout.");

  // Legend.
  const lg = svg.append("g").attr("transform", "translate(0,12)");
  let lx = 0;
  for (const app of APPS) {
    const g = lg.append("g").attr("transform", `translate(${lx},0)`);
    g.append("rect").attr("width", 14).attr("height", 3).attr("y", -2).attr("fill", colour(app));
    g.append("text").attr("x", 19).attr("dy", "0.35em").attr("fill", theme.ink).style("font-size", "12px").text(app);
    lx += 30 + app.length * 7.5;
  }

  COUNTRIES.forEach((country, i) => {
    const g = svg.append("g").attr("transform",
      `translate(${(i % cols) * (pw + gap)},${legendH + Math.floor(i / cols) * (ph + gap)})`);
    const these = rows.filter((d) => d.country === country);
    g.append("text").attr("x", 0).attr("y", 12).attr("fill", theme.ink)
      .style("font-size", "13px").style("font-weight", 600).text(country);
    g.append("rect").attr("x", m.left).attr("width", pw - m.left - m.right).attr("y", y(1) - 4)
      .attr("height", y(10.5) - y(1) + 4).attr("fill", theme.grid).attr("opacity", 0.6);
    g.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
      .call(d3.axisLeft(y).tickValues([1, 10, 20]).tickSize(0).tickPadding(6));
    g.append("g").attr("class", "axis").attr("transform", `translate(0,${ph - m.bottom})`)
      .call(d3.axisBottom(x).ticks(3).tickSize(0).tickPadding(6).tickFormat(d3.utcFormat("%-d %b")));

    const ends = [];
    for (const app of APPS) {
      const line = these.filter((d) => d.app === app).sort((a, b) => a.day - b.day);
      g.append("path").datum(line).attr("fill", "none").attr("stroke", colour(app)).attr("stroke-width", 2)
        .attr("stroke-dasharray", app === "Muse" ? "4 3" : null)
        .attr("d", d3.line().defined((d) => d.rank <= MAX).x((d) => x(d.day)).y((d) => y(d.rank)));
      const last = line.at(-1);
      if (last && last.rank <= MAX) ends.push({ app, rank: last.rank, x: x(last.day), y: y(last.rank) });
      g.append("g").selectAll("circle").data(line.filter((d) => d.rank <= MAX)).join("circle")
        .attr("cx", (d) => x(d.day)).attr("cy", (d) => y(d.rank)).attr("r", 6).attr("fill", "transparent")
        .on("pointermove", (event, d) => tooltip.show(event,
          `<strong>${tooltip.esc(d.app)}, ${tooltip.esc(country)}</strong>${d3.utcFormat("%-d %B")(d.day)}: #${d.rank}<br>`
          + `<span class="muted">best #${d.best}, worst #${d.worst} that day</span>`))
        .on("pointerleave", () => tooltip.hide());
    }
    // End labels, nudged apart so they don't overlap.
    ends.sort((a, b) => a.y - b.y);
    ends.forEach((d, j) => { if (j > 0) d.y = Math.max(d.y, ends[j - 1].y + 11); });
    g.append("g").selectAll("text").data(ends).join("text")
      .attr("x", (d) => d.x + 4).attr("y", (d) => d.y).attr("dy", "0.35em")
      .attr("fill", (d) => colour(d.app)).style("font-size", "11px").text((d) => `#${Math.round(d.rank)}`);
  });

  return [svg.node(), table(rows, [
    { key: "country", label: "Country" },
    { key: "app", label: "App" },
    { key: "day", label: "Date", format: d3.utcFormat("%Y-%m-%d") },
    { key: "rank", label: "Median rank" },
    { key: "best", label: "Best" },
    { key: "worst", label: "Worst" },
  ])];
}

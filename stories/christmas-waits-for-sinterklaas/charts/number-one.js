// The number one song in Apple Music's top 100 at every saved snapshot, per
// country: Mariah Carey, Wham!, another Christmas song or not a Christmas song.

const ORDER = ["United States", "Germany", "United Kingdom", "Netherlands", "Belgium"];
const KINDS = ["Mariah Carey", "Wham!", "Other Christmas song", "Not a Christmas song"];

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const m = { top: 34, right: 12, bottom: 26, left: narrow ? 64 : 112 };
  const row = 30;
  const height = m.top + m.bottom + ORDER.length * row;
  const x = d3.scaleTime(d3.extent(data, (d) => d.time), [m.left, width - m.right]);
  const y = d3.scaleBand(ORDER, [m.top, height - m.bottom]).padding(0.22);
  const colour = d3.scaleOrdinal(KINDS, [theme.signal, theme.categorical[1], theme.categorical[2], theme.context]);
  const short = { "United States": "US", "United Kingdom": "UK", Netherlands: "NL", Germany: "DE", Belgium: "BE" };
  const fmt = d3.timeFormat("%a %-d %b, %H:%M");

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Strips showing the number one song at every snapshot. Mariah Carey takes the top spot in the US and Germany on 27 November and keeps it; Wham! takes the UK on 28 November and keeps it. In the Netherlands a non-Christmas song leads until the evening of 5 December, then Wham! and Mariah Carey share it. In Belgium a non-Christmas song leads most of the time.");

  // Legend.
  let lx = narrow ? 0 : m.left;
  const used = KINDS.filter((k) => data.some((d) => d.number_one === k));
  for (const k of used) {
    const g = svg.append("g").attr("transform", `translate(${lx},10)`);
    g.append("rect").attr("width", 10).attr("height", 10).attr("rx", 2).attr("fill", colour(k));
    const label = narrow && k === "Not a Christmas song" ? "Not Christmas" : narrow && k === "Other Christmas song" ? "Other" : k;
    g.append("text").attr("x", 14).attr("y", 9).attr("fill", theme.ink).style("font-size", "12px").text(label);
    lx += 14 + label.length * 6.4 + 14; // the chart is drawn detached, so text can't be measured
  }

  const byCountry = d3.group(data, (d) => d.country);
  for (const c of ORDER) {
    const rows = byCountry.get(c) ?? [];
    svg.append("text").attr("x", m.left - 8).attr("y", y(c) + y.bandwidth() / 2).attr("dy", "0.32em")
      .attr("text-anchor", "end").attr("fill", theme.ink).style("font-size", "12px").text(narrow ? short[c] : c);
    svg.append("g").selectAll("rect").data(rows).join("rect")
      .attr("x", (d) => x(d.time)).attr("width", (d, i) => Math.max(1, (rows[i + 1] ? x(rows[i + 1].time) : x(d.time) + 2) - x(d.time) + 0.5))
      .attr("y", y(c)).attr("height", y.bandwidth()).attr("fill", (d) => colour(d.number_one)).attr("shape-rendering", "crispEdges")
      .on("pointermove", (event, d) => tooltip.show(event, `<strong>${tooltip.esc(c)}</strong>${fmt(d.time)} (Amsterdam time)<br>`
        + `Number one: ${tooltip.esc(d.song)}<br><span class="muted">${tooltip.esc(d.artist)}</span>`))
      .on("pointerleave", () => tooltip.hide());
  }

  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).ticks(narrow ? d3.timeWeek.every(1) : d3.timeDay.every(4))
      .tickFormat(d3.timeFormat("%-d %b")).tickSize(0).tickPadding(8));

  const summary = ORDER.flatMap((c) => {
    const rows = (byCountry.get(c) ?? []).filter((d) => d.time >= new Date(2026, 11, 1));
    return KINDS.map((k) => ({ country: c, number_one: k, snapshots: rows.filter((d) => d.number_one === k).length }))
      .filter((d) => d.snapshots);
  });
  return [svg.node(), table(summary, [
    { key: "country", label: "Country" },
    { key: "number_one", label: "Number one, 1–21 December" },
    { key: "snapshots", label: "Snapshots" },
  ])];
}

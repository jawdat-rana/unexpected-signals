// Dubai injury crashes versus deaths, 2014 = 100.

export default function draw({ data, width, d3, Plot, theme, table }) {
  const long = data.flatMap((d) => [
    { year: d.year, series: "Injury crashes", index: d.crashes_index, n: d.injury_crashes },
    { year: d.year, series: "Deaths", index: d.deaths_index, n: d.deaths },
  ]);
  const last = long.filter((d) => d.year === 2025);
  const chart = Plot.plot({
    ...theme.plot,
    width,
    height: Math.max(260, Math.min(360, width * 0.5)),
    marginLeft: 40, marginRight: width < 520 ? 70 : 110,
    x: { label: null, tickFormat: (d) => String(d), ticks: width < 520 ? 4 : 6 },
    y: { label: "↑ Index, 2014 = 100", grid: true, domain: [0, 240] },
    marks: [
      Plot.ruleY([100], { stroke: theme.muted, strokeDasharray: "3 3" }),
      Plot.line(long, { x: "year", y: "index", z: "series", stroke: (d) => (d.series === "Deaths" ? theme.signal : theme.ink2), strokeWidth: 2.5 }),
      Plot.dot(long, {
        x: "year", y: "index", r: 3, fill: (d) => (d.series === "Deaths" ? theme.signal : theme.ink2),
        title: (d) => `${d.year}\n${d.series}: ${d.n.toLocaleString("en-GB")} (index ${d.index})`,
        tip: { format: { fill: false, y: false } },
      }),
      Plot.text(last, { x: "year", y: "index", text: (d) => `${d.series} ${d.index}`, dx: 8, textAnchor: "start", fill: theme.ink, fontWeight: 600 }),
    ],
  });
  return [chart, table(data, [
    { key: "year", label: "Year" },
    { key: "injury_crashes", label: "Injury crashes" },
    { key: "deaths", label: "Deaths" },
    { key: "crashes_index", label: "Crashes index" },
    { key: "deaths_index", label: "Deaths index" },
  ])];
}

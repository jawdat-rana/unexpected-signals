// Dubai injury crashes by recorded cause, 2014-2025: three causes versus the rest.

export default function draw({ data, width, Plot, theme, table }) {
  const keys = [
    ["sudden_turn", "Sudden turn"],
    ["too_little_distance", "Too little distance"],
    ["inattention", "Inattention"],
  ];
  const long = [];
  for (const d of data) {
    let three = 0;
    for (const [k, label] of keys) { long.push({ year: d.year, cause: label, n: d[k] }); three += d[k]; }
    long.push({ year: d.year, cause: "All other causes", n: d.injury_crashes - three });
  }
  const order = ["Sudden turn", "Too little distance", "Inattention", "All other causes"];
  const colour = [theme.signal, theme.categorical[0], theme.categorical[1], theme.context];
  const chart = Plot.plot({
    ...theme.plot,
    width,
    height: Math.max(280, Math.min(380, width * 0.55)),
    marginLeft: 44,
    x: { label: null, type: "band", padding: 0.2, tickFormat: (d) => (width < 520 ? String(d).slice(2) : String(d)) },
    y: { label: "↑ Injury crashes per year", grid: true },
    color: { domain: order, range: colour, legend: true },
    marks: [
      Plot.barY(long, {
        x: "year", y: "n", fill: "cause", order: order.slice().reverse(), reverse: false,
        title: (d) => `${d.year}\n${d.cause}: ${d.n.toLocaleString("en-GB")}`,
        tip: { format: { fill: false } },
      }),
      Plot.ruleY([0], { stroke: theme.ink2 }),
    ],
  });
  return [chart, table(data, [
    { key: "year", label: "Year" },
    { key: "injury_crashes", label: "Injury crashes" },
    { key: "sudden_turn", label: "Sudden turn" },
    { key: "too_little_distance", label: "Too little distance" },
    { key: "inattention", label: "Inattention" },
    { key: "three_causes_pct", label: "Three causes (%)" },
  ])];
}

// Radar-speed fines versus speed as the recorded cause of injury crashes, Dubai 2025.

export default function draw({ data, width, Plot, theme, table }) {
  const chart = Plot.plot({
    ...theme.plot,
    width,
    height: 150,
    marginLeft: Math.min(190, width * 0.42),
    x: { label: "Share (%) →", domain: [0, 60], grid: true },
    y: { label: null, domain: data.map((d) => d.measure) },
    marks: [
      Plot.barX(data, {
        y: "measure", x: "share_pct", rx: 2,
        fill: (d, i) => (i === 0 ? theme.context : theme.signal),
        title: (d) => `${d.measure}\n${d.count.toLocaleString("en-GB")} of ${d.of.toLocaleString("en-GB")} (${d.share_pct}%)`,
        tip: { format: { fill: false } },
      }),
      Plot.text(data, { y: "measure", x: "share_pct", text: (d) => `${d.share_pct}%`, dx: 6, textAnchor: "start", fill: theme.ink, fontWeight: 600 }),
      Plot.ruleX([0], { stroke: theme.ink2 }),
    ],
  });
  return [chart, table(data, [
    { key: "measure", label: "Measure" },
    { key: "count", label: "Count" },
    { key: "of", label: "Out of" },
    { key: "share_pct", label: "Share (%)" },
  ])];
}

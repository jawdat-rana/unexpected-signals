// CBS: share of Dutch electricity delivered to data centres, 2017-2025.

export default function draw({ data, width, Plot, theme, table }) {
  const last = data[data.length - 1];
  const chart = Plot.plot({
    ...theme.plot,
    width,
    height: Math.max(240, Math.min(340, width * 0.5)),
    marginLeft: 36,
    x: { label: null, tickFormat: (d) => (d === 2025 ? "2025*" : String(d)), type: "band", padding: 0.25 },
    y: { label: "↑ Share of Dutch electricity use (%)", grid: true, domain: [0, 6], ticks: 6 },
    marks: [
      Plot.barY(data, {
        x: "year", y: "share_pct", rx: 2,
        fill: (d) => (d.year === last.year ? theme.signal : theme.context),
        tip: { format: { fill: false } },
        channels: { GWh: (d) => d.total_gwh.toLocaleString("en-GB") },
        title: (d) => `${d.year}${d.provisional ? " (provisional)" : ""}\n${d.share_pct}% of Dutch electricity\n${d.total_gwh.toLocaleString("en-GB")} GWh`,
      }),
      Plot.text(data.filter((d) => d.year === 2017 || d.year === last.year), {
        x: "year", y: "share_pct", text: (d) => `${d.share_pct.toFixed(1)}%`, dy: -9,
        fill: theme.ink, fontWeight: 600,
      }),
      Plot.ruleY([0], { stroke: theme.ink2 }),
    ],
  });
  return [chart, table(data, [
    { key: "year", label: "Year" },
    { key: "total_gwh", label: "GWh delivered" },
    { key: "share_pct", label: "Share of Dutch use (%)" },
    { key: "large_gwh", label: "Of which sites over 10 GWh" },
  ])];
}

// One day of OV-fiets bikes in racks, minute by minute: a normal weekday and a
// normal Saturday in grey, the holiday days in colour. New Year's Eve is the signal.

const STYLE = {
  "Normal weekday": { colour: "context", dash: null },
  "Normal Saturday": { colour: "context", dash: "4 3" },
  "Holiday weekday": { colour: "second", dash: null },
  "Christmas Day": { colour: "third", dash: null },
  "New Year's Eve": { colour: "signal", dash: null },
};

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 280 : 340;
  const m = { top: 16, right: narrow ? 12 : 124, bottom: 28, left: 48 };
  const colour = { context: theme.context, signal: theme.signal,
    second: theme.categorical[1], third: theme.categorical[2] };
  const groups = d3.groups(data.filter((d) => STYLE[d.series]), (d) => d.series)
    .sort((a, b) => Object.keys(STYLE).indexOf(a[0]) - Object.keys(STYLE).indexOf(b[0]));
  const x = d3.scaleLinear([0, 1440], [m.left, width - m.right]);
  const y = d3.scaleLinear([0, 16000], [height - m.bottom, m.top]);
  const hhmm = (v) => `${String(Math.floor(v / 60) % 24).padStart(2, "0")}:${String(v % 60).padStart(2, "0")}`;
  const fmt = d3.format(",");

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Line chart of bikes in OV-fiets racks through the day. On a normal weekday the number falls from about 13,500 at 7:00 to about 5,000 at noon and climbs back after 16:00. On a Saturday it stays above 8,000 and on Christmas Day above 13,000. On New Year's Eve it is still 12,300 at noon, then falls to about 4,800 by 22:00.");

  svg.append("g").attr("class", "grid").selectAll("line").data([4000, 8000, 12000, 16000]).join("line")
    .attr("x1", m.left).attr("x2", width - m.right).attr("y1", y).attr("y2", y).attr("stroke", theme.grid);
  svg.append("g").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).tickValues([0, 4000, 8000, 12000, 16000]).tickFormat((v) => (v ? `${v / 1000}k` : "0")).tickSize(0))
    .call((g) => g.select(".domain").remove()).attr("color", theme.muted);
  svg.append("g").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 360, 720, 1080, 1440] : d3.range(0, 1441, 180)).tickFormat(hhmm).tickSize(0).tickPadding(8))
    .call((g) => g.select(".domain").attr("stroke", theme.rule)).attr("color", theme.muted);

  const line = d3.line().defined((d) => d.racks != null).x((d) => x(d.minute)).y((d) => y(d.racks));
  for (const [name, rows] of groups) {
    const s = STYLE[name];
    svg.append("path").attr("d", line(rows)).attr("fill", "none")
      .attr("stroke", colour[s.colour]).attr("stroke-width", s.colour === "context" ? 1.5 : 2)
      .attr("stroke-dasharray", s.dash);
  }

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 16px;margin:0 0 6px;font-size:13px;color:var(--ink-2)";
  key.innerHTML = groups.map(([name, rows]) => {
    const s = STYLE[name];
    const n = rows[0].days;
    return `<span style="display:inline-flex;gap:6px;align-items:center"><svg width="20" height="8" aria-hidden="true">`
      + `<line x1="1" y1="4" x2="19" y2="4" stroke="${colour[s.colour]}" stroke-width="2.5" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""}/></svg>`
      + `${name}${n > 1 ? ` <span style="color:var(--muted)">(${n} days)</span>` : ""}</span>`;
  }).join("");

  if (!narrow) {
    // Direct labels at the right edge, nudged apart so none overlap.
    const at = groups.map(([name, rows]) => ({
      name,
      y: y(d3.mean(rows.filter((d) => d.minute >= 1380), (d) => d.racks)),
    })).sort((p, q) => p.y - q.y);
    for (let i = 1; i < at.length; i++) at[i].y = Math.max(at[i].y, at[i - 1].y + 15);
    svg.append("g").attr("class", "annotation").selectAll("text").data(at).join("text")
      .attr("x", width - m.right + 6).attr("dy", "0.35em").attr("y", (d) => d.y)
      .attr("fill", (d) => (colour[STYLE[d.name].colour] === theme.context ? theme.ink2 : colour[STYLE[d.name].colour]))
      .text((d) => d.name);
  }

  const bisect = d3.bisector((d) => d.minute).center;
  svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", width - m.left - m.right)
    .attr("height", height - m.top - m.bottom).attr("fill", "transparent")
    .on("pointermove", (event) => {
      const minute = x.invert(d3.pointer(event)[0]);
      const lines = groups.map(([name, rows]) => {
        const d = rows[bisect(rows, minute)];
        return `${name}: ${d.racks == null ? "–" : fmt(d.racks)}`;
      });
      tooltip.show(event, `<strong>${hhmm(Math.round(minute / 10) * 10)}</strong>${lines.join("<br>")}`);
    })
    .on("pointerleave", () => tooltip.hide());

  const hourly = data.filter((d) => STYLE[d.series] && d.minute % 120 === 0);
  return [key, svg.node(), table(hourly, [
    { key: "series", label: "Day" },
    { key: "minute", label: "Time", format: hhmm },
    { key: "racks", label: "Bikes in racks", format: (v) => (v == null ? "–" : fmt(v)) },
  ])];
}

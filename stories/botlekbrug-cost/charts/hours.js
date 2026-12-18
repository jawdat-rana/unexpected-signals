// Hours lost a day at the Botlekbrug, by hour of the day the opening starts.
// Rush hours shaded.

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const height = narrow ? 240 : 280;
  const m = { top: 16, right: 12, bottom: 30, left: 36 };
  const x = d3.scaleBand(d3.range(24), [m.left, width - m.right]).padding(0.15);
  const y = d3.scaleLinear([0, d3.max(data, (d) => d.vehicle_hours_per_day)], [height - m.bottom, m.top]).nice();
  const hh = (h) => String(h).padStart(2, "0");

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Bar chart of vehicle-hours lost a day by hour. Most of the loss falls between 3 and 6 in the afternoon, when traffic on the bridge is heaviest and the bridge keeps opening.");
  for (const [a, b] of [[7, 9], [16, 18]]) {
    svg.append("rect").attr("x", x(a)).attr("width", x(b - 1) + x.bandwidth() - x(a)).attr("y", m.top)
      .attr("height", height - m.bottom - m.top).attr("fill", theme.grid).attr("opacity", 0.6);
  }
  svg.append("g").attr("class", "grid").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(-(width - m.left - m.right)).tickFormat(""));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.left},0)`)
    .call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(6));
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 6, 12, 18] : d3.range(0, 24, 3)).tickSize(0).tickPadding(8)
      .tickFormat((h) => `${hh(h)}:00`));

  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", (d) => x(d.hour)).attr("width", x.bandwidth())
    .attr("y", (d) => y(d.vehicle_hours_per_day)).attr("height", (d) => y(0) - y(d.vehicle_hours_per_day))
    .attr("rx", 1).attr("fill", theme.signal)
    .on("pointermove", (event, d) => tooltip.show(event, `<strong>${hh(d.hour)}:00–${hh(d.hour)}:59</strong>`
      + `${d.openings_per_day} openings a day<br>about ${d.vehicles_stopped_per_day} vehicles stopped<br>`
      + `${d.vehicle_hours_per_day} hours lost a day<br>normal weekday traffic: ${d.weekday_traffic.toLocaleString("en-GB")} an hour`))
    .on("pointerleave", () => tooltip.hide());

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 16px;margin:0 0 6px;font-size:13px;color:var(--ink-2)";
  const sw = (c) => `<svg width="12" height="12" aria-hidden="true"><rect width="12" height="12" rx="2" fill="${c}"/></svg>`;
  key.innerHTML = `<span style="display:inline-flex;gap:6px;align-items:center">${sw(theme.signal)}Hours lost a day</span>`
    + `<span style="display:inline-flex;gap:6px;align-items:center">${sw(theme.grid)}Rush hours</span>`;

  return [key, svg.node(), table(data, [
    { key: "hour", label: "Hour", format: (h) => `${hh(h)}:00` },
    { key: "openings_per_day", label: "Openings a day" },
    { key: "weekday_traffic", label: "Normal weekday traffic (vehicles/h)" },
    { key: "vehicles_stopped_per_day", label: "Vehicles stopped a day" },
    { key: "vehicle_hours_per_day", label: "Hours lost a day" },
  ])];
}

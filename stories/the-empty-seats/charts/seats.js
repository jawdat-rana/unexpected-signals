// Share of recorded General Assembly votes each country missed, per session
// since 2015. Darker red: more votes missed. The Netherlands for comparison.

const NOTES = {
  VEN: "Lost its vote: unpaid dues",
  AFG: "Lost its vote: unpaid dues",
  STP: "Allowed to vote despite its dues",
  MDG: "Military took power, Oct 2025",
  BOL: "Allowed to vote again, Oct 2025",
  DMA: "Lost its vote in Jan 2026",
  KIR: "",
  NRU: "",
  SSD: "",
  SYR: "Assad government fell, Dec 2024",
  NLD: "For comparison",
};

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 560;
  const codes = [...new Set(data.map((d) => d.code))];
  const years = [...new Set(data.map((d) => d.start_year))];
  const name = new Map(data.map((d) => [d.code, d.country]));
  const rowH = narrow ? 34 : 30;
  const m = { top: 22, right: 8, bottom: 8, left: narrow ? 8 : 132 };
  const noteW = narrow ? 0 : Math.min(230, width * 0.3);
  const height = m.top + m.bottom + codes.length * rowH;
  const x = d3.scaleBand(years, [m.left, width - m.right - noteW]).paddingInner(0.08);
  const y = d3.scaleBand(codes, [m.top, height - m.bottom]);
  const cellTop = narrow ? 14 : 4;
  const cellH = rowH - cellTop - 4;
  const fill = d3.scaleLinear([0, 100], [theme.paper, theme.signal]);

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Grid of the share of recorded General Assembly votes missed per session, 2015 to 2025, for eleven countries. Venezuela misses every vote from 2022 and Afghanistan from 2024, after losing their votes for unpaid dues. São Tomé and Príncipe misses almost every vote from 2022 even though the Assembly lets it vote. Madagascar, Bolivia, Kiribati and Syria jump in 2025. The Netherlands misses almost none.");

  svg.append("g").selectAll("text").data(years.filter((v, i) => !narrow || i % 2 === 0)).join("text")
    .attr("x", (d) => x(d) + x.bandwidth() / 2).attr("y", m.top - 8).attr("text-anchor", "middle")
    .attr("fill", theme.muted).style("font-size", "11px").text((d) => `’${String(d).slice(2)}`);

  for (const c of codes) {
    const top = y(c);
    svg.append("text").attr("x", narrow ? m.left : m.left - 8).attr("y", narrow ? top + 10 : top + cellTop + cellH / 2)
      .attr("dy", narrow ? 0 : "0.32em").attr("text-anchor", narrow ? "start" : "end")
      .attr("class", c === "NLD" ? null : "label-strong").style("font-size", narrow ? "12px" : null)
      .text(narrow && NOTES[c] ? `${name.get(c)} · ${NOTES[c]}` : name.get(c));
    if (!narrow && NOTES[c]) {
      svg.append("text").attr("x", width - m.right - noteW + 10).attr("y", top + cellTop + cellH / 2).attr("dy", "0.32em")
        .attr("fill", theme.ink2).style("font-size", "12px").text(NOTES[c]);
    }
  }

  svg.append("g").selectAll("rect").data(data).join("rect")
    .attr("x", (d) => x(d.start_year)).attr("width", x.bandwidth())
    .attr("y", (d) => y(d.code) + cellTop).attr("height", cellH).attr("rx", 2)
    .attr("fill", (d) => fill(d.share || 0)).attr("stroke", theme.grid).attr("stroke-width", 0.5)
    .on("pointerenter pointermove", (event, d) => tooltip.show(event, `<strong>${tooltip.esc(d.country)}, ${d.label}</strong>`
      + `Missed ${d.missed} of ${d.votes} recorded votes (${Math.round(d.share)}%)`))
    .on("pointerleave", () => tooltip.hide());

  return [svg.node(), table(data.filter((d) => d.start_year >= 2021), [
    { key: "country", label: "Country" },
    { key: "label", label: "Session" },
    { key: "votes", label: "Recorded votes" },
    { key: "missed", label: "Missed" },
    { key: "share", label: "Missed (%)" },
  ])];
}

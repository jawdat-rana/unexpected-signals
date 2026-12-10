// The Dutch holiday season as thirteen searches, one row each, from 15 November
// to 10 January. Thin lines: each season 2016-2025, each scaled to its own peak
// (100). Thick line: their average. Dots: each season's busiest day. 2026 is in
// the data but not drawn: scaled to its own peak in a part-season, it would mislead.

const NOTES = {
  "surprise maken": "A week early: a Saturday or Sunday between 24 November and 1 December.",
  "sinterklaasgedicht": "The poem waits: 2 to 5 December, never earlier.",
  "pakjesavond": "5 December, 9 seasons in 10.",
  "kerstboom": "The weekend of Sinterklaas: a Saturday or Sunday, 4 to 10 December.",
  "kerstpakket": "Always a working day, 14 to 21 December.",
  "kerstcadeau": "Always a Monday, Tuesday or Wednesday, 15 to 21 December.",
  "kerstdiner": "A Sunday or a Wednesday, 10 to 20 December.",
  "gourmetten": "Christmas Day itself, 9 seasons in 10.",
  "tweede kerstdag": "26 December, 10 in 10.",
  "oliebollen recept": "31 December, 10 in 10.",
  "vuurwerk": "31 December, 9 in 10.",
  "nieuwjaarsduik": "1 January, 10 in 10.",
  "goede voornemens": "1 January, 9 in 10.",
};
const ENGLISH = {
  "surprise maken": "making a 'surprise' (Sinterklaas craft gift)",
  "sinterklaasgedicht": "Sinterklaas poem",
  "pakjesavond": "present evening, 5 December",
  "kerstboom": "Christmas tree",
  "kerstpakket": "Christmas hamper from work",
  "kerstcadeau": "Christmas present",
  "kerstdiner": "Christmas dinner",
  "gourmetten": "table-top grill dinner",
  "tweede kerstdag": "Boxing Day",
  "oliebollen recept": "doughnut-ball recipe",
  "vuurwerk": "fireworks",
  "nieuwjaarsduik": "New Year's dive",
  "goede voornemens": "New Year's resolutions",
};
const DAYS = 57; // 15 Nov to 10 Jan
const BANDS = [[20, "5 Dec"], [40, "25 Dec"], [47, "1 Jan"]];

export default function draw({ data, width, d3, theme, tooltip, table }) {
  const narrow = width < 640;
  const terms = Object.keys(NOTES).filter((t) => data.some((d) => d.term === t));
  const rowH = narrow ? 98 : 62;
  const m = { top: 30, right: narrow ? 8 : 250, bottom: 28, left: 8 };
  const height = m.top + m.bottom + rowH * terms.length;
  const x = d3.scaleLinear([0, DAYS - 1], [m.left, width - m.right]);
  const plotTop = narrow ? 56 : 18; // room for the label inside each row
  const y = d3.scaleLinear([0, 100], [rowH - 4, plotTop]);
  const dayDate = (day) => new Date(Date.UTC(2025, 10, 15 + day));
  const fmt = d3.utcFormat("%-d %b");

  const svg = d3.create("svg").attr("viewBox", [0, 0, width, height]).attr("width", width)
    .attr("role", "img")
    .attr("aria-label", "Thirteen Dutch holiday searches in calendar order. Sinterklaas searches peak in late November and early December, Christmas shopping searches mid-December, gourmetten on 25 December, oliebollen recipes and fireworks on 31 December, the New Year's dive and resolutions on 1 January.");

  for (const [day, label] of BANDS) {
    svg.append("rect").attr("x", x(day - 0.5)).attr("width", x(day + 0.5) - x(day - 0.5))
      .attr("y", m.top - 6).attr("height", height - m.top - m.bottom + 6)
      .attr("fill", theme.grid).attr("opacity", 0.7);
    svg.append("text").attr("class", "annotation").attr("x", x(day)).attr("y", m.top - 12)
      .attr("text-anchor", "middle").text(label);
  }

  const line = d3.line().x((d) => x(d.day)).y((d) => y(d.value)).curve(d3.curveMonotoneX);
  const bySeason = d3.group(data, (d) => d.term, (d) => d.season);

  terms.forEach((term, i) => {
    const g = svg.append("g").attr("transform", `translate(0,${m.top + i * rowH})`);
    g.append("line").attr("x1", x(0)).attr("x2", x(DAYS - 1)).attr("y1", y(0)).attr("y2", y(0))
      .attr("stroke", theme.rule);
    const seasons = bySeason.get(term);
    const past = [...seasons].filter(([s]) => s < 2026);
    for (const [, rows] of past) {
      g.append("path").datum(rows).attr("d", line).attr("fill", "none")
        .attr("stroke", theme.context).attr("stroke-width", 0.8).attr("opacity", 0.8);
    }
    const avg = d3.range(DAYS).map((day) => ({
      day,
      value: d3.mean(past, ([, rows]) => rows.find((r) => r.day === day)?.value ?? 0),
    }));
    g.append("path").datum(avg).attr("d", line).attr("fill", "none")
      .attr("stroke", theme.signal).attr("stroke-width", 2.2);
    // One dot per season on its peak day, stacked if several share a day.
    const peaks = past.map(([season, rows]) => ({ season, ...d3.greatest(rows, (r) => r.value) }));
    const stack = d3.rollup(peaks, (v) => v.length, (p) => p.day);
    g.append("g").selectAll("circle").data([...stack]).join("circle")
      .attr("cx", ([day]) => x(day)).attr("cy", y(100) - 3)
      .attr("r", ([, n]) => 1.6 + Math.sqrt(n) * 1.3).attr("fill", theme.ink);

    g.append("text").attr("class", "label-strong").attr("x", x(0)).attr("y", 12)
      .text(`“${term}”`)
      .append("tspan").attr("class", "annotation").attr("dx", 6).text(ENGLISH[term]);
    if (narrow) {
      g.append("text").attr("class", "annotation").attr("x", x(0)).attr("y", 26)
        .call((t) => wrap(t, NOTES[term], Math.floor((width - 16) / 6.6), true));
    } else {
      g.append("text").attr("class", "annotation").attr("x", x(DAYS - 1) + 14).attr("y", rowH / 2)
        .call((t) => wrap(t, NOTES[term], 36));
    }

    // Hover: the average and the peak days of this row.
    g.append("rect").attr("x", x(0)).attr("width", x(DAYS - 1) - x(0)).attr("y", 0).attr("height", rowH)
      .attr("fill", "transparent")
      .on("pointerleave", () => tooltip.hide())
      .on("pointermove", (event) => {
        const day = Math.max(0, Math.min(DAYS - 1, Math.round(x.invert(d3.pointer(event, svg.node())[0]))));
        const peakYears = peaks.filter((p) => p.day === day).map((p) => p.season);
        tooltip.show(event, `<strong>${tooltip.esc(term)}</strong>, ${fmt(dayDate(day))}<br>
          Average 2016–2025: ${Math.round(avg[day].value)}
          ${peakYears.length ? `<br>Busiest day in ${peakYears.join(", ")}` : ""}`);
      });
  });

  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height - m.bottom + 4})`)
    .call(d3.axisBottom(x).tickValues(narrow ? [0, 16, 30, 46] : [0, 16, 30, 46, 56])
      .tickSize(0).tickPadding(6).tickFormat((d) => fmt(dayDate(d))))
    .call((a) => a.selectAll(".tick text").attr("text-anchor", (d) => (d === 0 ? "start" : d === 56 ? "end" : "middle")));

  const key = document.createElement("div");
  key.style.cssText = "display:flex;flex-wrap:wrap;gap:4px 16px;margin:0 0 8px;font-size:13px;color:var(--ink-2)";
  const sw = (color, w) => `<svg width="22" height="8" aria-hidden="true"><line x1="1" y1="4" x2="21" y2="4" stroke="${color}" stroke-width="${w}"/></svg>`;
  key.innerHTML = [
    [sw(theme.context, 1), "each season, 2016–2025"],
    [sw(theme.signal, 2.5), "their average"],
    [`<svg width="10" height="10" aria-hidden="true"><circle cx="5" cy="5" r="3.5" fill="${theme.ink}"/></svg>`, "busiest day of a season"],
  ].map(([s, t]) => `<span style="display:inline-flex;gap:6px;align-items:center">${s}${t}</span>`).join("");

  const rows = terms.map((term) => {
    const p = data.filter((d) => d.term === term && d.season < 2026);
    const peaks = d3.rollups(p, (v) => d3.greatest(v, (r) => r.value).day, (d) => d.season).map(([, day]) => day);
    const common = d3.greatest(d3.rollups(peaks, (v) => v.length, (d) => d), ([, n]) => n);
    return { term, english: ENGLISH[term], usual: fmt(dayDate(common[0])), seasons: `${common[1]} of ${peaks.length}` };
  });
  return [key, svg.node(), table(rows, [
    { key: "term", label: "Search" },
    { key: "english", label: "In English" },
    { key: "usual", label: "Most common busiest day" },
    { key: "seasons", label: "Seasons" },
  ])];
}

// Wrap by characters: the SVG isn't in the page yet, so text can't be measured.
function wrap(text, words, chars, top = false) {
  const lines = [];
  for (const w of words.split(" ")) {
    const last = lines[lines.length - 1];
    if (last && (last + " " + w).length <= chars) lines[lines.length - 1] = last + " " + w;
    else lines.push(w);
  }
  const x = text.attr("x");
  lines.forEach((l, i) => text.append("tspan").attr("x", x)
    .attr("dy", i === 0 ? (top ? "0" : `${-(lines.length - 1) * 0.6 + 0.35}em`) : "1.2em").text(l));
}

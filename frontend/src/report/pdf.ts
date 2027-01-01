import { jsPDF } from "jspdf";
import { Report, STREAMS, Stream } from "../api";

const LEFT = 16, WIDTH = 178, TOP = 18, BOTTOM = 280;
const INK = "#1d1445", BRAND = "#5b36d6", MUTED = "#5c5878";

// The built-in PDF fonts cover Latin text only, so swap or drop anything else.
const clean = (s: string) => s.replace(/₹\s?/g, "Rs ").replace(/[→⇒]/g, "->").replace(/[\u2010-\u2012\u2212]/g, "-")
  .replace(/[\u00a0\u202f\u2009]/g, " ").replace(/[^\n\x20-\x7e\xa1-\xff‘’“”–—•…€]/g, "");

export function buildReport(report: Report, headline: string) {
  const doc = new jsPDF({ unit: "mm", format: "a4" });
  let y = TOP, draw = true;

  const room = (h: number) => { if (draw && y + h > BOTTOM) { doc.addPage(); y = TOP; } };
  function text(value: string, { size = 10, bold = false, color = INK, indent = 0, gap = 2, bullet = false, url = "" } = {}) {
    doc.setFont("helvetica", bold ? "bold" : "normal").setFontSize(size).setTextColor(color);
    const line = size * 0.44, x = LEFT + indent + (bullet ? 5 : 0);
    const lines: string[] = doc.splitTextToSize(clean(value), LEFT + WIDTH - x);
    lines.forEach((l, i) => {
      room(line);
      if (draw) {
        if (bullet && i === 0) doc.text("•", LEFT + indent, y + line * 0.75);
        doc.text(l, x, y + line * 0.75);
        if (url) doc.link(x, y, doc.getTextWidth(l), line, { url });
      }
      y += line;
    });
    y += gap;
  }
  const list = (items: string[], indent = 0) => items.forEach(i => text(i, { bullet: true, indent, gap: 1 }));
  const sub = (title: string) => { room(16); y += 1; text(title, { bold: true, gap: 1 }); };
  function section(title: string) {
    room(30); y += 4;
    text(title, { size: 14, bold: true, color: BRAND, gap: 1 });
    if (draw) doc.setDrawColor("#ded8f7").setLineWidth(0.4).line(LEFT, y, LEFT + WIDTH, y);
    y += 4;
  }
  // Measure a block first, so it starts on a new page rather than splitting.
  function together(render: () => void) {
    const start = y; draw = false; render(); const height = y - start; y = start; draw = true;
    if (height < BOTTOM - TOP) room(height);
    render();
  }

  text("StreamHelper stream report", { size: 11, bold: true, color: BRAND });
  text(headline.charAt(0).toUpperCase() + headline.slice(1), { size: 19, bold: true });
  text(new Date().toLocaleDateString("en-IN", { dateStyle: "long" }), { size: 9, color: MUTED });
  text(report.note, { size: 9, color: MUTED });

  section("How the streams compare");
  (Object.keys(report.scores) as Stream[]).sort((a, b) => report.scores[b] - report.scores[a]).forEach(s => {
    room(9);
    text(`${STREAMS[s]}: ${report.scores[s]}%`, { bold: true, gap: 0.5 });
    doc.setFillColor("#ece9fb").rect(LEFT, y, WIDTH, 3, "F");
    if (report.scores[s] > 0) doc.setFillColor(BRAND).rect(LEFT, y, WIDTH * Math.min(report.scores[s], 100) / 100, 3, "F");
    y += 6;
  });

  if (report.reasons.length) { section("Why this fits you"); list(report.reasons); }
  if (report.watch_outs.length) { section("Things to watch"); list(report.watch_outs); }

  const tracks = [...(report.career_tracks ?? []), ...(report.adjacent_tracks ?? [])];
  tracks.forEach((t, i) => together(() => {
    if (i === 0) section("Career and programme explorer (2032)");
    text(`${t.track_name} (${STREAMS[t.stream]})`, { size: 12, bold: true });
    text(t.tagline);
    text(t.why_this_fits_you, { color: MUTED });
    sub("What AI is likely to automate"); text(t.what_ai_automates);
    sub("Your human edge in 2032"); text(t.human_edge_2032);
    sub("Degree programmes to explore"); text(t.target_degrees.join("; "));
    sub("Entrance routes"); text(t.entrance_exams.join(", "));
    sub("Roles that may grow"); text(t.emerging_roles.join(", "));
    sub("Try this weekend (2 hours)"); text(t.weekend_micro_experiment, { gap: 6 });
  }));
  if (tracks.length) text("These are informed guesses about the future, not predictions. Check eligibility and exam routes on official sites.", { size: 9, color: MUTED });

  const ai = report.ai;
  if (ai) {
    section(`AI adviser’s view: ${STREAMS[ai.stream]}`);
    text(ai.summary); list(ai.next_steps);
    if (ai.resources.length) {
      sub("Recent news and resources (check these with a parent)");
      ai.resources.forEach(r => text(`${r.title} (${r.source})`, { bullet: true, color: BRAND, url: r.url, gap: 1 }));
    }
    text("Written by AI and checked by a second AI step. It can still be wrong.", { size: 9, color: MUTED });
  }

  [report.top_stream, report.runner_up_stream].forEach((s, i) => {
    const m = report.roadmaps[s], g = ai?.paths?.[s];
    if (m) together(() => {
      section(`${i ? "Alternative" : "Recommended"}: ${STREAMS[s]}`);
      sub("Class 11 subjects and codes"); text(m.subjects);
      sub("Entrance exams"); text(g?.exams?.length ? g.exams.join(", ") : m.exams);
      text("Not a complete list. Check official sites for current rules.", { size: 9, color: MUTED });
      sub("Try this summer"); list(g?.summer_plan ?? m.summer_plan);
    });
  });

  together(() => {
    section("Before you choose a college");
    text("Compare placements, faculty, fees and accreditation. A strong public or top-ranked institution is often better value than a high-fee private college with weak outcomes.");
  });
  const { parent, matches, talking_points } = report.alignment;
  if (parent) together(() => {
    section("Talk it over at home");
    text(matches ? "You and your parents’ preference match." : `Your parents prefer ${STREAMS[parent]}.`);
    list(ai?.talking_points ?? talking_points);
  });

  const pages = doc.getNumberOfPages();
  for (let p = 1; p <= pages; p++) {
    doc.setPage(p).setFont("helvetica", "normal").setFontSize(8.5).setTextColor(MUTED);
    doc.text("StreamHelper", LEFT, 290);
    doc.text(`Page ${p} of ${pages}`, LEFT + WIDTH, 290, { align: "right" });
  }
  return doc;
}

export const downloadReport = (report: Report, headline: string) => buildReport(report, headline).save("StreamHelper-report.pdf");

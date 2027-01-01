import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, Report, STREAMS, Stream } from "../api";
import { useSessionState } from "../hooks";
import { ErrorBox, FitBar } from "../components/ui";
import CareerExplorer from "../components/CareerExplorer";

export default function Results() {
  const { id } = useParams();
  const [report] = useSessionState<Report | null>("report", null);
  const [name] = useSessionState("name", "");
  const [rating, setRating] = useSessionState(`rating-${id}`, 0);
  const [error, setError] = useState("");
  const [confirming, setConfirming] = useState(false);

  if (!report || report.assessment_id !== id)
    return <div className="narrow panel"><h1 className="h4">This report isn’t available here</h1><p>Reports are kept only in the browser tab where you took the assessment.</p><Link to="/" className="btn btn-primary">Start an assessment</Link></div>;

  const { top_stream: top, runner_up_stream: second, scores, alignment } = report;
  const send = (body: object) => api.feedback(report.assessment_id, body).then(() => setError("")).catch((e: Error) => setError(e.message));
  const share = `My top stream match is ${STREAMS[top]} (${scores[top]}%) on StreamHelper. Try it: ${location.origin}/?utm_campaign=whatsapp_share`;
  const others = (Object.keys(scores) as Stream[]).filter(s => s !== top && s !== second).sort((a, b) => scores[b] - scores[a]);

  const headline = `${name ? `${name}, ` : ""}${scores[top] < 40 ? "neither stream stands out yet"
    : report.close ? "PCM and PCB are very close for you" : `your best fit is ${STREAMS[top]}`}`;
  async function savePdf() {
    setError("");
    try {
      const { downloadReport } = await import("../report/pdf");
      downloadReport(report!, headline);
      send({ pdf_downloaded: true });
    } catch { setError("The PDF couldn’t be created. Check your connection and try again."); }
  }

  return (
    <article>
      <header className="result-hero">
      <h1>{headline}</h1>
      <p className="mb-0">{report.note}</p>
      </header>
      <div className="row g-4">
        <section className="col-md-6"><div className="panel h-100"><h2 className="h5">How the streams compare</h2>
          <FitBar stream={top} value={scores[top]} strong /><FitBar stream={second} value={scores[second]} strong />
          {others.map(s => <FitBar key={s} stream={s} value={scores[s]} />)}</div></section>
        <section className="col-md-6"><div className="panel h-100"><h2 className="h5">Why this fits you</h2>
          <ul>{report.reasons.map(r => <li key={r}>{r}</li>)}</ul>
          {report.watch_outs.map(w => <div key={w} className="alert alert-warning">{w}</div>)}</div></section>
        <CareerExplorer tracks={report.career_tracks ?? []} adjacent={report.adjacent_tracks ?? []} />
        {report.ai && <section className="col-12"><div className="panel">
          <h2 className="h5">AI adviser’s view: {STREAMS[report.ai.stream]}</h2>
          <p>{report.ai.summary}</p><ul>{report.ai.next_steps.map(s => <li key={s}>{s}</li>)}</ul>
          {report.ai.resources.length > 0 && <><h3 className="h6">Recent news and resources (check these with a parent)</h3>
            <ul>{report.ai.resources.map(r => <li key={r.url}><a href={r.url} target="_blank" rel="noopener noreferrer">{r.title}</a> ({r.source}{r.published && !isNaN(Date.parse(r.published)) ? `, ${new Date(r.published).toLocaleDateString("en-IN", { dateStyle: "medium" })}` : ""})</li>)}</ul></>}
          <p className="small text-secondary mb-0">Written by AI and checked by a second AI step. It can still be wrong.</p>
        </div></section>}
        {[top, second].map((s, i) => { const m = report.roadmaps[s]; const g = report.ai?.paths?.[s]; return m && (
          <section className="col-md-6" key={s}><div className="panel h-100">
            <h2 className="h5">{i ? "Alternative" : "Recommended"}: {STREAMS[s]}</h2>
            <dl><dt>Class 11 subjects and codes</dt><dd>{m.subjects}</dd><dt>Entrance exams</dt><dd>{g?.exams?.length ? g.exams.join(", ") : m.exams}<div className="small text-secondary">Not a complete list. Check official sites for current rules.</div></dd></dl>
            <h3 className="h6">Try this summer</h3><ul>{(g?.summer_plan ?? m.summer_plan).map(p => <li key={p}>{p}</li>)}</ul>
          </div></section>); })}
        <section className="col-12"><div className="panel"><h2 className="h5">Before you choose a college</h2>
          <p className="mb-0">Compare placements, faculty, fees and accreditation. A strong public or top-ranked institution is often better value than a high-fee private college with weak outcomes.</p></div></section>
        {alignment.parent && <section className="col-12"><div className="panel"><h2 className="h5">Talk it over at home</h2>
          <p>{alignment.matches ? "You and your parents’ preference match." : `Your parents prefer ${STREAMS[alignment.parent]}.`}</p>
          <ul className="mb-0">{(report.ai?.talking_points ?? alignment.talking_points).map(t => <li key={t}>{t}</li>)}</ul></div></section>}
      </div>
      <div className="d-print-none mt-4">
        <p className="mb-2">{rating ? `Saved: ${rating} of 5.` : "How confident do you feel about your stream now?"}</p>
        <div className="btn-group mb-3" role="group" aria-label="Confidence from 1 to 5">
          {[1, 2, 3, 4, 5].map(n => <button key={n} className={`btn ${rating === n ? "btn-primary" : "btn-outline-primary"}`} aria-pressed={rating === n}
            onClick={() => { setRating(n); send({ clarity_after: n }); }}>{n}</button>)}
        </div>
        {error && <ErrorBox message={error} />}
        <div className="d-flex flex-wrap gap-2">
          <button className="btn btn-primary" onClick={savePdf}>Download PDF report</button>
          <a className="btn btn-success" target="_blank" rel="noopener noreferrer" href={`https://wa.me/?text=${encodeURIComponent(share)}`} onClick={() => send({ whatsapp_shared: true })}>Share on WhatsApp</a>
          <Link to="/" className="btn btn-link">Start again</Link>
          <button className={`btn ${confirming ? "btn-danger" : "btn-link text-danger"}`}
            onClick={() => confirming
              ? api.remove(report.assessment_id).then(() => { sessionStorage.clear(); location.assign("/"); }).catch((e: Error) => setError(e.message))
              : setConfirming(true)}>{confirming ? "Tap again to delete permanently" : "Delete my data"}</button>
        </div>
      </div>
    </article>
  );
}

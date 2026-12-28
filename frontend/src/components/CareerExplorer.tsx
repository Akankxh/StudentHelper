import { useState } from "react";
import { CareerTrack, STREAMS } from "../api";

function TrackCard({ track, badge }: { track: CareerTrack; badge?: string }) {
  return (
    <div className="border rounded p-3 p-md-4 mb-3">
      {badge && <span className="badge text-bg-warning mb-2">{badge}</span>}
      <h3 className="h5 mb-1">{track.track_name} <small className="text-secondary">{STREAMS[track.stream]}</small></h3>
      <p>{track.tagline}</p>
      <p className="fst-italic">{track.why_this_fits_you}</p>
      <div className="row g-3 mb-3">
        <div className="col-md-6"><div className="bg-body-secondary rounded p-3 h-100">
          <h4 className="h6">What AI is likely to automate</h4><p className="mb-0">{track.what_ai_automates}</p></div></div>
        <div className="col-md-6"><div className="bg-success-subtle rounded p-3 h-100">
          <h4 className="h6">Your human edge in 2032</h4><p className="mb-0">{track.human_edge_2032}</p></div></div>
      </div>
      <h4 className="h6">Degree programmes to explore</h4>
      <ul>{track.target_degrees.map(d => <li key={d}>{d}</li>)}</ul>
      <p><strong>Entrance routes:</strong> {track.entrance_exams.join(", ")}</p>
      <p><strong>Roles that may grow:</strong> {track.emerging_roles.join(", ")}</p>
      <div className="alert alert-primary mb-0"><strong>Try this weekend (2 hours):</strong> {track.weekend_micro_experiment}</div>
    </div>
  );
}

export default function CareerExplorer({ tracks, adjacent }: { tracks: CareerTrack[]; adjacent: CareerTrack[] }) {
  const [selected, setSelected] = useState(0);
  const all = [...tracks, ...adjacent];
  if (!all.length) return null;

  const badge = (i: number) => {
    if (i !== 0 || all[0].fit === 0) return undefined;
    return tracks[1]?.fit === tracks[0].fit ? "Joint best fit: try more than one" : "Best Fit Based on Your Interests";
  };

  return (
    <section className="col-12"><div className="panel">
      <h2 className="h4">2032 AI-Era Career &amp; Programme Explorer</h2>
      {adjacent.length > 0 && <p>Your streams scored close together, so tracks from both are shown.</p>}
      <div className="d-flex flex-wrap gap-2 mb-3 d-print-none" role="group" aria-label="Career tracks">
        {all.map((t, i) => (
          <button key={t.track_name} type="button" aria-pressed={i === selected}
            className={`btn btn-sm ${i === selected ? "btn-primary" : "btn-outline-primary"}`} onClick={() => setSelected(i)}>
            {t.track_name}
          </button>))}
      </div>
      {/* On screen, one track at a time. In print, all of them. */}
      {all.map((t, i) => <div key={t.track_name} className={i === selected ? "" : "d-none d-print-block"}><TrackCard track={t} badge={badge(i)} /></div>)}
      <p className="small text-secondary mb-0">These are informed guesses about the future, not predictions. Check eligibility, subject requirements and exam routes on each official site.</p>
    </div></section>
  );
}

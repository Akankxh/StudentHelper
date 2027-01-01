import { FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api, Intake as Data, STREAMS, Stream } from "../api";
import { useSessionState } from "../hooks";

export const emptyIntake: Data = { school_name: "", city: "Chennai", mode: "undecided", target_stream: null,
  parent_preferred_stream: null, parent_consent: false, clarity_before: 3, utm_campaign: null };

function StreamSelect({ id, label, value, onChange, required }: { id: string; label: string; value: Stream | null; onChange: (v: Stream | null) => void; required?: boolean }) {
  return (<div className="mb-3">
    <label htmlFor={id} className="form-label">{label}</label>
    <select id={id} className="form-select" required={required} value={value ?? ""} onChange={e => onChange((e.target.value || null) as Stream | null)}>
      <option value="">{required ? "Choose a stream" : "Not sure / none"}</option>
      {Object.entries(STREAMS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
    </select>
  </div>);
}

const FEATURES = [
  ["Your stream fit", "See how PCM and PCB compare, and why.", "M4 20V10M12 20V4M20 20v-7"],
  ["AI-era careers", "Explore degrees, entrance exams and roles that may grow.", "M4 8h16v11H4zM9 8V5h6v3"],
  ["A summer plan", "Try small experiments before you decide.", "M9 3h6M10 3v6l-5 10a1 1 0 001 2h12a1 1 0 001-2L14 9V3"],
] as const;

export default function Intake() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [name, setName] = useSessionState("name", "");
  const [form, setForm] = useSessionState<Data>("intake", emptyIntake);
  const set = <K extends keyof Data>(k: K, v: Data[K]) => setForm(f => ({ ...f, [k]: v }));

  function submit(e: FormEvent) {
    e.preventDefault();
    set("utm_campaign", params.get("utm_campaign")?.slice(0, 80) ?? form.utm_campaign);
    navigate("/assess");
  }

  return (
    <>
      <section className="hero">
        <span className="ai-badge">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M12 2c1 6 4 9 10 10-6 1-9 4-10 10-1-6-4-9-10-10 6-1 9-4 10-10z" /></svg>
          Powered by AI
        </span>{" "}
        <span className="pill">For Class 9 and 10 CBSE students</span>
        <h1>Find the stream that <span>fits you</span></h1>
        <p>Compare PCM and PCB with a short quiz, then explore entrance exams, careers in the age of AI and things to try this summer.</p>
        <p className="small fw-semibold">2 streams available for now: PCM and PCB. More are coming later.</p>
        <div className="stats">
          <div><b>26</b>Questions</div>
          <div><b>2</b>Streams compared</div>
          <div><b>3</b>Areas checked</div>
        </div>
      </section>
      <div className="float-card" id="start">
        <form className="panel" onSubmit={submit}>
          <fieldset className="mb-3">
            <legend className="fs-6 fw-semibold">Where are you right now?</legend>
            <div className="row g-2">
              {([["decided", "I have a stream in mind", "Stress-test my plan"], ["undecided", "I’m undecided", "Show me my options"]] as const).map(([v, t, s]) => (
                <div className="col-sm-6" key={v}>
                  <input type="radio" className="btn-check" name="mode" id={v} checked={form.mode === v} onChange={() => set("mode", v)} />
                  <label className="btn btn-outline-primary w-100 h-100 text-start p-3" htmlFor={v}><strong className="d-block">{t}</strong>{s}</label>
                </div>))}
            </div>
          </fieldset>
          {form.mode === "decided" && <StreamSelect id="target" label="Which stream?" required value={form.target_stream} onChange={v => set("target_stream", v)} />}
          <div className="mb-3"><label htmlFor="name" className="form-label">First name</label>
            <input id="name" className="form-control" required maxLength={60} value={name} onChange={e => setName(e.target.value)} />
            <div className="form-text">Stays on this device.</div></div>
          <div className="row g-3 mb-3">
            <div className="col-sm-8"><label htmlFor="school" className="form-label">School</label>
              <input id="school" className="form-control" required pattern=".*\S.*" maxLength={120} value={form.school_name} onChange={e => set("school_name", e.target.value)} /></div>
            <div className="col-sm-4"><label htmlFor="city" className="form-label">City</label>
              <input id="city" className="form-control" required pattern=".*\S.*" maxLength={80} value={form.city} onChange={e => set("city", e.target.value)} /></div>
          </div>
          <StreamSelect id="parent" label="What would your parents prefer? (optional)" value={form.parent_preferred_stream} onChange={v => set("parent_preferred_stream", v)} />
          <label htmlFor="clarity" className="form-label">How confident are you about your stream? <strong>{form.clarity_before} of 5</strong></label>
          <input id="clarity" type="range" className="form-range" min={1} max={5} value={form.clarity_before} onChange={e => set("clarity_before", Number(e.target.value))} />
          <div className="form-check my-3">
            <input id="consent" type="checkbox" className="form-check-input" required checked={form.parent_consent} onChange={e => set("parent_consent", e.target.checked)} />
            <label htmlFor="consent" className="form-check-label">My parent or guardian agrees to my taking this. My school, city and results are saved; my name and answers are not. An AI service receives my quiz answers, scores, stream choice and parent preference, without my name or school.</label>
            <div><a href="/privacy" target="_blank" rel="noopener">Read the privacy page</a></div>
          </div>
          <button className="btn btn-primary btn-lg w-100">Start the assessment</button>
        </form>
      </div>
      <section className="mt-5">
        <h2 className="h3 mb-4">What you’ll get</h2>
        <div className="row g-3">
          {FEATURES.map(([title, text, icon]) => (
            <div className="col-md-4" key={title}><div className="panel feature">
              <span className="icon"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={icon} /></svg></span>
              <h3 className="h5">{title}</h3><p className="mb-0">{text}</p>
            </div></div>))}
        </div>
      </section>
    </>
  );
}

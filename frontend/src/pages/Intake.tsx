import { FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api, Intake as Data, STREAMS, Stream } from "../api";
import { useAsync, useSessionState } from "../hooks";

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

export default function Intake() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [name, setName] = useSessionState("name", "");
  const [form, setForm] = useSessionState<Data>("intake", emptyIntake);
  const { data } = useAsync(api.publicStats);
  const set = <K extends keyof Data>(k: K, v: Data[K]) => setForm(f => ({ ...f, [k]: v }));

  function submit(e: FormEvent) {
    e.preventDefault();
    set("utm_campaign", params.get("utm_campaign")?.slice(0, 80) ?? form.utm_campaign);
    navigate("/assess");
  }

  return (
    <div className="row g-4 g-lg-5">
      <div className="col-lg-5">
        <h1 className="display-6">PCM or PCB? Test both before you choose</h1>
        <p className="lead">13 questions for Class 10 CBSE students, including short physics and biology problems. Compare both science streams, their entrance exams and what to try this summer.</p>
        {!!data?.total_assessed && <p className="text-secondary">Assessments completed so far: {data.total_assessed}</p>}
      </div>
      <div className="col-lg-7">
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
          </div>
          <button className="btn btn-primary btn-lg w-100">Start the assessment</button>
        </form>
      </div>
    </div>
  );
}

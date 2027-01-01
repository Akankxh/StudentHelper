import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { api, Report } from "../api";
import { useAsync, useSessionState } from "../hooks";
import { ErrorBox, Spinner } from "../components/ui";
import { emptyIntake } from "./Intake";
import Analysing from "../components/Analysing";
import { Flight, Typed } from "../components/Quest";
import Ship from "../components/Ship";
import Turnstile, { SITE_KEY } from "../components/Turnstile";

export default function Assess() {
  const navigate = useNavigate();
  const [intake] = useSessionState("intake", emptyIntake);
  const [answers, setAnswers] = useSessionState<Record<string, number>>("answers-v2", {});
  const [index, setIndex] = useSessionState("index-v2", 0);
  const [, setReport] = useSessionState<Report | null>("report", null);
  // Same id on every retry, so one student is saved once.
  const [requestId] = useSessionState<string | null>("requestId", crypto.randomUUID?.() ?? null);
  const [ready, setReady] = useSessionState("ready", false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [token, setToken] = useState("");
  const { data: questions, loading, error: loadError, retry } = useAsync(api.questions);

  if (!intake.parent_consent || !intake.school_name) return <Navigate to="/" replace />;
  if (loading) return <><Spinner /><p className="text-center">The server may take up to a minute to wake up.</p></>;
  if (!questions) return <ErrorBox message={loadError ?? "No questions found."} onRetry={retry} />;

  if (sending) return <Analysing />;

  if (!ready) return (
    <div className="narrow panel text-center">
      <h1 className="h3">Before you start</h1>
      <p><strong>Keep a pen and paper with you.</strong> Some questions test maths, physics, biology and logical reasoning.</p>
      <p>There are {questions.length} questions. Set aside about 20 minutes, work on your own without a calculator or searching, and choose “I’m not sure” if you don’t know.</p>
      <button className="btn btn-primary" onClick={() => setReady(true)}>I’m ready</button>
    </div>
  );
  const q = questions[Math.min(index, questions.length - 1)];
  const last = index === questions.length - 1;
  const chosen = answers[q.id];

  async function finish() {
    setSending(true); setError("");
    try {
      const report = await api.assess({ ...intake, target_stream: intake.mode === "decided" ? intake.target_stream : null, answers, request_id: requestId }, token);
      sessionStorage.setItem("report", JSON.stringify(report));
      setReport(report);
      ["answers-v2", "index-v2", "requestId", "ready"].forEach(k => sessionStorage.removeItem(k));
      navigate(`/results/${report.assessment_id}`);
    } catch (e) { setError((e as Error).message); setSending(false); setToken(""); } // tokens work only once
  }

  return (
    <div className="narrow">
      <Ship answered={questions.filter(item => answers[item.id] !== undefined).length} total={questions.length} />
      <Flight index={index} total={questions.length} block={q.block} />
      <fieldset key={q.id} className="panel quest">
        <legend className="mb-3"><Typed text={q.text} /></legend>
        {q.block === 1 && q.options.length > 4 ? (
          <div key={q.id}>
            <div className="scale">
              {q.options.map((option, i) => (
                <label key={i}>
                  <input type="radio" className="visually-hidden" name={q.id} checked={chosen === i} onChange={() => setAnswers(a => ({ ...a, [q.id]: i }))} />
                  <span aria-hidden="true" />
                  <span className="visually-hidden">{option}</span>
                </label>))}
            </div>
            <div className="d-flex justify-content-between small fw-semibold" aria-hidden="true"><span>Less likely</span><span>Most likely</span></div>
          </div>
        ) : (
          <>
        {q.options.map((option, i) => (
          <div key={`${q.id}-${i}`}>
            <input type="radio" className="btn-check" name={q.id} id={`${q.id}-${i}`} checked={chosen === i} onChange={() => setAnswers(a => ({ ...a, [q.id]: i }))} />
            <label className="btn btn-outline-primary w-100 text-start mb-2 p-3" htmlFor={`${q.id}-${i}`}>{option}</label>
          </div>))}
          </>)}
      </fieldset>
      {error && <div className="mt-3"><ErrorBox message={error} /></div>}
      {last && SITE_KEY && <Turnstile onToken={setToken} />}
      <div className="d-flex justify-content-between mt-3">
        <button className="btn btn-outline-secondary" onClick={() => (index ? setIndex(index - 1) : navigate("/"))}>Back</button>
        <button className="btn btn-primary px-4" disabled={chosen === undefined || sending || (last && !!SITE_KEY && !token)} onClick={last ? finish : () => setIndex(index + 1)}>
          {sending ? "Preparing…" : last ? "See my results" : "Next"}
        </button>
      </div>
    </div>
  );
}

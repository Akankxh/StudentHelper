import { FormEvent, useState } from "react";
import Page from "../components/Page";
const number = import.meta.env.VITE_COORDINATOR_WHATSAPP;

export default function AskSenior() {
  const [stream, setStream] = useState("PCM");
  const [question, setQuestion] = useState("");

  function send(e: FormEvent) {
    e.preventDefault();
    const text = `I am a parent/guardian. We would like to ask a ${stream} senior: ${question}`;
    window.open(`https://wa.me/${number}?text=${encodeURIComponent(text)}`, "_blank", "noopener,noreferrer");
  }

  return (
    <Page title="Ask a senior">
      <p><strong>Parents, please send this from your own phone.</strong> A coordinator passes questions on. Students are never put in direct contact with a volunteer, and replies come to the parent.</p>
      {!number ? <div className="alert alert-info mb-0">We’re still finding volunteers. This opens soon.</div> : (
        <form onSubmit={send}>
          <label htmlFor="stream" className="form-label">Stream</label>
          <select id="stream" className="form-select mb-3" value={stream} onChange={e => setStream(e.target.value)}><option>PCM</option><option>PCB</option></select>
          <label htmlFor="q" className="form-label">Question (no names, school or contact details)</label>
          <textarea id="q" className="form-control mb-3" rows={3} maxLength={400} required value={question} onChange={e => setQuestion(e.target.value)} />
          <div className="form-check mb-3"><input id="parent" type="checkbox" className="form-check-input" required />
            <label htmlFor="parent" className="form-check-label">I am the parent or guardian. I know WhatsApp will show my number to the coordinator.</label></div>
          <button className="btn btn-success">Open WhatsApp</button>
        </form>)}
    </Page>
  );
}

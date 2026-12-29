import { Link, useLocation } from "react-router-dom";

export default function Landing() {
  const { search } = useLocation(); // keeps ?utm_campaign from WhatsApp links
  const start = { pathname: "/start", search };
  const gets = [["Compare both streams", "Fit scores for PCM and PCB, and an honest note when they are too close to call."],
    ["Explore careers", "Degree routes, what AI may automate and where people still matter."],
    ["Test before you choose", "Small weekend experiments and talking points for home."]];
  return (<>
    <section className="text-center py-3 py-md-5 narrow">
      <h1 className="display-6">PCM or PCB? Test both before you choose</h1>
      <p className="lead">A short, free quiz for Class 10 CBSE students and their parents.</p>
      <Link to={start} className="btn btn-primary btn-lg">Start the assessment</Link>
      <p className="mt-2"><Link to="/guides/pcm-vs-pcb">Or read the PCM vs PCB guide</Link></p>
    </section>
    <div className="row g-3">
      {gets.map(([t, d]) => <div className="col-md-4" key={t}><div className="panel h-100"><h2 className="h5">{t}</h2><p className="mb-0">{d}</p></div></div>)}
      <section className="col-12"><div className="panel">
        <h2 className="h5">Sample report <span className="badge text-bg-secondary">Example only</span></h2>
        <p className="mb-1">Science (PCM) 68% · Science (PCB) 61%</p>
        <p className="mb-1">These are close. Try one more sample lesson in each before deciding.</p>
        <p className="mb-0">This weekend: build a paper bridge, then run a simple reaction-time test, and note which you wanted to repeat.</p>
      </div></section>
      <section className="col-12"><div className="panel">
        <h2 className="h5">Who built this</h2>
        <p className="mb-0">Akanksh, a software developer. I’m not a certified counsellor, so use this as a starting point and talk to your teachers. <Link to="/methodology">See how scoring works</Link>.</p>
      </div></section>
    </div>
  </>);
}

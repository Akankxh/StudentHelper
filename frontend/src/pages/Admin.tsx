import { FormEvent, useState } from "react";
import { AdminStats, api, STREAMS, Stream } from "../api";
import { ErrorBox } from "../components/ui";

export default function Admin() {
  const [key, setKey] = useState("");
  const [stats, setStats] = useState<AdminStats>();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function load(e: FormEvent) {
    e.preventDefault(); setLoading(true); setError("");
    try { setStats(await api.admin(key)); }
    catch (err) { setStats(undefined); setError((err as Error).message); }
    finally { setLoading(false); }
  }
  const pct = (v: number) => `${Math.round(v * 100)}%`;

  return (<>
    <h1>Admin dashboard</h1>
    <form className="input-group mb-3 narrow mx-0" onSubmit={load}>
      <input type="password" className="form-control" aria-label="Admin key" placeholder="Admin key" required value={key} onChange={e => setKey(e.target.value)} />
      <button className="btn btn-primary" disabled={loading}>{loading ? "Loading…" : "View stats"}</button>
    </form>
    {error && <ErrorBox message={error} />}
    {stats && <>
      <div className="row g-3 mb-4">
        {[["Completed", stats.total], ["App opens", stats.app_opens], ["WhatsApp shares", pct(stats.whatsapp_rate)], ["PDF saves", pct(stats.pdf_rate)],
          [`Clarity lift (${stats.clarity_responses} replies)`, stats.avg_clarity_lift?.toFixed(1) ?? "No data"]].map(([label, value]) =>
          <div className="col-6 col-lg" key={label}><div className="panel h-100"><div className="fs-3">{value}</div><div>{label}</div></div></div>)}
      </div>
      <div className="row g-4">
        {[["Schools", Object.entries(stats.schools)], ["Top stream", Object.entries(stats.stream_pct).map(([k, v]) => [STREAMS[k as Stream], `${v}%`])]].map(([title, rows]) =>
          <div className="col-md-6" key={title as string}><div className="panel"><h2 className="h5">{title as string}</h2>
            <table className="table mb-0"><tbody>{(rows as [string, string | number][]).map(([k, v]) => <tr key={k}><th scope="row">{k}</th><td className="text-end">{v}</td></tr>)}</tbody></table></div></div>)}
      </div>
    </>}
  </>);
}

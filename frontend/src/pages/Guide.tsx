import Page from "../components/Page";
import { PCM_VS_PCB as g } from "../content/guides";

export default function Guide() {
  return (
    <Page title={g.title}>
      <p className="small text-secondary">Written {g.checked} and not yet verified against official bulletins. Confirm on the official sites below.</p>
      <div className="table-responsive"><table className="table">
        <thead><tr><th scope="col"><span className="visually-hidden">Topic</span></th><th scope="col">PCM</th><th scope="col">PCB</th></tr></thead>
        <tbody>{g.rows.map(([k, a, b]) => <tr key={k}><th scope="row">{k}</th><td>{a}</td><td>{b}</td></tr>)}</tbody>
      </table></div>
      <p>Taking all four (PCMB) keeps more routes open but adds a heavy workload. Ask whether your school offers it.</p>
      <h2 className="h5">Official sites</h2>
      <ul>{g.sources.map(([name, url]) => <li key={url}><a href={url} target="_blank" rel="noopener noreferrer">{name}</a></li>)}</ul>
    </Page>
  );
}

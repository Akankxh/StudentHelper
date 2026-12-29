import Page from "../components/Page";

export default function Methodology() {
  return (
    <Page title="How this works" updated="29 December 2026">
      <h2 className="h5">Scoring</h2>
      <p>13 questions add points to PCM and PCB. Four groups are weighted: school subjects 30%, thinking style 25%, exam and study path 25%, sample problems 20%. Each score is the share of available points.</p>
      <p>A gap under 10 is shown as too close to call. If both are under 40, neither stands out.</p>
      <h2 className="h5">AI and career tracks</h2>
      <p>Scores come from fixed rules. AI may write extra guidance, which code checks and a second AI reviews. If that fails, you get the standard report. Career tracks are written by us and ranked from your answers.</p>
      <h2 className="h5">Limits</h2>
      <p>The questions and weights have not been scientifically validated or yet reviewed by a counsellor. One sample problem per subject says little about ability. Statements about 2032 are informed guesses.</p>
    </Page>
  );
}

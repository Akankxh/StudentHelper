import { useEffect, useState } from "react";

const STEPS = ["Scoring your answers", "Comparing PCM and PCB", "Writing your guidance", "Double-checking the advice"];

export default function Analysing() {
  const [step, setStep] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setStep(s => Math.min(s + 1, STEPS.length - 1)), 2500);
    return () => clearInterval(timer);
  }, []);
  return (
    <div className="narrow text-center py-5" role="status" aria-live="polite">
      <div className="orbit" aria-hidden="true"><i /><i /><i /></div>
      <h2 className="h4 mt-4">{STEPS[step]}…</h2>
      <p className="text-secondary">This can take up to half a minute. Keep this page open.</p>
    </div>
  );
}

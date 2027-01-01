import { useEffect, useState } from "react";

/** Types the question out. The full text holds its space, so nothing jumps. */
export function Typed({ text }: { text: string }) {
  const [n, setN] = useState(() => matchMedia("(prefers-reduced-motion: reduce)").matches ? text.length : 0);
  useEffect(() => {
    const timer = setInterval(() => setN(v => Math.min(v + 2, text.length)), 24);
    return () => clearInterval(timer);
  }, [text]);
  return (<>
    <span className="visually-hidden">{text}</span>
    <span aria-hidden="true">{text.slice(0, n)}{n < text.length && <b className="caret" />}<span className="invisible">{text.slice(n)}</span></span>
  </>);
}

const STAGES = ["Interests", "Reasoning", "Study habits"];

export function Flight({ index, total, block }: { index: number; total: number; block: number }) {
  return (
    <div className="mb-4">
      <div className="hud"><span aria-live="polite">Question {index + 1} of {total}</span><span>{STAGES[block - 1]}</span></div>
      <div className="flight" aria-hidden="true">
        <div className="trail" style={{ width: `${((index + 1) / total) * 100}%` }}>
          <svg className="rocket" viewBox="0 0 16 9" width="48" height="27" shapeRendering="crispEdges">
            <path className="flame" fill="#ffb020" d="M0 3h2v3H0zM2 4h2v1H2z" />
            <path fill="#ff5c9a" d="M4 1h3v2H4zM4 6h3v2H4z" />
            <path fill="#f4f2ff" d="M4 3h8v3H4zM12 4h3v1h-3z" />
            <path fill="#35d6ff" d="M9 4h2v1H9z" />
          </svg>
        </div>
      </div>
    </div>
  );
}

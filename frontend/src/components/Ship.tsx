import { useEffect } from "react";

/** The ship and sky climb with each newly answered question. */
export default function Ship({ answered, total }: { answered: number; total: number }) {
  const altitude = total ? answered / total : 0;
  useEffect(() => {
    document.documentElement.style.setProperty("--alt", String(altitude));
    return () => { document.documentElement.style.removeProperty("--alt"); };
  }, [altitude]);

  return (
    <div className="d-print-none" aria-hidden="true">
      {/* A new key restarts the boost animation. */}
      {answered > 0 && <div key={`warp-${answered}`} className="warp" />}
      <div className="ship-lane">
        <div key={answered} className={answered ? "ship boost" : "ship"}>
          <svg viewBox="0 0 12 20" width="100%" shapeRendering="crispEdges">
            <path className="flame" fill="#ffb020" d="M4 14h4v3H7v3H5v-3H4z" />
            <path fill="#ff5c9a" d="M1 10h2v5H1zM9 10h2v5H9z" />
            <path fill="#f4f2ff" d="M5 0h2v2h1v2h1v10H3V4h1V2h1z" />
            <path fill="#35d6ff" d="M5 5h2v3H5z" />
          </svg>
        </div>
      </div>
    </div>
  );
}

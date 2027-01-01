// Animated night sky behind every page. Decorative only.
const stars = (count: number, seed: number) => Array.from({ length: count }, (_, i) => {
  const at = (k: number) => Math.floor((Math.abs(Math.sin((i + 1) * k + seed)) * 10000) % 100);
  return `${at(12.9898)}vw ${at(78.233)}vh 0 0 ${i % 7 === 0 ? "#7ce7ff" : i % 11 === 0 ? "#ff8fc7" : "#fff"}`;
}).join(",");
const layers = [stars(90, 1), stars(45, 2), stars(18, 3)];

export default function Sky() {
  return (
    <div className="sky d-print-none" aria-hidden="true">
      {layers.map((boxShadow, i) => <div key={i} className={`stars s${i}`}><i style={{ boxShadow }} /><i style={{ boxShadow }} /></div>)}
      <div className="shooting" /><div className="shooting late" />
      <div className="planet" />
      <div className="city far" /><div className="city" />
    </div>
  );
}

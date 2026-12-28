import { STREAMS, Stream } from "../api";

export const Spinner = () => <div className="text-center py-5"><div className="spinner-border text-primary" role="status"><span className="visually-hidden">Loading</span></div></div>;

export const ErrorBox = ({ message, onRetry }: { message: string; onRetry?: () => void }) => (
  <div className="alert alert-danger d-flex flex-wrap gap-2 justify-content-between align-items-center" role="alert">
    <span>{message}</span>
    {onRetry && <button className="btn btn-sm btn-outline-danger" onClick={onRetry}>Try again</button>}
  </div>
);

export const FitBar = ({ stream, value, strong }: { stream: Stream; value: number; strong?: boolean }) => (
  <div className="mb-3">
    <div className="d-flex justify-content-between gap-2"><span className={strong ? "fw-semibold" : ""}>{STREAMS[stream]}</span><span>{value}%</span></div>
    <div className="progress" role="progressbar" aria-label={STREAMS[stream]} aria-valuenow={value} aria-valuemin={0} aria-valuemax={100}>
      <div className={`progress-bar ${strong ? "" : "bg-secondary"}`} style={{ width: `${value}%` }} />
    </div>
  </div>
);

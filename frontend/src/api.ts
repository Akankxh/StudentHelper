export type Stream = "PCM" | "PCB";
export const STREAMS: Record<Stream, string> = { PCM: "Science (PCM)", PCB: "Science (PCB)" };
export interface Question { id: string; block: number; text: string; options: string[] }
export interface Intake {
  school_name: string; city: string; mode: "decided" | "undecided";
  target_stream: Stream | null; parent_preferred_stream: Stream | null;
  parent_consent: boolean; clarity_before: number; utm_campaign: string | null;
}
export interface CareerTrack {
  stream: Stream; track_name: string; tagline: string; target_degrees: string[]; entrance_exams: string[];
  what_ai_automates: string; human_edge_2032: string; emerging_roles: string[];
  weekend_micro_experiment: string; fit: number; why_this_fits_you: string;
}
export interface Report {
  assessment_id: string; scores: Record<Stream, number>; top_stream: Stream; close: boolean; runner_up_stream: Stream;
  reasons: string[]; watch_outs: string[];
  roadmaps: Partial<Record<Stream, { subjects: string; exams: string; ai_automates: string; roles_2032: string; summer_plan: string[] }>>;
  alignment: { parent: Stream | null; matches: boolean | null; talking_points: string[] };
  note: string;
  career_tracks?: CareerTrack[]; adjacent_tracks?: CareerTrack[];
  ai: { stream: Stream; summary: string; next_steps: string[]; resources: { source: string; title: string; url: string; published?: string | null }[];
    paths: Partial<Record<Stream, { exams: string[]; ai_automates: string; growing_roles: string; summer_plan: string[] }>>; talking_points: string[] } | null;
}
export interface AdminStats {
  total: number; app_opens: number; schools: Record<string, number>; stream_pct: Record<string, number>;
  whatsapp_rate: number; pdf_rate: number; avg_clarity_lift: number | null; clarity_responses: number;
}

const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, { ...init, headers: { "Content-Type": "application/json", ...init.headers } });
  } catch {
    throw new Error("Can't reach the server. Check your connection and try again.");
  }
  if (!res.ok) throw new Error(res.status === 401 ? "That admin key is incorrect." : res.status === 403 ? "The security check failed. Complete it again and retry." : res.status === 429 ? "Too many requests from your network. Wait a minute and try again." : `The request failed (error ${res.status}). Try again.`);
  return (res.status === 204 ? undefined : await res.json()) as T;
}

export const api = {
  open: () => request<void>("/api/open", { method: "POST" }),
  publicStats: () => request<{ total_assessed: number }>("/api/stats/public"),
  questions: () => request<Question[]>("/api/questions"),
  assess: (body: Intake & { answers: Record<string, number>; request_id: string | null }, token: string) => request<Report>("/api/assess", { method: "POST", body: JSON.stringify(body), headers: { "CF-Turnstile-Response": token } }),
  feedback: (id: string, body: object) => request<void>(`/api/assess/${id}/feedback`, { method: "PATCH", body: JSON.stringify(body) }),
  remove: (id: string) => request<void>(`/api/assess/${id}`, { method: "DELETE" }),
  admin: (key: string) => request<AdminStats>("/api/admin/stats", { headers: { "X-Admin-Key": key } }),
};

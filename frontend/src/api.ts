const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export type Verdict = "in_scope" | "ambiguous" | "out_of_scope";
export type Tone = "warm" | "neutral" | "firm";

export interface ClauseItem {
  clause_ref: string;
  category: "deliverable" | "exclusion" | "revision" | "deadline" | "price" | "other";
  text: string;
}

export interface ScopeLedger {
  deliverables: string[];
  exclusions: string[];
  revision_rounds: number | null;
  deadline: string | null;
  price: string | null;
  clauses: ClauseItem[];
}

export interface Project {
  id: number;
  title: string;
  client_email: string | null;
  ledger_json: ScopeLedger;
  confirmed: boolean;
  created_at: string;
}

export interface CheckedMessage {
  id: number;
  project_id: number;
  source: string;
  sender: string | null;
  body_redacted: string;
  verdict: Verdict;
  confidence: number;
  cited_clause_ref: string | null;
  cited_quote: string | null;
  rationale: string | null;
  verified: boolean;
  est_hours_min: number | null;
  est_hours_max: number | null;
  est_price: number | null;
  draft_reply: string | null;
  draft_change_order: string | null;
  tone: Tone;
  dismissed: boolean;
  created_at: string;
}

export interface PastTask {
  id: number;
  description: string;
  actual_hours: number;
  created_at: string;
}

export interface Analytics {
  total_checked: number;
  out_of_scope_count: number;
  ambiguous_count: number;
  in_scope_count: number;
  dismissed_count: number;
  hours_caught: number;
  revenue_recovered: number;
  llm_total_cost_usd: number;
  avg_latency_ms: number;
}

export interface UserProfile {
  id: number;
  email: string;
  hourly_rate: number;
  gmail_connected: boolean;
}

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, init);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  getMe: () => req<UserProfile>("/me"),
  updateRate: (hourly_rate: number) =>
    req<UserProfile>("/me", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hourly_rate }),
    }),
  getGoogleAuthUrl: () => req<{ auth_url: string }>("/auth/google"),

  listProjects: () => req<Project[]>("/projects"),
  createProject: (formData: FormData) =>
    req<Project>("/projects", { method: "POST", body: formData }),
  confirmLedger: (projectId: number, ledger: ScopeLedger) =>
    req<{ id: number; confirmed: boolean; indexed_clauses: number }>(
      `/projects/${projectId}/ledger`,
      {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(ledger),
      }
    ),
  deleteProject: (projectId: number) =>
    req<{ deleted: number }>(`/projects/${projectId}`, { method: "DELETE" }),

  listMessages: (projectId: number) =>
    req<CheckedMessage[]>(`/projects/${projectId}/messages`),
  checkMessage: (projectId: number, body: string, sender: string, tone: Tone) =>
    req<CheckedMessage>(`/projects/${projectId}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ body, sender: sender || null, tone }),
    }),
  redraft: (projectId: number, msgId: number, tone: Tone) =>
    req<CheckedMessage>(`/projects/${projectId}/messages/${msgId}/redraft`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tone }),
    }),
  toggleDismiss: (projectId: number, msgId: number) =>
    req<{ id: number; dismissed: boolean }>(
      `/projects/${projectId}/messages/${msgId}/dismiss`,
      { method: "PATCH" }
    ),
  syncGmail: (projectId: number) =>
    req<{ status: string }>(`/projects/${projectId}/sync-gmail`, { method: "POST" }),

  listPastTasks: () => req<PastTask[]>("/past-tasks"),
  addPastTask: (description: string, actual_hours: number) =>
    req<PastTask>("/past-tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ description, actual_hours }),
    }),

  getAnalytics: () => req<Analytics>("/analytics"),
};

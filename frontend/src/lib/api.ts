export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export type FieldMeta = { name: string; label: string; step: number; type: string; unit: string | null; min: number | null; max: number | null; help: string; used_by: string; options?: string[]; nullable?: boolean };
export type Metadata = { model_name: string; version: string; steps: Record<string, string>; step_4_note: string; fields: FieldMeta[] };
export type Why = { summary: string; raised_score: string[]; lowered_score: string[]; text: string };
export type ModelResult = { pd: number; score: number; approved: boolean; why: Why };
export type Applicant = {
  id: number; identity: { name_tag: string };
  inputs: { values: Record<string, unknown> };
  audit: { date_of_birth: string; state: string; fairness_attributes: Record<string, unknown>; traditional_inputs: Record<string, unknown> };
  scoring: { cs_pd: number; cs_score: number; cs_decision: boolean; cs_why: Why; trad_decision: boolean; trad_why: string; model_version: string; warnings: string[] };
  transfer: { values: { se_only: ModelResult; with_transfer: ModelResult } } | null;
  created_at: string; updated_at: string;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const demoKey = typeof window === "undefined" ? null : window.sessionStorage.getItem("creditsaathi_demo_key");
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { "Content-Type": "application/json", ...(demoKey ? { "X-Demo-Key": demoKey } : {}), ...init?.headers } });
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { error?: { message?: string } } | null;
    throw new Error(body?.error?.message ?? `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export function saveDemoKey(key: string) {
  window.sessionStorage.setItem("creditsaathi_demo_key", key);
}

export const api = {
  metadata: () => request<Metadata>("/meta/fields"),
  applicants: (search = "") => request<Applicant[]>(`/applicants${search ? `?search=${encodeURIComponent(search)}` : ""}`),
  applicant: (id: number) => request<Applicant>(`/applicants/${id}`),
  create: (form: Record<string, unknown>) => request<Applicant>("/applicants", { method: "POST", body: JSON.stringify(form) }),
  update: (id: number, form: Record<string, unknown>) => request<Applicant>(`/applicants/${id}`, { method: "PUT", body: JSON.stringify(form) }),
  remove: (id: number) => request<void>(`/applicants/${id}`, { method: "DELETE" }),
  overview: () => request<Overview>("/overview"),
  fairness: () => request<Fairness>("/fairness"),
  transfer: () => request<Transfer>("/transfer"),
};

type Summary = { approved: number; declined: number; approval_rate: number | null };
export type Overview = { total_applicants: number; traditional: Summary; creditsaathi: Summary; agreement: { count: number; rate: number | null } };
export type Fairness = { total_applicants: number; audit_only_fields: string[]; dimensions: Record<string, { group: string; total: number; approved: number; approval_rate: number | null }[]>; applicants: { id: number; name_tag: string; groups: Record<string, string>; creditsaathi_approved: boolean; traditional_approved: boolean }[] };
export type Transfer = { total_self_employed: number; systems: Record<string, Summary>; applicants: { id: number; name_tag: string; decisions: Record<string, boolean> }[] };

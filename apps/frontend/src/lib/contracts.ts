import type { InputMode, Risk } from "../types";
export type Analysis = {
  id: string; access_token?: string; created_at: string; expires_at: string;
  input_type: InputMode; redacted_input: string; risk_score: number; risk_level: "low" | "medium" | "high";
  evidence: { code: string; title: string; description: string; weight: number }[];
  checks: Record<string, string>;
  url_results: { host: string; lexical_flags: string[]; reputation: { status: string; reason?: string }; community: { status: string; accepted_count: number; score_contribution: number } }[];
  limitations: string[]; recommendations: string[]; version: string;
};
export type OcrJob = { id: string; access_token: string; status: "queued" | "processing" | "completed" | "failed"; extracted_text?: string | null; error_code?: string | null; expires_at?: string };
export type HistoryDetail = { id: string; created_at: string; expires_at: string; snapshot: { input_type: InputMode; redacted_input: string; analyzed_at: string; result: Pick<Analysis, "risk_score" | "risk_level" | "evidence" | "checks" | "url_results" | "limitations" | "recommendations" | "version"> } };
export const riskOf = (a: Analysis): Risk => ({ low: "safe", medium: "suspicious", high: "danger" } as const)[a.risk_level];
export const RISK_COPY: Record<Risk, string> = { danger: "Risiko tinggi", suspicious: "Perlu diwaspadai", safe: "Belum ada pola kuat" };
export const RESULT_HEADLINE: Record<Risk, string> = { danger: "Jangan ikuti permintaan dalam pesan ini", suspicious: "Verifikasi sebelum melanjutkan", safe: "Tetap periksa konteks sebelum bertindak" };
export const messageOf = (e: unknown) => e instanceof Error ? e.message : "Permintaan gagal. Coba lagi.";
export const checkLabel = (s: string) => ({ not_checked: "Tidak diperiksa", not_configured: "Belum dikonfigurasi", not_measured: "Belum diukur", operational: "Beroperasi", completed: "Selesai", checked: "Diperiksa", unavailable: "Tidak tersedia", not_evaluated: "Belum dievaluasi" } as Record<string, string>)[s] || s.replaceAll("_", " ");

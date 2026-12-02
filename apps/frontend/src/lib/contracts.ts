import type { InputMode, Risk } from "../types";
export type AiSignal = {
  task: "text" | "url"; status: "completed" | "error" | "unavailable"; code?: string | null;
  model_score: number | null; label: string | null; threshold: number | null; calibrated: boolean;
  model_version: string | null; dataset_version?: string | null; preprocessing_version?: string | null;
  adapter_version?: string; duration_ms: number; truncated: boolean; url_index?: number; used_for_score?: boolean;
};
export type MetricValue = number | null | { [key: string]: MetricValue };
export type ModelMetadata = {
  name: string; version: string | null; kind: string; evaluation_status: string;
  evaluation_metrics: Record<string, MetricValue> | null; runtime_status?: string; code?: string | null;
  evaluation_split?: string | null; evaluation_sample_count?: number | null; threshold?: number | null;
  provisional?: boolean | null; gate_passed?: boolean | null; score_calibrated?: boolean;
  contributes_to_risk_score?: boolean; adapter_version?: string;
};
export type ScoreBreakdown = {
  policy_version: string; ai_weight: number; rules_weight: number; ai_index: number;
  selected_signal: { task: string; url_index?: number | null }; ai_points: number;
  rules_normalized: number; rules_points: number; base_score: number; community_requested: number;
  community_applied: number; community_limited: boolean; final_score: number;
  calibrated: boolean; evidence_weights_additive: boolean;
};
export type RiskPolicy = { version: string; ai_weight?: number; rules_weight?: number; medium_threshold?: number; high_threshold?: number; community_cap?: number; community_can_create_high?: boolean; evaluation_split?: string; evaluation_status?: string; independent_test_evaluated?: boolean; validation?: Record<string, unknown> };
export type Analysis = {
  id: string; access_token?: string; created_at: string; expires_at: string;
  input_type: InputMode; redacted_input: string; risk_score: number; risk_level: "low" | "medium" | "high";
  evidence: { code: string; title: string; description: string; weight: number }[];
  checks: Record<string, string>;
  url_results: { host: string; lexical_flags: string[]; reputation: { status: string; reason?: string }; community: { status: string; accepted_count: number; score_contribution: number } }[];
  limitations: string[]; recommendations: string[]; version: string;
  ai_signals?: AiSignal[]; models?: ModelMetadata[]; risk_policy_version?: string | null; score_breakdown?: ScoreBreakdown | null;
};
export type OcrJob = { id: string; access_token: string; status: "queued" | "processing" | "completed" | "failed"; extracted_text?: string | null; error_code?: string | null; expires_at?: string; status_url?: string };
export type HistoryDetail = { id: string; created_at: string; expires_at: string; snapshot: { input_type: InputMode; redacted_input: string; analyzed_at: string; result: Pick<Analysis, "risk_score" | "risk_level" | "evidence" | "checks" | "url_results" | "limitations" | "recommendations" | "version" | "ai_signals" | "models" | "risk_policy_version" | "score_breakdown"> } };
export function riskOf(a: Analysis): Risk {
  switch (a.risk_level) { case "low": return "safe"; case "medium": return "suspicious"; case "high": return "danger"; default: throw new Error("Tingkat risiko dari backend tidak dikenali."); }
}
export function validateAnalysis(a: Analysis): Analysis {
  if (!a || typeof a.id !== "string" || !["text", "url", "screenshot"].includes(a.input_type) || !["low", "medium", "high"].includes(a.risk_level) || !Number.isInteger(a.risk_score) || a.risk_score < 0 || a.risk_score > 100 || !Array.isArray(a.evidence) || !Array.isArray(a.url_results) || !Array.isArray(a.limitations) || !Array.isArray(a.recommendations) || !a.checks || typeof a.checks !== "object" || typeof a.redacted_input !== "string" || typeof a.version !== "string") throw new Error("Respons analisis tidak sesuai kontrak backend. Tidak ada hasil risiko yang ditampilkan.");
  return a;
}
export function analysisPayload(source: InputMode, input: string, job?: OcrJob | null) {
  const text = input.trim();
  if (!text) throw new Error("Masukan tidak boleh kosong.");
  if (source === "url") {
    let url: URL; try { url = new URL(text); } catch { throw new Error("Masukkan URL HTTP atau HTTPS yang valid."); }
    if (text.length > 2048 || !["http:", "https:"].includes(url.protocol) || !url.hostname || url.username || url.password) throw new Error("Masukkan URL HTTP atau HTTPS yang valid tanpa kredensial (maksimal 2048 karakter).");
    return { input_type: source, url: text };
  }
  if (text.length > 10000) throw new Error("Teks maksimal 10000 karakter.");
  if (source === "screenshot") {
    if (!job || job.status !== "completed" || !job.access_token || (job.expires_at && Date.parse(job.expires_at) <= Date.now())) throw new Error("Tinjau hasil OCR yang masih berlaku sebelum analisis.");
    return { input_type: source, text, ocr_job_id: job.id, ocr_access_token: job.access_token };
  }
  return { input_type: source, text };
}
export const RISK_COPY: Record<Risk, string> = { danger: "Bahaya", suspicious: "Mencurigakan", safe: "Risiko rendah" };
export const RESULT_HEADLINE: Record<Risk, string> = { danger: "Jangan ikuti permintaan dalam pesan ini", suspicious: "Verifikasi sebelum melanjutkan", safe: "Tetap periksa konteks sebelum bertindak" };
export const messageOf = (e: unknown) => e instanceof Error ? e.message : "Permintaan gagal. Coba lagi.";
export const checkLabel = (s: string) => ({ not_checked: "Tidak diperiksa", not_configured: "Belum dikonfigurasi", not_measured: "Belum diukur", operational: "Beroperasi", completed: "Selesai", checked: "Diperiksa", unavailable: "Tidak tersedia", not_evaluated: "Belum dievaluasi", not_applicable: "Tidak berlaku", incomplete: "Tidak lengkap", error: "Gagal", ready: "Siap", validation_candidate: "Kandidat validasi", test_gate_passed: "Lulus gate test", final_unavailable: "Model final tidak tersedia", trained_final: "Model terlatih final", trained_candidate: "Model terlatih kandidat", rules_baseline: "Aturan dasar" } as Record<string, string>)[s] || s.replaceAll("_", " ");

export const formatNumber = (value: number, digits = 2) => value.toLocaleString("id-ID", { maximumFractionDigits: digits });
export const policyTitle = (a: Analysis) => a.score_breakdown ? "Penilaian gabungan AI, aturan, dan komunitas" : a.ai_signals?.length ? "Penilaian aturan dengan sinyal AI terpisah" : "Penilaian berbasis aturan";

import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { useAuth } from "../../auth/AuthProvider";
import ModelDetails from "../ModelDetails";
import type { ModelMetadata as Model, RiskPolicy } from "../../lib/contracts";
import { checkLabel, messageOf, formatNumber } from "../../lib/contracts";
type Report = { id: string; target_type: string; target: string; reason: string; status: string; created_at: string; decisions?: { decision: string; reason: string; created_at: string; admin_id: string }[] };
type Feedback = { id: string; score: number; risk_level: string; version: string; helpful: boolean; verdict: string; comment: string | null; created_at: string };
type Summary = { analyses: { analysis_count: number; risk_distribution: Record<string, number> }; reports: Record<string, number>; feedback_count: number; service_status: Record<string, string> };
const statuses = { pending: "Menunggu", accepted: "Diterima", rejected: "Ditolak", duplicate: "Duplikat" };
export default function AdminSheet({ onClose }: { onClose: () => void }) {
  const auth = useAuth(); const authRef = useRef(auth); authRef.current = auth;
  const [summary, setSummary] = useState<Summary | null>(null); const [tab, setTab] = useState("reports");
  const [status, setStatus] = useState("pending"); const [type, setType] = useState(""); const [verdict, setVerdict] = useState("");
  const [reports, setReports] = useState<Report[]>([]); const [feedback, setFeedback] = useState<Feedback[]>([]); const [models, setModels] = useState<Model[]>([]); const [policy, setPolicy] = useState<RiskPolicy | null>(null);
  const [page, setPage] = useState(0); const [total, setTotal] = useState(0); const [retry, setRetry] = useState(0);
  const [loading, setLoading] = useState(false); const [busy, setBusy] = useState(false); const [error, setError] = useState("");
  const [detail, setDetail] = useState<Report | null>(null); const [decision, setDecision] = useState("accepted"); const [reason, setReason] = useState("");
  const [notice, setNotice] = useState(""); const flight = useRef(false); const action = useRef<AbortController | null>(null);
  useEffect(() => () => action.current?.abort(), [auth.user?.id]);
  useEffect(() => {
    const abort = new AbortController(); action.current?.abort(); setDetail(null); setError(""); setLoading(true); setReports([]); setFeedback([]); setModels([]); setPolicy(null); setSummary(null);
    const params = new URLSearchParams({ limit: "20", offset: String(page * 20) });
    if (tab === "reports") { if (status) params.set("status", status); if (type) params.set("target_type", type); }
    if (tab === "feedback" && verdict) params.set("verdict", verdict);
    const get = authRef.current.privateGet;
    const load = async () => {
      const [s, list] = await Promise.all([
        get<Summary>("/admin/summary", abort.signal),
        get<{ items: (Report | Feedback | Model)[]; total?: number; risk_policy?: RiskPolicy }>(tab === "models" ? "/admin/models" : `/admin/${tab}?${params}`, abort.signal)
      ]);
      if (abort.signal.aborted) return;
      setSummary(s); setTotal(list.total || 0);
      if (tab === "reports") setReports(list.items as Report[]);
      else if (tab === "feedback") setFeedback(list.items as Feedback[]);
      else { setModels(list.items as Model[]); setPolicy(list.risk_policy ?? null); }
    };
    void load().catch(e => { if (!abort.signal.aborted) setError(messageOf(e)); }).finally(() => { if (!abort.signal.aborted) setLoading(false); });
    return () => abort.abort();
  }, [auth.user?.id, tab, status, type, verdict, page, retry]);
  const inspect = async (id: string) => {
    if (flight.current) return;
    flight.current = true; setBusy(true); setError(""); setNotice(""); setReason("");
    const abort = new AbortController(); action.current = abort;
    try { const report = await auth.privateGet<Report>(`/admin/reports/${id}`, abort.signal); if (!abort.signal.aborted) setDetail(report); }
    catch (e) { if (!abort.signal.aborted) setError(messageOf(e)); }
    finally { flight.current = false; if (!abort.signal.aborted) setBusy(false); }
  };
  const moderate = async () => {
    if (flight.current || !detail || reason.trim().length < 5) return;
    flight.current = true; setBusy(true); setError(""); setNotice("");
    const abort = new AbortController(); action.current = abort;
    try {
      await auth.mutate(`/admin/reports/${detail.id}/decisions`, { method: "POST", signal: abort.signal, body: JSON.stringify({ decision, reason: reason.trim() }) });
      if (!abort.signal.aborted) { setDetail(null); setReason(""); setNotice("Keputusan tersimpan beserta audit. Daftar dan ringkasan diperbarui."); setRetry(x => x + 1); }
    } catch (e) { if (!abort.signal.aborted) { setError(messageOf(e)); setDetail(null); setNotice("Keputusan tidak dikirim ulang otomatis. Muat ulang laporan sebelum memutuskan lagi."); } }
    finally { flight.current = false; if (!abort.signal.aborted) setBusy(false); }
  };
  const change = (update: () => void) => { if (busy) return; setPage(0); update(); setNotice(""); };
  return <Sheet title="Dashboard Admin" eyebrow="Moderasi dan pemantauan" onClose={onClose} wide>
    {summary && <>
      <div className="admin-kpis"><article><strong>{summary.analyses.analysis_count}</strong><span> Analisis aktif</span></article><article><strong>{summary.reports.pending}</strong><span> Laporan menunggu</span></article><article><strong>{summary.feedback_count}</strong><span> Feedback</span></article></div>
      <section className="content-block"><b>Distribusi risiko</b>{Object.entries(summary.analyses.risk_distribution).map(([key, count]) => <p key={key}>{key}: {count}</p>)}</section>
      <section className="content-block"><b>Status layanan</b>{Object.entries(summary.service_status).map(([key, value]) => <p key={key}>{checkLabel(key)}: {checkLabel(value)}</p>)}</section>
      <p>Laporan: {Object.entries(summary.reports).map(([key, value]) => `${statuses[key as keyof typeof statuses] || key}: ${value}`).join(" · ")}</p>
    </>}
    <div className="segmented" role="group" aria-label="Bagian Admin">{[["reports", "Laporan"], ["feedback", "Feedback"], ["models", "Model"]].map(([key, label]) => <button key={key} disabled={busy} aria-pressed={tab === key} onClick={() => change(() => setTab(key))}>{label}</button>)}</div>
    {tab === "reports" && <div className="admin-grid"><label>Status laporan<select className="field" value={status} disabled={busy} onChange={e => change(() => setStatus(e.target.value))}><option value="">Semua status</option>{Object.entries(statuses).map(([key, label]) => <option value={key} key={key}>{label}</option>)}</select></label><label>Jenis laporan<select className="field" value={type} disabled={busy} onChange={e => change(() => setType(e.target.value))}><option value="">Semua jenis</option><option value="text">Teks</option><option value="url">URL</option></select></label></div>}
    {tab === "feedback" && <label>Filter penilaian<select className="field" value={verdict} disabled={busy} onChange={e => change(() => setVerdict(e.target.value))}><option value="">Semua</option>{["correct", "too_high", "too_low", "unsure"].map(x => <option key={x} value={x}>{checkLabel(x)}</option>)}</select></label>}
    {loading && <p role="status">Memuat dashboard…</p>}
    {error && <p className="form-notice form-notice--error" role="alert">{error}</p>}{notice && <p role="status">{notice}</p>}
    <Button disabled={loading || busy} onClick={() => setRetry(x => x + 1)}>Muat ulang</Button>
    {!loading && tab === "reports" && reports.map(report => <article className="content-block" key={report.id}><b>{report.target_type} · {statuses[report.status as keyof typeof statuses]}</b><p className="user-content">{report.target}</p><p>{report.reason}</p><Button disabled={busy} onClick={() => void inspect(report.id)}>Tinjau laporan</Button></article>)}
    {detail && <section className="content-block"><h3>Detail laporan</h3><p>ID: {detail.id}</p><p className="user-content">{detail.target}</p><p>{detail.reason}</p><p>Status: {detail.status}</p>
      {detail.decisions?.map((d, i) => <p key={i}>Audit: {d.decision} · {d.reason} · {new Date(d.created_at).toLocaleString("id-ID")} · Admin {d.admin_id}</p>)}
      {detail.status === "pending" && <><label className="field-label" htmlFor="decision">Keputusan</label><select id="decision" className="field" value={decision} onChange={e => setDecision(e.target.value)} disabled={busy}><option value="accepted">Terima</option><option value="rejected">Tolak</option><option value="duplicate">Duplikat</option></select><label className="field-label" htmlFor="decision-reason">Alasan keputusan (minimal 5 karakter)</label><textarea id="decision-reason" className="textarea" maxLength={2000} value={reason} onChange={e => setReason(e.target.value)} disabled={busy} /><Button disabled={busy || reason.trim().length < 5} onClick={() => void moderate()}>{busy ? "Menyimpan…" : "Simpan keputusan"}</Button></>}
    </section>}
    {!loading && tab === "feedback" && feedback.map(f => <article className="content-block" key={f.id}><b>{f.score}/100 · {f.risk_level}</b><p>{f.helpful ? "Membantu" : "Tidak membantu"} · {checkLabel(f.verdict)}</p><p className="user-content">{f.comment || "Tanpa komentar"}</p><small>{f.version} · {new Date(f.created_at).toLocaleString("id-ID")}</small></article>)}
    {!loading && tab === "models" && policy && <section className="content-block"><h3>Kebijakan skor · {policy.version}</h3>{policy.ai_weight != null && <p>AI {formatNumber(policy.ai_weight * 100)}% · aturan {formatNumber((policy.rules_weight ?? 0) * 100)}%</p>}{policy.medium_threshold != null && <p>Ambang mencurigakan {policy.medium_threshold} · bahaya {policy.high_threshold} · maksimum kontribusi komunitas {policy.community_cap}</p>}{policy.evaluation_status && <p>Evaluasi: {checkLabel(policy.evaluation_status)} · {policy.evaluation_split}</p>}{policy.independent_test_evaluated === false && <p className="fine-print">Kebijakan belum dievaluasi pada test independen.</p>}{policy.community_can_create_high === false && <p>Komunitas tidak dapat menaikkan risiko menjadi tinggi sendiri.</p>}</section>}
    {!loading && tab === "models" && models.map((m, i) => <article className="content-block" key={`${m.name}-${i}`}><ModelDetails model={m} /></article>)}
    {!loading && !error && !(tab === "reports" ? reports.length : tab === "feedback" ? feedback.length : models.length) && <p>Tidak ada data untuk filter ini.</p>}
    {tab !== "models" && <div className="sheet-footer"><Button disabled={page === 0 || busy || loading} onClick={() => setPage(x => x - 1)}>Sebelumnya</Button><span>Halaman {page + 1} · {total} data</span><Button disabled={(page + 1) * 20 >= total || busy || loading} onClick={() => setPage(x => x + 1)}>Berikutnya</Button></div>}
  </Sheet>;
}

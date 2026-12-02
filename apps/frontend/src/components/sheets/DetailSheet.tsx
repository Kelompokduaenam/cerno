import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { useAuth } from "../../auth/AuthProvider";
import { api } from "../../lib/api";
import { checkLabel, messageOf, formatNumber, policyTitle, riskOf, RISK_COPY, RESULT_HEADLINE } from "../../lib/contracts";
import ChoiceGroup from "../ChoiceGroup";
import { Icon } from "../Icon";
import ModelDetails from "../ModelDetails";
import type { Analysis } from "../../lib/contracts";
export default function DetailSheet({ analysis: a, historical, onClose, reset, save, saveNotice }: { analysis: Analysis; historical: boolean; onClose: () => void; reset: () => void; save: () => void; saveNotice: string }) {
  const auth = useAuth(); const [notice, setNotice] = useState(""); const [shareNotice, setShareNotice] = useState(""); const [busy, setBusy] = useState(false);
  const [helpful, setHelpful] = useState<"yes" | "no" | null>(null); const [verdict, setVerdict] = useState<"unsure" | "correct" | "too_high" | "too_low">("unsure"); const [comment, setComment] = useState(""); const [sent, setSent] = useState(false);
  const [transacted, setTransacted] = useState<"yes" | "no" | null>(null);
  const risk = riskOf(a);
  const abort = useRef<AbortController | null>(null); const flight = useRef(false);
  useEffect(() => () => abort.current?.abort(), [auth.user?.id]);
  const active = !historical && !!a.access_token && Date.parse(a.expires_at) > Date.now();
  const feedback = async () => {
    if (flight.current || !active || helpful === null) return;
    flight.current = true; setBusy(true); setNotice(""); const controller = new AbortController(); abort.current = controller;
    const options = { method: "POST", signal: controller.signal, headers: { "X-Access-Token": a.access_token! }, body: JSON.stringify({ helpful: helpful === "yes", verdict, comment: comment || null }) };
    try {
      if (auth.status === "authenticated") await auth.mutate(`/analyses/${a.id}/feedback`, options);
      else await api(`/analyses/${a.id}/feedback`, options);
      if (!controller.signal.aborted) { setSent(true); setNotice("Feedback diterima."); }
    } catch (e) { if (!controller.signal.aborted) setNotice(messageOf(e)); }
    finally { flight.current = false; if (!controller.signal.aborted) setBusy(false); }
  };
  const share = async () => {
    const url = new URL(window.location.href); url.hash = new URLSearchParams({ analysis: a.id, token: a.access_token! }).toString();
    try { await navigator.clipboard.writeText(url.href); setShareNotice("Tautan disalin. Siapa pun yang memiliki tautan dapat melihat hasil sampai kedaluwarsa."); }
    catch { setShareNotice("Tautan belum dapat disalin. Periksa izin clipboard browser."); }
  };
  return <Sheet title="Mengapa hasil ini muncul?" eyebrow={historical ? "Snapshot riwayat" : "Hasil analisis"} onClose={onClose} wide variant="detail">
    <section className="detail-overview" aria-label="Ringkasan hasil">
      <div className="overview-score"><img src={`${import.meta.env.BASE_URL}assets/logo-${risk}.svg`} alt="" /><strong>{a.risk_score}<small>/100</small></strong></div>
      <div className="overview-copy"><span className="section-label">{RISK_COPY[risk]}</span><h3>{RESULT_HEADLINE[risk]}</h3><p>Skor adalah indeks risiko, bukan probabilitas penipuan atau jaminan keamanan.</p></div>
      <div className="overview-meta"><span>Metode penilaian</span><b>{policyTitle(a)}</b><small>Versi {a.risk_policy_version || a.version}</small><small>Berlaku hingga {new Date(a.expires_at).toLocaleString("id-ID")}</small></div>
    </section>
    <div className="detail-grid">
      <div className="detail-column">
        <section className="content-block"><h3 className="detail-card-title">Bukti yang ditemukan <span className="count-tag">{a.evidence.length}</span></h3><ol className="evidence-list">{a.evidence.map((e, i) => <li key={`${e.code}-${i}`}><b>{e.title}</b><p>{e.description}</p><small>Bobot aturan: {e.weight}{a.score_breakdown ? " (bukan poin langsung skor akhir)" : ""}</small></li>)}</ol>{!a.evidence.length && <p>Belum ditemukan pola yang dikenali oleh penilai.</p>}</section>
        <section className="content-block"><h3 className="detail-card-title">Masukan teredaksi</h3><p className="user-content">{a.redacted_input}</p></section>
      </div>
      <div className="detail-column">
        <section className="content-block next-steps"><h3 className="detail-card-title">Langkah berikutnya</h3><ol className="recommendation-list">{a.recommendations.map((x, i) => <li key={i}>{x}</li>)}</ol>{!a.recommendations.length && <p>Tidak ada rekomendasi tambahan dari backend.</p>}</section>
        <section className="content-block decision-block"><h3 className="detail-card-title">Sudah melakukan transaksi atau membagikan data?</h3><p className="decision-prompt">Pilih kondisi Anda untuk melihat saran yang relevan.</p><ChoiceGroup label="Sudah melakukan transaksi atau membagikan data?" options={[{value:"no",label:"Belum"},{value:"yes",label:"Sudah"}]} value={transacted} onChange={setTransacted} />{transacted !== null && <p className={`decision-advice${transacted === "yes" ? " urgent" : ""}`} role="status"><Icon name={transacted === "yes" ? "alert" : "shield"} size={18}/>{transacted === "yes" ? "Simpan bukti dan segera hubungi penyedia layanan terkait." : "Verifikasi lewat kanal resmi sebelum melanjutkan."}</p>}</section>
      </div>
    </div>
    <section className="content-block limitation-block"><h3 className="detail-card-title"><Icon name="alert" size={19}/> Keterbatasan pemeriksaan</h3><ul className="limitation-list">{a.limitations.map((x, i) => <li key={i}>{x}</li>)}</ul>{!a.limitations.length && <p>Tidak ada keterbatasan tambahan yang dikirim backend.</p>}</section>
    <details className="detail-disclosure"><summary><div><b>Rincian teknis pemeriksaan</b><small>Status layanan, URL, kontribusi skor, dan model AI</small></div><Icon name="chevron" /></summary><div className="detail-technical">
      <section className="content-block"><span className="section-label">STATUS PEMERIKSAAN</span><dl className="check-list">{Object.entries(a.checks).map(([key, status]) => <div key={key}><dt>{checkLabel(key)}</dt><dd data-status={status}>{checkLabel(status)}</dd></div>)}</dl></section>
      {a.url_results.map((url, i) => <section className="content-block" key={`${url.host}-${i}`}><b>{url.host}</b><p>Ciri URL: {url.lexical_flags.join(", ") || "Tidak ada"}</p><p>Reputasi: {checkLabel(url.reputation.status)} {url.reputation.reason}</p><p>Komunitas: {checkLabel(url.community.status)} · {url.community.accepted_count} laporan diterima · kontribusi {url.community.score_contribution}</p><p className="fine-print">Server tidak membuka URL tujuan.</p></section>)}
    {a.score_breakdown && <section className="content-block"><span className="section-label">RINCIAN SKOR GABUNGAN</span><h3>{a.score_breakdown.final_score}/100</h3><p>Kebijakan {a.score_breakdown.policy_version} · sinyal terpilih: {a.score_breakdown.selected_signal.task === "url" ? `URL ${(a.score_breakdown.selected_signal.url_index ?? 0) + 1}` : "Teks"}</p><div className="score-components">{[["AI", a.score_breakdown.ai_points], ["Aturan", a.score_breakdown.rules_points], ["Komunitas", a.score_breakdown.community_applied]].map(([label, points]) => <div key={label}><span>{label}</span><strong>{formatNumber(Number(points))}</strong></div>)}</div><p>Bobot AI {formatNumber(a.score_breakdown.ai_weight * 100)}% · aturan {formatNumber(a.score_breakdown.rules_weight * 100)}%. Skor dasar {a.score_breakdown.base_score}; komunitas diminta {a.score_breakdown.community_requested}, diterapkan {a.score_breakdown.community_applied}.</p>{a.score_breakdown.community_limited && <p>Kontribusi komunitas dibatasi oleh kebijakan risiko.</p>}<p className="fine-print">Skor akhir menggunakan pembulatan dan batas kebijakan backend; bobot evidence tidak dijumlahkan langsung menjadi skor.</p></section>}
    {!!a.ai_signals?.length && <section className="content-block"><span className="section-label">SINYAL AI</span>{a.ai_signals.map((signal, i) => <div className="signal-row" key={`${signal.task}-${signal.url_index ?? i}`}><b>{signal.task === "text" ? "Teks" : `URL ${(signal.url_index ?? i) + 1}`} · {checkLabel(signal.status)}</b>{signal.status === "completed" && signal.model_score != null ? <><p>Skor model: {formatNumber(signal.model_score, 4)} · label: {signal.label ?? "—"} · ambang: {signal.threshold == null ? "—" : formatNumber(signal.threshold, 4)}</p><p>{signal.used_for_score ? "Sinyal terpilih untuk skor gabungan" : "Tidak dipakai langsung dalam skor akhir"}. {signal.calibrated ? "Terkalibrasi" : "Belum terkalibrasi"}.</p></> : <p>Sinyal tidak dapat digunakan{signal.code ? ` (${signal.code})` : ""}.</p>}<small>Model {signal.model_version ?? "—"} · {formatNumber(signal.duration_ms)} ms{signal.truncated ? " · input dipotong" : ""}</small></div>)}</section>}
    {!!a.models?.length && <details className="content-block model-disclosure"><summary>Metadata model analisis</summary>{a.models.map((m, i) => <ModelDetails model={m} key={`${m.name}-${i}`} />)}</details>}
    </div></details>
    {active ? <>
      <section className="content-block result-actions"><h3 className="detail-card-title">Simpan atau bagikan hasil</h3><p>Hasil hanya disimpan ke riwayat jika Anda memilih Simpan hasil. Siapa pun yang memiliki tautan dapat melihat hasil sementara sampai kedaluwarsa.</p><div className="action-buttons"><Button onClick={save} disabled={saveNotice === "Menyimpan…" || saveNotice === "Hasil tersimpan di riwayat."}>{saveNotice === "Hasil tersimpan di riwayat." ? "✓ Tersimpan" : auth.status === "authenticated" ? "Simpan hasil" : "Masuk dan simpan"}</Button><Button className="button--secondary" onClick={() => void share()}><Icon name="link" size={17}/> Salin tautan hasil</Button></div>{saveNotice && <p className="action-notice" role="status">{saveNotice}</p>}{shareNotice && <p className="action-notice" role="status">{shareNotice}</p>}</section>
      <section className="content-block feedback-card"><h3 className="detail-card-title">Bantu kami meningkatkan CERNO</h3><p>Masukan Anda membantu mengevaluasi hasil pemeriksaan.</p>
        {sent ? <div className="feedback-success" role="status"><Icon name="check"/> Feedback diterima. Terima kasih!</div> : <form onSubmit={event => { event.preventDefault(); void feedback(); }}>
          <span className="field-label">Apakah hasil membantu?</span><ChoiceGroup label="Apakah hasil membantu?" options={[{value:"yes",label:"Ya"},{value:"no",label:"Tidak"}]} value={helpful} onChange={setHelpful} disabled={busy}/>
          <span className="field-label">Penilaian Anda</span><ChoiceGroup label="Penilaian Anda" options={[{value:"correct",label:"Sesuai"},{value:"too_high",label:"Terlalu tinggi"},{value:"too_low",label:"Terlalu rendah"},{value:"unsure",label:"Belum yakin"}]} value={verdict} onChange={setVerdict} disabled={busy}/>
          <label className="field-label" htmlFor="feedback-comment">Komentar <span className="optional-label">(opsional)</span></label><textarea id="feedback-comment" className="textarea" placeholder="Apa yang bisa diperbaiki? Jangan sertakan data sensitif." maxLength={2000} value={comment} onChange={e => setComment(e.target.value)} disabled={busy}/><div className="feedback-footer"><small>{comment.length}/2000 karakter</small><Button type="submit" disabled={helpful === null || busy || auth.status === "checking" || auth.status === "error"}>{busy ? "Mengirim…" : "Kirim feedback"}</Button></div>
          {notice && <p className="form-notice form-notice--error" role="alert">{notice}</p>}
        </form>}
      </section>
    </> : <p className="read-only-note">Snapshot riwayat atau hasil kedaluwarsa hanya dapat dibaca. Feedback dan berbagi memerlukan hasil sementara yang masih sah.</p>}
    <div className="detail-end"><span>Ingin memeriksa pesan atau tautan lain?</span><Button className="button--secondary" onClick={reset}>Periksa bahan lain →</Button></div>
  </Sheet>;
}

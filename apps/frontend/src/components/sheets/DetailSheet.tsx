import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { useAuth } from "../../auth/AuthProvider";
import { api } from "../../lib/api";
import { checkLabel, messageOf } from "../../lib/contracts";
import type { Analysis } from "../../lib/contracts";
export default function DetailSheet({ analysis: a, historical, onClose, reset, save, saveNotice }: { analysis: Analysis; historical: boolean; onClose: () => void; reset: () => void; save: () => void; saveNotice: string }) {
  const auth = useAuth(); const [notice, setNotice] = useState(""); const [busy, setBusy] = useState(false);
  const [helpful, setHelpful] = useState("yes"); const [verdict, setVerdict] = useState("unsure"); const [comment, setComment] = useState(""); const [sent, setSent] = useState(false);
  const [transacted, setTransacted] = useState(false);
  const abort = useRef<AbortController | null>(null); const flight = useRef(false);
  useEffect(() => () => abort.current?.abort(), [auth.user?.id]);
  const active = !historical && !!a.access_token && Date.parse(a.expires_at) > Date.now();
  const feedback = async () => {
    if (flight.current || !active) return;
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
    try { await navigator.clipboard.writeText(url.href); setNotice("Tautan disalin. Siapa pun yang memiliki tautan dapat melihat hasil sampai kedaluwarsa."); }
    catch { setNotice("Tautan belum dapat disalin. Periksa izin clipboard browser."); }
  };
  return <Sheet title="Mengapa hasil ini muncul?" eyebrow={`${historical ? "Snapshot riwayat" : "Hasil analisis"} · ${a.risk_score}/100`} onClose={onClose} wide>
    <div className="warning-banner"><div><strong>Penilaian berbasis aturan · {a.version}</strong><p>Belum menggunakan model AI terlatih. Risiko rendah bukan jaminan keamanan.</p></div></div>
    <p className="fine-print">Berlaku hingga {new Date(a.expires_at).toLocaleString("id-ID")}</p>
    <div className="detail-grid"><div className="detail-column">
      <section className="content-block"><span className="section-label">MASUKAN TEREDAKSI</span><p className="user-content">{a.redacted_input}</p></section>
      <section className="content-block"><span className="section-label">BUKTI</span><ol className="evidence-list">{a.evidence.map((e, i) => <li key={`${e.code}-${i}`}><b>{e.title}</b><p>{e.description}</p></li>)}</ol>{!a.evidence.length && <p>Belum ditemukan pola yang dikenali oleh penilai.</p>}</section>
      <section className="content-block"><span className="section-label">STATUS PEMERIKSAAN</span>{Object.entries(a.checks).map(([key, status]) => <p key={key}>{checkLabel(key)}: {checkLabel(status)}</p>)}</section>
      {a.url_results.map((url, i) => <section className="content-block" key={`${url.host}-${i}`}><b>{url.host}</b><p>Ciri URL: {url.lexical_flags.join(", ") || "Tidak ada"}</p><p>Reputasi: {checkLabel(url.reputation.status)} {url.reputation.reason}</p><p>Komunitas: {checkLabel(url.community.status)} · {url.community.accepted_count} laporan diterima · kontribusi {url.community.score_contribution}</p><p className="fine-print">Server tidak membuka URL tujuan.</p></section>)}
    </div><div className="detail-column">
      <section className="content-block"><span className="section-label">LANGKAH BERIKUTNYA</span><ol>{a.recommendations.map((x, i) => <li key={i}>{x}</li>)}</ol></section>
      <section className="content-block"><span className="section-label">KETERBATASAN</span><ul>{a.limitations.map((x, i) => <li key={i}>{x}</li>)}</ul></section>
      <section className="content-block decision-block"><b>Sudah melakukan transaksi atau membagikan data?</b><div className="segmented"><button aria-pressed={!transacted} onClick={() => setTransacted(false)}>Belum</button><button aria-pressed={transacted} onClick={() => setTransacted(true)}>Sudah</button></div><p>{transacted ? "Simpan bukti dan segera hubungi penyedia layanan terkait." : "Verifikasi lewat kanal resmi sebelum melanjutkan."}</p></section>
    </div></div>
    {active ? <>
      <div className="sheet-footer"><Button onClick={save} disabled={saveNotice === "Menyimpan…"}>{auth.status === "authenticated" ? "Simpan hasil" : "Masuk dan simpan"}</Button><Button onClick={() => void share()}>Salin tautan hasil</Button></div>
      <p className="fine-print">Hasil disimpan hanya ketika Anda memilih Simpan hasil. Token tautan memberi akses ke hasil sementara.</p>
      <section className="content-block"><b>Feedback hasil</b><label className="field-label" htmlFor="helpful">Apakah hasil membantu?</label><select id="helpful" className="field" value={helpful} onChange={e => setHelpful(e.target.value)} disabled={sent || busy}><option value="yes">Ya</option><option value="no">Tidak</option></select>
        <label className="field-label" htmlFor="verdict">Penilaian Anda</label><select id="verdict" className="field" value={verdict} onChange={e => setVerdict(e.target.value)} disabled={sent || busy}><option value="unsure">Belum yakin</option><option value="correct">Sesuai</option><option value="too_high">Terlalu tinggi</option><option value="too_low">Terlalu rendah</option></select>
        <label className="field-label" htmlFor="feedback-comment">Komentar (opsional)</label><textarea id="feedback-comment" className="textarea" maxLength={2000} value={comment} onChange={e => setComment(e.target.value)} disabled={sent || busy} /><Button onClick={() => void feedback()} disabled={busy || sent || auth.status === "checking" || auth.status === "error"}>{sent ? "Feedback terkirim" : busy ? "Mengirim…" : "Kirim feedback"}</Button>
      </section>
    </> : <p>Snapshot riwayat atau hasil kedaluwarsa hanya dapat dibaca. Feedback dan berbagi memerlukan hasil sementara yang masih sah.</p>}
    {saveNotice && <p role="status">{saveNotice}</p>}{notice && <p role="status">{notice}</p>}
    <Button onClick={reset}>Periksa bahan lain →</Button>
  </Sheet>;
}

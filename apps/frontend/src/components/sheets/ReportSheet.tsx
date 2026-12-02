import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { api } from "../../lib/api";
import { messageOf } from "../../lib/contracts";
// Memory only: intentionally lost on refresh; never identifies the logged-in account.
let reporterToken = "";
type Receipt = { id: string; status: string; reporter_token: string; duplicate: boolean; message: string };
export default function ReportSheet({ onClose }: { onClose: () => void }) {
  const [type, setType] = useState("text"); const [target, setTarget] = useState(""); const [reason, setReason] = useState("");
  const [consent, setConsent] = useState(false); const [busy, setBusy] = useState(false); const [error, setError] = useState(""); const [receipt, setReceipt] = useState<Receipt | null>(null);
  const controller = useRef<AbortController | null>(null); const flight = useRef(false);
  useEffect(() => () => controller.current?.abort(), []);
  const send = async () => {
    if (flight.current || !consent || target.trim().length < 10 || reason.trim().length < 10) return;
    if (type === "url") { try { const url = new URL(target.trim()); if (!["http:", "https:"].includes(url.protocol) || !url.hostname || url.username || url.password) throw new Error(); } catch { setError("Masukkan URL http:// atau https:// yang valid tanpa kredensial."); return; } }
    flight.current = true; setBusy(true); setError(""); const abort = new AbortController(); controller.current = abort;
    try {
      const result = await api<Receipt>("/reports", { method: "POST", signal: abort.signal, headers: reporterToken ? { "X-Reporter-Token": reporterToken } : {}, body: JSON.stringify({ target_type: type, target: target.trim(), reason: reason.trim(), consent }) });
      if (!abort.signal.aborted) { reporterToken = result.reporter_token; setReceipt(result); setTarget(""); setReason(""); }
    } catch (e) { if (!abort.signal.aborted) setError(messageOf(e)); }
    finally { flight.current = false; if (!abort.signal.aborted) setBusy(false); }
  };
  return <Sheet title="Laporkan indikasi penipuan" eyebrow="Laporan anonim" onClose={onClose}>
    {receipt ? <div className="success-state"><h3>{receipt.duplicate ? "Laporan duplikat dikenali" : "Laporan diterima"}</h3><p>{receipt.message}</p><p>ID: {receipt.id}</p><p>Status penerimaan: {receipt.status}. Keputusan moderasi belum diberikan melalui pengiriman ini.</p><Button onClick={() => { setReceipt(null); setConsent(false); }}>Buat laporan lain</Button></div> : <form onSubmit={e => { e.preventDefault(); void send(); }}>
      <p>Versi teredaksi ditinjau Admin. Laporan belum menjadi sinyal komunitas sebelum diterima melalui moderasi.</p>
      <label className="field-label" htmlFor="report-type">Jenis laporan</label><select className="field" id="report-type" value={type} onChange={e => setType(e.target.value)} disabled={busy}><option value="text">Pesan teks</option><option value="url">URL</option></select>
      <label className="field-label" htmlFor="report-target">{type === "text" ? "Pesan yang dilaporkan" : "URL yang dilaporkan"}</label><textarea id="report-target" className="textarea" minLength={10} maxLength={5000} required value={target} onChange={e => setTarget(e.target.value)} disabled={busy} />
      <label className="field-label" htmlFor="report-reason">Alasan (minimal 10 karakter)</label><textarea id="report-reason" className="textarea" minLength={10} maxLength={2000} required value={reason} onChange={e => setReason(e.target.value)} disabled={busy} />
      <label className="consent-row"><input type="checkbox" checked={consent} onChange={e => setConsent(e.target.checked)} disabled={busy} required /> Saya menyetujui penggunaan versi teredaksi untuk moderasi.</label>
      {error && <p className="form-notice form-notice--error" role="alert">{error}</p>}
      <Button type="submit" className="button--full" disabled={busy || !consent || target.trim().length < 10 || reason.trim().length < 10}>{busy ? "Mengirim…" : "Kirim laporan"}</Button>
    </form>}
  </Sheet>;
}

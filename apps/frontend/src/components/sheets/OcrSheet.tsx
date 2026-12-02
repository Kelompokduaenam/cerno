import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { api } from "../../lib/api";
import { messageOf } from "../../lib/contracts";
import type { OcrJob } from "../../lib/contracts";
export default function OcrSheet({ file, job, setJob, onClose, analyze }: { file: File; job: OcrJob | null; setJob: (job: OcrJob | null) => void; onClose: () => void; analyze: (text: string, job: OcrJob) => void }) {
  const [text, setText] = useState(job?.extracted_text || "");
  const [preview, setPreview] = useState(""); const [error, setError] = useState("");
  const [busy, setBusy] = useState(false); const [resume, setResume] = useState(0);
  const controller = useRef<AbortController | null>(null); const flight = useRef(false);
  const update = useRef(setJob); update.current = setJob;
  useEffect(() => { const url = URL.createObjectURL(file); setPreview(url); return () => { URL.revokeObjectURL(url); controller.current?.abort(); }; }, [file]);
  useEffect(() => {
    if (!job || !["queued", "processing"].includes(job.status)) return;
    const abort = new AbortController(); const started = Date.now(); let timer: number | undefined;
    setError("");
    const poll = async () => {
      try {
        const status = await api<Omit<OcrJob, "access_token">>(`/ocr-jobs/${encodeURIComponent(job.id)}`, { signal: abort.signal, headers: { "X-Access-Token": job.access_token } });
        if (abort.signal.aborted) return;
        update.current({ ...status, access_token: job.access_token });
        if (status.status === "completed") { setText(status.extracted_text || ""); return; }
        if (status.status === "failed") { setError("OCR gagal. Coba gambar lain atau gunakan masukan teks."); return; }
        if (Date.now() - started >= 120000) { setError("OCR masih berjalan. Lanjutkan pemeriksaan status saat siap."); return; }
        timer = window.setTimeout(poll, 2000);
      } catch (e) { if (!abort.signal.aborted) setError(messageOf(e)); }
    };
    void poll(); return () => { abort.abort(); window.clearTimeout(timer); };
  }, [job?.id, resume]);
  const upload = async () => {
    if (flight.current) return;
    flight.current = true; setBusy(true); setError("");
    const abort = new AbortController(); controller.current = abort;
    const body = new FormData(); body.append("screenshot", file);
    try { const result = await api<OcrJob>("/ocr-jobs", { method: "POST", body, signal: abort.signal }); if (!abort.signal.aborted) setJob(result); }
    catch (e) { if (!abort.signal.aborted) setError(messageOf(e)); }
    finally { flight.current = false; if (!abort.signal.aborted) setBusy(false); }
  };
  const expired = !!job?.expires_at && Date.parse(job.expires_at) <= Date.now();
  const retryUpload = () => { setJob(null); setText(""); setError(""); };
  return <Sheet title="Tinjau teks screenshot" eyebrow="OCR · Tesseract" onClose={onClose}>
    <p className="privacy-note">Gambar dikirim ke layanan OCR setelah Anda menekan Unggah. Periksa dan koreksi teks sebelum membuat skor.</p>
    {preview && <figure className="screenshot-preview"><img src={preview} alt="Pratinjau screenshot yang dipilih" /><figcaption>{file.name}</figcaption></figure>}
    {!job && <Button onClick={() => void upload()} disabled={busy}>{busy ? "Mengunggah…" : "Unggah dan baca teks"}</Button>}
    {job && ["queued", "processing"].includes(job.status) && <p role="status">{job.status === "queued" ? "Menunggu antrean OCR…" : "Membaca gambar…"} Panel dapat ditutup dan dibuka kembali.</p>}
    {error && <p role="alert" className="form-notice form-notice--error">{error}</p>}
    {error && job && ["queued", "processing"].includes(job.status) && <Button onClick={() => setResume(x => x + 1)}>Lanjutkan cek status</Button>}
    {job?.status === "failed" && <><p role="alert">OCR gagal{job.error_code ? ` (${job.error_code})` : ""}. Coba unggah ulang atau pilih gambar lain.</p><Button onClick={retryUpload}>Unggah ulang</Button></>}
    {expired && <><p role="alert">Pekerjaan OCR telah kedaluwarsa.</p><Button onClick={retryUpload}>Mulai OCR baru</Button></>}
    {job?.status === "completed" && <>
      <label className="field-label" htmlFor="ocr-text">Teks hasil OCR — tinjau dan koreksi</label>
      <textarea id="ocr-text" className="textarea" value={text} maxLength={10000} onChange={e => { setText(e.target.value); setJob({ ...job, extracted_text: e.target.value }); }} rows={7} />
      <p className="fine-print">{text.length}/10000 karakter. Hapus data pribadi yang tidak diperlukan.</p>
      {text.length > 10000 && <p role="alert">Ringkas hasil OCR hingga maksimal 10000 karakter.</p>}
      <Button className="button--full" disabled={!text.trim() || text.length > 10000 || expired} onClick={() => analyze(text.trim(), { ...job, extracted_text: text })}>Analisis teks yang sudah ditinjau →</Button>
      {!expired && <Button onClick={retryUpload}>Mulai OCR baru</Button>}
    </>}
  </Sheet>;
}

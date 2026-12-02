import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { useAuth } from "../../auth/AuthProvider";
import { messageOf } from "../../lib/contracts";
import type { HistoryDetail } from "../../lib/contracts";
type Item = { id: string; created_at: string; expires_at: string; input_type: string; risk_score: number; risk_level: string };
export default function HistorySheet({ onClose, openLogin, openDetail }: { onClose: () => void; openLogin: () => void; openDetail: (item: HistoryDetail) => void }) {
  const auth = useAuth(); const authRef = useRef(auth); authRef.current = auth;
  const [items, setItems] = useState<Item[]>([]); const [loading, setLoading] = useState(false);
  const [error, setError] = useState(""); const [more, setMore] = useState(false);
  const [page, setPage] = useState(0); const [retry, setRetry] = useState(0);
  const [confirm, setConfirm] = useState<string | null>(null); const [busy, setBusy] = useState(false);
  const mutation = useRef<AbortController | null>(null); const flight = useRef(false);
  const owner = auth.status === "authenticated" ? auth.user!.id : null;
  useEffect(() => { setItems([]); setPage(0); setMore(false); return () => mutation.current?.abort(); }, [owner]);
  useEffect(() => {
    if (!owner) return;
    const controller = new AbortController(); setLoading(true); setError("");
    void authRef.current.privateGet<{ items: Item[] }>(`/history?limit=20&offset=${page * 20}`, controller.signal).then(result => {
      if (!controller.signal.aborted) { setItems(result.items); setMore(result.items.length === 20); }
    }).catch(e => { if (!controller.signal.aborted) setError(messageOf(e)); }).finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [owner, page, retry]);
  const action = async (id: string, remove = false) => {
    if (flight.current) return;
    flight.current = true; setBusy(true); setError(""); const controller = new AbortController(); mutation.current = controller;
    try {
      if (remove) {
        await auth.mutate(`/history/${id}`, { method: "DELETE", signal: controller.signal });
        if (!controller.signal.aborted) { setConfirm(null); if (items.length === 1 && page > 0) setPage(x => x - 1); else setRetry(x => x + 1); }
      } else {
        const detail = await auth.privateGet<HistoryDetail>(`/history/${id}`, controller.signal);
        if (!controller.signal.aborted) openDetail(detail);
      }
    } catch (e) { if (!controller.signal.aborted) setError(messageOf(e)); }
    finally { flight.current = false; if (!controller.signal.aborted) setBusy(false); }
  };
  return <Sheet title="Riwayat pemeriksaan" eyebrow="Riwayat pribadi · 30 hari" onClose={onClose}>
    {!owner ? <div className="empty-state"><h3>Masuk untuk melihat riwayat</h3><p>Riwayat tersimpan hanya melalui tindakan Simpan hasil.</p><Button onClick={openLogin}>Masuk</Button></div> : <>
      {!loading && items.map(item => <article className="content-block" key={item.id}><b>{item.input_type} · {item.risk_score}/100</b><p>Risiko {({ low: "rendah", medium: "sedang", high: "tinggi" } as Record<string, string>)[item.risk_level]}</p><p>{new Date(item.created_at).toLocaleString("id-ID")} · Berlaku hingga {new Date(item.expires_at).toLocaleDateString("id-ID")}</p>
        <Button disabled={busy} onClick={() => void action(item.id)}>Lihat detail</Button> <Button disabled={busy} onClick={() => setConfirm(item.id)}>Hapus</Button>
        {confirm === item.id && <div className="form-notice"><p>Hapus hasil ini dari riwayat?</p><Button disabled={busy} onClick={() => void action(item.id, true)}>Ya, hapus</Button> <Button disabled={busy} onClick={() => setConfirm(null)}>Batal</Button></div>}
      </article>)}
      {loading && <p role="status">Memuat riwayat…</p>}{error && <div role="alert"><p>{error}</p><Button onClick={() => setRetry(x => x + 1)}>Coba lagi</Button></div>}
      <div className="sheet-footer"><Button disabled={page === 0 || loading || busy} onClick={() => setPage(x => x - 1)}>Sebelumnya</Button><span>Halaman {page + 1}</span><Button disabled={!more || loading || busy} onClick={() => setPage(x => x + 1)}>Berikutnya</Button></div>
      {!loading && !error && !items.length && <p>Belum ada riwayat tersimpan.</p>}
    </>}
  </Sheet>;
}

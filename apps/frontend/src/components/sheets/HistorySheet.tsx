import { useEffect, useRef, useState } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import { useAuth } from "../../auth/AuthProvider";
type Item = { id: string; created_at: string; expires_at: string; input_type: string; risk_score: number; risk_level: string };
export default function HistorySheet({ onClose, openLogin }: { onClose: () => void; openLogin: () => void }) {
  const auth = useAuth();
  const [items, setItems] = useState<Item[]>([]); const [loading, setLoading] = useState(false);
  const [error, setError] = useState(""); const [more, setMore] = useState(false);
  const [page, setPage] = useState(0); const [retry, setRetry] = useState(0);
  const getter = useRef(auth.privateGet); getter.current = auth.privateGet;
  const owner = auth.status === "authenticated" ? auth.user!.id : null;
  const [loadedOwner, setLoadedOwner] = useState<string | null>(null);
  useEffect(() => { setItems([]); setPage(0); setMore(false); setLoadedOwner(null); }, [owner]);
  useEffect(() => {
    if (!owner) return;
    const controller = new AbortController(); setLoading(true); setError("");
    void getter.current<{ items: Item[] }>(`/history?limit=20&offset=${page * 20}`, controller.signal).then(result => {
      if (controller.signal.aborted) return;
      setItems(old => page === 0 ? result.items : [...new Map([...old, ...result.items].map(item => [item.id, item])).values()]);
      setLoadedOwner(owner); setMore(result.items.length === 20);
    }).catch(cause => { if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : "Riwayat gagal dimuat."); }).finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [owner, page, retry]);
  return <Sheet title="Riwayat pemeriksaan" eyebrow="Riwayat pribadi" onClose={onClose}>
    {auth.status !== "authenticated" ? <div className="empty-state"><h3>{auth.status === "anonymous" ? "Masuk untuk melihat riwayat" : "Sesi belum siap"}</h3><p>{auth.status === "anonymous" ? "Riwayat tersimpan pada akun Anda." : "Periksa kembali sesi melalui menu akun."}</p>{auth.status === "anonymous" && <Button onClick={openLogin}>Masuk</Button>}</div> : <>
      {loadedOwner === owner && items.map(item => <article className="content-block" key={item.id}><b>{({ text: "Teks", url: "URL", screenshot: "Screenshot" } as Record<string, string>)[item.input_type] || item.input_type} · {item.risk_score}/100</b><p>Risiko {({ low: "rendah", medium: "sedang", high: "tinggi" } as Record<string, string>)[item.risk_level] || item.risk_level}</p><p>{new Date(item.created_at).toLocaleString("id-ID")} · Berlaku hingga {new Date(item.expires_at).toLocaleDateString("id-ID")}</p></article>)}
      {loading && <p role="status">Memuat riwayat…</p>}
      {error && <div role="alert"><p>{error}</p><Button onClick={() => setRetry(x => x + 1)}>Coba lagi</Button></div>}
      {more && !loading && !error && <Button onClick={() => setPage(x => x + 1)}>Muat lagi</Button>}
      {!loading && !error && loadedOwner === owner && !items.length && <p>Belum ada riwayat tersimpan.</p>}
      <p className="fine-print">Penyimpanan, detail, dan penghapusan riwayat akan dihubungkan pada tahap berikutnya.</p>
    </>}
  </Sheet>;
}

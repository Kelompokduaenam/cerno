import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import Sheet from "../Sheet";
import { Button } from "../Button";
import type { User } from "../../auth/AuthProvider";
import { useAuth } from "../../auth/AuthProvider";
import { api } from "../../lib/api";
export default function LoginSheet({ onClose, onSuccess = onClose }: { onClose: () => void; onSuccess?: (user: User) => void }) {
  const auth = useAuth();
  const [register, setRegister] = useState(false);
  const [email, setEmail] = useState(""); const [password, setPassword] = useState("");
  const [error, setError] = useState(""); const [pending, setPending] = useState(false);
  const inFlight = useRef(false);
  const mounted = useRef(true);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); if (inFlight.current) return;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()) || password.length < 8 || password.length > 256) { setError("Masukkan email valid dan kata sandi 8–256 karakter."); return; }
    inFlight.current = true; setPending(true); setError(""); let created = false;
    try {
      if (register) { await api("/auth/register", { method: "POST", body: JSON.stringify({ email: email.trim(), password }) }); created = true; }
      const user = await auth.login(email.trim(), password);
      if (mounted.current) { setPassword(""); onSuccess(user); }
    } catch (cause) {
      if (created) { setRegister(false); setError("Akun berhasil dibuat, silakan masuk. Login otomatis belum berhasil."); }
      else setError(cause instanceof Error ? cause.message : "Permintaan gagal. Coba lagi.");
      setPassword("");
    } finally { inFlight.current = false; setPending(false); }
  };
  return <Sheet title={register ? "Buat akun CERNO" : "Masuk ke CERNO"} eyebrow="Akun pribadi" onClose={onClose}>
    <div className="auth-intro"><span className="mini-mark">C</span><p>Akun diperlukan untuk menyimpan dan melihat riwayat. Analisis dapat digunakan tanpa akun.</p></div>
    <form onSubmit={submit} noValidate>
      <label className="field-label" htmlFor="email">Email</label><input id="email" type="email" className="field" autoComplete="email" maxLength={320} value={email} onChange={e => setEmail(e.target.value)} disabled={pending} />
      <label className="field-label" htmlFor="password">Kata sandi</label><input id="password" type="password" className="field" autoComplete={register ? "new-password" : "current-password"} value={password} onChange={e => setPassword(e.target.value)} disabled={pending} />
      {error && <p className="form-notice form-notice--error" role="alert">{error}</p>}
      <Button type="submit" className="button--full" disabled={pending}>{pending ? "Memproses…" : register ? "Daftar dan masuk →" : "Masuk →"}</Button>
    </form>
    <p className="auth-switch">{register ? "Sudah punya akun?" : "Belum punya akun?"} <button disabled={pending} onClick={() => { setRegister(!register); setError(""); setPassword(""); }}>{register ? "Masuk" : "Daftar"}</button></p>
  </Sheet>;
}

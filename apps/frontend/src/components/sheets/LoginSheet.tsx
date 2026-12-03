import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import Sheet from "../Sheet";
import { Icon } from "../Icon";
import { Button } from "../Button";
import type { User } from "../../auth/AuthProvider";
import { useAuth } from "../../auth/AuthProvider";
import { api } from "../../lib/api";
import type { Risk } from "../../types";
export default function LoginSheet({ risk = "safe", onClose, onSuccess = onClose }: { risk?: Risk; onClose: () => void; onSuccess?: (user: User) => void }) {
  const auth = useAuth();
  const [showPassword, setShowPassword] = useState(false);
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
      if (mounted.current) { setPassword(""); setShowPassword(false); onSuccess(user); }
    } catch (cause) {
      if (created) { setRegister(false); setError("Akun berhasil dibuat, silakan masuk. Login otomatis belum berhasil."); }
      else setError(cause instanceof Error ? cause.message : "Permintaan gagal. Coba lagi.");
      setPassword("");
    } finally { inFlight.current = false; setPending(false); }
  };
  return <Sheet title={register ? "Buat akun CERNO" : "Masuk ke CERNO"} eyebrow="Akun pribadi" onClose={onClose} variant="auth">
    <div className={`auth-intro auth-intro--${risk}`}><span className="auth-logo"><img src={`${import.meta.env.BASE_URL}assets/logo-${risk}.svg`} alt="" /></span><div><strong>Riwayat pribadi, kendali Anda.</strong><p>Masuk untuk menyimpan hasil dan melihat riwayat. Pemeriksaan tetap bisa dilakukan tanpa akun.</p></div></div>
    <form onSubmit={submit} noValidate>
      <label className="field-label" htmlFor="email">Email</label><input id="email" type="email" className="field" placeholder="nama@email.com" autoComplete="email" maxLength={320} value={email} onChange={e => setEmail(e.target.value)} disabled={pending} />
      <label className="field-label" htmlFor="password">Kata sandi</label><div className="password-field"><input id="password" type={showPassword ? "text" : "password"} className="field" placeholder="Minimal 8 karakter" autoComplete={register ? "new-password" : "current-password"} value={password} onChange={e => setPassword(e.target.value)} disabled={pending} /><button type="button" className="password-toggle" aria-label={showPassword ? "Sembunyikan kata sandi" : "Tampilkan kata sandi"} aria-pressed={showPassword} onClick={() => setShowPassword(v => !v)}><Icon name="eye" /></button></div>
      {error && <p className="form-notice form-notice--error" role="alert">{error}</p>}
      <Button type="submit" className="button--full" disabled={pending}>{pending ? "Memproses…" : register ? "Daftar dan masuk →" : "Masuk →"}</Button>
    </form>
    <p className="auth-switch">{register ? "Sudah punya akun?" : "Belum punya akun?"} <button disabled={pending} onClick={() => { setRegister(!register); setError(""); setPassword(""); setShowPassword(false); }}>{register ? "Masuk" : "Daftar"}</button></p>
  </Sheet>;
}

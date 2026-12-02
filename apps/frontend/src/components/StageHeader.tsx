import type { Risk } from "../types";
import { useAuth } from "../auth/AuthProvider";
export default function StageHeader({ onLogin, risk }: { onLogin: () => void; risk: Risk }) {
  const auth = useAuth();
  return <div className="stage-top"><div className="account-controls">
    {auth.status === "checking" ? <span role="status">Memeriksa sesi…</span> : auth.status === "authenticated" ? <><span className="account-email" title={auth.user!.email}>{auth.user!.email}</span><button className="login-chip" onClick={() => void auth.logout()}>Keluar</button></> : auth.status === "error" ? <><span role="alert">{auth.error}</span><button className="login-chip" onClick={() => void auth.refresh()}>Periksa sesi</button><button className="login-chip" onClick={() => void auth.logout()}>Coba keluar lagi</button></> : <button className="login-chip" onClick={onLogin}>Masuk</button>}
  </div><div className="brand"><div className="brand-wordmark"><b>CERNO</b><span>BEDAKAN SEBELUM PERCAYA</span></div><img className="brand-logo" src={`${import.meta.env.BASE_URL}assets/logo-${risk}.svg`} alt="" /></div></div>;
}

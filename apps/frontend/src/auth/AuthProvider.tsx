import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { api, ApiError } from "../lib/api";
export type User = { id: string; email: string; role: "user" | "admin" };
type State = { status: "checking" | "anonymous" | "authenticated" | "error"; user: User | null; error: string };
type Auth = State & { mutate: <T>(path: string, options: RequestInit) => Promise<T>; refresh: () => Promise<void>; login: (email: string, password: string) => Promise<User>; logout: () => Promise<void>; privateGet: <T>(path: string, signal?: AbortSignal) => Promise<T> };
const Context = createContext<Auth | null>(null);
export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<State>({ status: "checking", user: null, error: "" });
  const csrf = useRef(""); const epoch = useRef(0); const busy = useRef(false);
  const checking = useRef<Promise<void> | null>(null); const channel = useRef<BroadcastChannel | null>(null);
  const clear = useCallback(() => { csrf.current = ""; setState({ status: "anonymous", user: null, error: "" }); }, []);
  const refresh = useCallback(() => {
    if (busy.current) return Promise.resolve();
    if (checking.current) return checking.current;
    const generation = epoch.current;
    const task = (async () => {
      try {
        const user = await api<User>("/auth/me");
        const recovered = await api<{ csrf_token: string }>("/auth/csrf");
        if (generation !== epoch.current) return;
        csrf.current = recovered.csrf_token; setState({ status: "authenticated", user, error: "" });
      } catch (error) {
        if (generation !== epoch.current) return;
        if (error instanceof ApiError && error.status === 401) clear();
        else setState({ status: "error", user: null, error: error instanceof Error ? error.message : "Sesi belum dapat diperiksa." });
      }
    })();
    checking.current = task;
    void task.finally(() => { if (checking.current === task) checking.current = null; });
    return task;
  }, [clear]);
  useEffect(() => {
    void refresh(); const focus = () => { void refresh(); }; window.addEventListener("focus", focus);
    if (typeof BroadcastChannel !== "undefined") {
      const bus = new BroadcastChannel("cerno-auth"); channel.current = bus;
      bus.onmessage = () => { epoch.current++; checking.current = null; clear(); void refresh(); };
    }
    return () => { window.removeEventListener("focus", focus); channel.current?.close(); channel.current = null; epoch.current++; checking.current = null; };
  }, [refresh, clear]);
  const login = async (email: string, password: string) => {
    if (busy.current) throw new Error("Permintaan akun masih berjalan.");
    busy.current = true; const generation = ++epoch.current;
    try {
      const result = await api<{ user: User; csrf_token: string }>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
      if (generation !== epoch.current) throw new Error("Sesi berubah. Periksa kembali akun.");
      csrf.current = result.csrf_token; setState({ status: "authenticated", user: result.user, error: "" }); channel.current?.postMessage("changed");
      return result.user;
    } finally { busy.current = false; }
  };
  const logout = async () => {
    if (busy.current) return;
    busy.current = true; ++epoch.current; setState({ status: "checking", user: null, error: "" });
    try {
      if (!csrf.current) csrf.current = (await api<{ csrf_token: string }>("/auth/csrf")).csrf_token;
      try { await api("/auth/logout", { method: "POST", headers: { "X-CSRF-Token": csrf.current } }); }
      catch (error) {
        if (!(error instanceof ApiError && error.status === 403 && error.title === "CSRF tidak valid")) throw error;
        csrf.current = (await api<{ csrf_token: string }>("/auth/csrf")).csrf_token;
        await api("/auth/logout", { method: "POST", headers: { "X-CSRF-Token": csrf.current } });
      }
      clear(); channel.current?.postMessage("changed");
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) { clear(); channel.current?.postMessage("changed"); }
      else setState({ status: "error", user: null, error: "Keluar belum berhasil. Sesi server belum dipastikan berakhir. Coba keluar lagi." });
    } finally { busy.current = false; }
  };
  const privateGet = async <T,>(path: string, signal?: AbortSignal) => {
    try { return await api<T>(path, { signal }); }
    catch (error) { if (error instanceof ApiError && error.status === 401) { epoch.current++; clear(); } throw error; }
  };
  const mutate = async <T,>(path: string, options: RequestInit): Promise<T> => {
    const generation = epoch.current;
    const send = () => { const headers = new Headers(options.headers); headers.set("X-CSRF-Token", csrf.current); return api<T>(path, { ...options, headers }); };
    try {
      try { return await send(); }
      catch (error) {
        if (!(error instanceof ApiError && error.status === 403 && error.title === "CSRF tidak valid")) throw error;
        const recovered = await api<{ csrf_token: string }>("/auth/csrf", { signal: options.signal });
        if (generation !== epoch.current) throw new DOMException("Sesi berubah", "AbortError");
        csrf.current = recovered.csrf_token;
        return await send();
      }
    } catch (error) {
      if (generation === epoch.current && error instanceof ApiError && error.status === 401) { epoch.current++; clear(); }
      throw error;
    }
  };
  return <Context.Provider value={{ ...state, refresh, login, logout, privateGet, mutate }}>{children}</Context.Provider>;
}
export function useAuth() { const auth = useContext(Context); if (!auth) throw new Error("AuthProvider required"); return auth; }

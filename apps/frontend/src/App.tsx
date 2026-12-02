import { useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import WayangBackdrop from "./components/WayangBackdrop";
import StageHeader from "./components/StageHeader";
import CenterStage from "./components/CenterStage";
import Rail from "./components/Rail";
import InputArea from "./components/InputArea";
import DetailSheet from "./components/sheets/DetailSheet";
import OcrSheet from "./components/sheets/OcrSheet";
import ReportSheet from "./components/sheets/ReportSheet";
import HistorySheet from "./components/sheets/HistorySheet";
import LoginSheet from "./components/sheets/LoginSheet";
import AdminSheet from "./components/sheets/AdminSheet";
import { api } from "./lib/api";
import { riskOf, messageOf } from "./lib/contracts";
import type { Analysis, OcrJob, HistoryDetail } from "./lib/contracts";
import type { GuardianState, InputMode, Risk, SheetName } from "./types";

import { useAuth } from "./auth/AuthProvider";

export default function App() {
  const auth = useAuth();
  useEffect(() => { if (auth.status !== "authenticated") setSheet(current => current === "admin" ? null : current); }, [auth.status, auth.user?.id]);
  const [mode, setMode] = useState<InputMode>("text");
  const [value, setValue] = useState("");
  const [guardian, setGuardian] = useState<GuardianState>("idle");
  const [score, setScore] = useState(0);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [screenshot, setScreenshot] = useState<File | null>(null);
  const [sheet, setSheet] = useState<SheetName>(null);
  const [dark, setDark] = useState(false);
  const [parallax, setParallax] = useState({ x: 0, y: 0 });
  const sharedResult = useRef(new URLSearchParams(window.location.hash.slice(1)));
  const request = useRef<AbortController | null>(null);
  const [error, setError] = useState("");
  const [job, setJob] = useState<OcrJob | null>(null);
  const [historical, setHistorical] = useState(false);
  const completedLogin = useRef<string | null>(null);
  const pendingSave = useRef<Analysis | null>(null);
  const previousOwner = useRef(auth.user?.id);
  const [saveNotice, setSaveNotice] = useState("");
  const saving = useRef(false);
  const authRef = useRef(auth); authRef.current = auth;
  const themeTransition = useRef(false);

  const risk: Risk = analysis ? riskOf(analysis) : "safe";
  const isResult = guardian === "safe" || guardian === "suspicious" || guardian === "danger";
  const stageClass = guardian === "danger" ? "theme-danger" : guardian === "suspicious" ? "theme-amber" : "theme-safe";
  const closeSheet = () => { if (sheet === "login") pendingSave.current = null; setSheet(null); };
  const cancelAnalysis = () => { request.current?.abort(); request.current = null; };
  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => {
    if (previousOwner.current && previousOwner.current !== auth.user?.id) {
      pendingSave.current = null; cancelAnalysis(); setAnalysis(null); setGuardian("idle");
      setValue(""); setScreenshot(null); setJob(null); setSheet(null); setSaveNotice("");
    }
    previousOwner.current = auth.user?.id;
  }, [auth.user?.id]);
  const showResult = (result: Analysis, history = false) => {
    setAnalysis(result); setScore(result.risk_score); setGuardian(riskOf(result)); setHistorical(history);
  };
  useEffect(() => {
    let controller: AbortController | null = null;
    const open = (params: URLSearchParams) => {
      const id = params.get("analysis"), token = params.get("token");
      if (!id || !token) return;
      window.history.replaceState(null, "", window.location.pathname + window.location.search);
      cancelAnalysis(); controller?.abort(); controller = new AbortController(); request.current = controller;
      const signal = controller.signal;
      setGuardian("scanning"); setAnalysis(null); setError("");
      void api<Analysis>(`/analyses/${encodeURIComponent(id)}`, { signal, headers: { "X-Access-Token": token } })
        .then(result => { if (!signal.aborted) showResult({ ...result, access_token: token }); })
        .catch(e => { if (!signal.aborted) { setError(messageOf(e)); setGuardian("idle"); } });
    };
    const onHashChange = () => open(new URLSearchParams(window.location.hash.slice(1)));
    open(sharedResult.current); window.addEventListener("hashchange", onHashChange);
    return () => { controller?.abort(); window.removeEventListener("hashchange", onHashChange); };
  }, []);
  const runAnalysis = async (text = value, source = mode, ocr = job) => {
    cancelAnalysis(); pendingSave.current = null;
    if (source === "screenshot" && !text) { if (screenshot) setSheet("ocr"); return; }
    const controller = new AbortController(); request.current = controller;
    setSheet(null); setAnalysis(null); setError(""); setSaveNotice(""); setGuardian("scanning");
    try {
      const result = await api<Analysis>("/analyses", { method: "POST", signal: controller.signal, body: JSON.stringify({
        input_type: source, ...(source === "url" ? { url: text.trim() } : { text: text.trim() }),
        ...(source === "screenshot" ? { ocr_job_id: ocr?.id, ocr_access_token: ocr?.access_token } : {})
      }) });
      if (!controller.signal.aborted) { showResult(result); if (source === "screenshot") { setJob(null); setScreenshot(null); } }
    } catch (e) { if (!controller.signal.aborted) { setError(messageOf(e)); setGuardian("idle"); } }
  };
  const saveResult = async (result: Analysis) => {
    if (saving.current || !result.access_token) return;
    if (Date.parse(result.expires_at) <= Date.now()) { pendingSave.current = null; setSaveNotice("Hasil kedaluwarsa. Lakukan pemeriksaan baru."); return; }
    if (authRef.current.status !== "authenticated") { pendingSave.current = result; setSheet("login"); return; }
    saving.current = true; const controller = new AbortController(); request.current = controller;
    setSaveNotice("Menyimpan…");
    try {
      await authRef.current.mutate("/history", { method: "POST", signal: controller.signal, body: JSON.stringify({ analysis_id: result.id, access_token: result.access_token }) });
      if (!controller.signal.aborted) setSaveNotice("Hasil tersimpan di riwayat.");
    } catch (e) { if (!controller.signal.aborted) setSaveNotice(messageOf(e)); }
    finally { saving.current = false; }
  };
  useEffect(() => {
    if (auth.status !== "authenticated" || !pendingSave.current) return;
    if (completedLogin.current !== auth.user?.id) { pendingSave.current = null; return; }
    completedLogin.current = null;
    const selected = pendingSave.current; pendingSave.current = null;
    setSheet("detail"); void saveResult(selected);
  }, [auth.status, auth.user?.id]);
  const openHistory = (item: HistoryDetail) => {
    cancelAnalysis(); pendingSave.current = null;
    showResult({ id: item.id, created_at: item.snapshot.analyzed_at, expires_at: item.expires_at,
      input_type: item.snapshot.input_type, redacted_input: item.snapshot.redacted_input, ...item.snapshot.result }, true);
    setSaveNotice(""); setSheet("detail");
  };
  const reset = () => { cancelAnalysis(); pendingSave.current = null; setSheet(null); setGuardian("idle"); setScore(0); setAnalysis(null); setValue(""); setScreenshot(null); setJob(null); setError(""); setSaveNotice(""); };
  const changeMode = (next: InputMode) => { reset(); setMode(next); };

  const toggleTheme = (button: HTMLButtonElement) => {
    if (themeTransition.current) return;
    const next = !dark;
    if (!document.startViewTransition || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setDark(next);
      return;
    }

    const rect = button.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    const root = document.documentElement;
    root.style.setProperty("--theme-reveal-x", `${x}px`);
    root.style.setProperty("--theme-reveal-y", `${y}px`);
    root.style.setProperty("--theme-reveal-radius", `${radius}px`);
    root.classList.add("theme-switching");
    themeTransition.current = true;

    const transition = document.startViewTransition(() => flushSync(() => setDark(next)));
    const cleanup = () => {
      root.classList.remove("theme-switching");
      root.style.removeProperty("--theme-reveal-x");
      root.style.removeProperty("--theme-reveal-y");
      root.style.removeProperty("--theme-reveal-radius");
      themeTransition.current = false;
    };
    void transition.finished.then(cleanup, cleanup);
  };

  return (
    <main
      className={`app ${stageClass} ${dark ? "dark" : ""}`}
      onPointerMove={(e) => setParallax({ x: (e.clientX / window.innerWidth - 0.5) * 10, y: (e.clientY / window.innerHeight - 0.5) * 10 })}
    >
      <div className="stage">
        <WayangBackdrop />
        <StageHeader onLogin={() => setSheet("login")} />
        <CenterStage guardian={guardian} isResult={isResult} risk={risk} score={score} parallax={parallax} analysis={analysis} />
        <div className="disclaimer">PENILAIAN RISIKO,<br />BUKAN KEPUTUSAN HUKUM<br />ATAU JAMINAN KEAMANAN</div>
        <Rail mode={mode} setMode={changeMode} openSheet={setSheet} dark={dark} onToggleTheme={toggleTheme} />
        <InputArea
          mode={mode} setMode={setMode} value={value} setValue={setValue}
          guardian={guardian} isResult={isResult} risk={risk} score={score}
          screenshot={screenshot} onSelectScreenshot={file => { setScreenshot(file); setJob(null); }}
          onAnalyze={() => runAnalysis()} onReset={reset} openSheet={setSheet}
        />
        {error && <p className="input-error" role="alert">{error}</p>}
        {saveNotice && sheet !== "detail" && <p role="status">{saveNotice}</p>}
      </div>

      {sheet === "detail" && analysis && <DetailSheet key={analysis.id} analysis={analysis} historical={historical} onClose={closeSheet} reset={reset} save={() => void saveResult(analysis)} saveNotice={saveNotice} />}
      {sheet === "ocr" && screenshot && <OcrSheet file={screenshot} job={job} setJob={setJob} onClose={closeSheet} analyze={(text, reviewedJob) => { setValue(text); void runAnalysis(text, "screenshot", reviewedJob); }} />}
      {sheet === "report" && <ReportSheet onClose={closeSheet} />}
      {sheet === "history" && <HistorySheet key={auth.user?.id || auth.status} onClose={closeSheet} openLogin={() => setSheet("login")} openDetail={openHistory} />}
      {sheet === "login" && <LoginSheet onClose={closeSheet} onSuccess={user => { completedLogin.current = user.id; setSheet(pendingSave.current ? "detail" : null); }} />}
      {sheet === "admin" && auth.status === "authenticated" && auth.user?.role === "admin" && <AdminSheet onClose={closeSheet} />}
    </main>
  );
}

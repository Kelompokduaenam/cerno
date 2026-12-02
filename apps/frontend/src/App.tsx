import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import WayangBackdrop from "./components/WayangBackdrop";
import StageHeader from "./components/StageHeader";
import CenterStage from "./components/CenterStage";
import Rail from "./components/Rail";
import InputArea from "./components/InputArea";
const DetailSheet = lazy(() => import("./components/sheets/DetailSheet"));
const OcrSheet = lazy(() => import("./components/sheets/OcrSheet"));
const ReportSheet = lazy(() => import("./components/sheets/ReportSheet"));
const HistorySheet = lazy(() => import("./components/sheets/HistorySheet"));
const LoginSheet = lazy(() => import("./components/sheets/LoginSheet"));
const AdminSheet = lazy(() => import("./components/sheets/AdminSheet"));
import { updateBrand } from "./lib/branding";
import { ScanRequest } from "./lib/scanRequest";
import { finishScanMotion } from "./lib/motion";
import { ResultAudio, soundPreference, persistSoundPreference } from "./lib/resultAudio";
import Sheet from "./components/Sheet";
import { api, ApiError } from "./lib/api";
import { riskOf, messageOf, validateAnalysis, analysisPayload } from "./lib/contracts";
import type { Analysis, OcrJob, HistoryDetail } from "./lib/contracts";
import type { GuardianState, InputMode, Risk, SheetName } from "./types";

import { useAuth } from "./auth/AuthProvider";

export default function App() {
  const auth = useAuth();
  useEffect(() => { if (auth.status !== "authenticated" || auth.user?.role !== "admin") setSheet(current => current === "admin" ? null : current); }, [auth.status, auth.user?.id, auth.user?.role]);
  const [mode, setMode] = useState<InputMode>("text");
  const [value, setValue] = useState("");
  const [guardian, setGuardian] = useState<GuardianState>("idle");
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [screenshot, setScreenshot] = useState<File | null>(null);
  const [sheet, setSheet] = useState<SheetName>(null);
  const [dark, setDark] = useState(() => { try { const saved = localStorage.getItem("cerno-theme"); if (saved) return saved === "dark"; } catch {} return window.matchMedia("(prefers-color-scheme: dark)").matches; });
  useEffect(() => { try { localStorage.setItem("cerno-theme", dark ? "dark" : "light"); } catch {} }, [dark]);
  useEffect(() => { updateBrand(guardian); }, [guardian]);
  const sharedResult = useRef(new URLSearchParams(window.location.hash.slice(1)));
  const activeScan = useRef<ScanRequest<Analysis> | null>(null);
  const [scanAction, setScanAction] = useState<"wait" | "cancel" | "reveal">("cancel");
  const request = useRef<AbortController | null>(null);
  const saveRequest = useRef<AbortController | null>(null);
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
  const [soundEnabled, setSoundEnabled] = useState(soundPreference);
  const soundEnabledRef = useRef(soundEnabled);
  const [resultAudio] = useState(() => new ResultAudio());
  const toggleSound = () => {
    const enabled = !soundEnabledRef.current;
    soundEnabledRef.current = enabled; setSoundEnabled(enabled); persistSoundPreference(enabled);
    if (enabled) resultAudio.arm(); else resultAudio.stop();
  };
  useEffect(() => () => resultAudio.dispose(), [resultAudio]);

  const risk: Risk = analysis ? riskOf(analysis) : "safe";
  const isResult = guardian === "safe" || guardian === "suspicious" || guardian === "danger";
  const stageClass = guardian === "danger" ? "theme-danger" : guardian === "suspicious" ? "theme-amber" : "theme-safe";
  const closeSheet = () => { if (sheet === "login") pendingSave.current = null; setSheet(null); };
  const cancelAnalysis = () => { if (activeScan.current?.source === "screenshot") setJob(null); activeScan.current?.cancel(); activeScan.current = null; setScanAction("cancel"); resultAudio.stop(); request.current?.abort(); request.current = null; saveRequest.current?.abort(); saveRequest.current = null; };
  useEffect(() => () => { activeScan.current?.cancel(); request.current?.abort(); saveRequest.current?.abort(); }, []);
  useEffect(() => {
    if (previousOwner.current && previousOwner.current !== auth.user?.id) {
      pendingSave.current = null; cancelAnalysis(); setAnalysis(null); setGuardian("idle");
      setValue(""); setScreenshot(null); setJob(null); setSheet(null); setSaveNotice("");
    }
    previousOwner.current = auth.user?.id;
  }, [auth.user?.id]);
  const showResult = (result: Analysis, history = false) => {
    const valid = validateAnalysis(result); setAnalysis(valid); setMode(valid.input_type); setGuardian(riskOf(valid)); setHistorical(history);
  };
  const presentResult = async (scan: ScanRequest<Analysis>, valid: Analysis, started: number, audio = false) => {
    if (!scan.accept(valid) || activeScan.current !== scan) return;
    setScanAction("reveal");
    await finishScanMotion(started, scan.motion.signal);
    if (activeScan.current !== scan) return;
    const result = scan.take();
    if (!result) return;
    activeScan.current = null; request.current = null; setScanAction("cancel");
    showResult(result);
    if (audio && soundEnabledRef.current) resultAudio.play(riskOf(result));
    if (scan.source === "screenshot") { setJob(null); setScreenshot(null); }
  };
  useEffect(() => {
    let controller: AbortController | null = null;
    const open = (params: URLSearchParams) => {
      const id = params.get("analysis"), token = params.get("token");
      if (!id || !token) return;
      window.history.replaceState(null, "", window.location.pathname + window.location.search);
      cancelAnalysis(); controller?.abort(); const scan = new ScanRequest<Analysis>("shared"); activeScan.current = scan; controller = scan.controller; request.current = controller;
      const signal = controller.signal;
      const scanStarted = performance.now();
      pendingSave.current = null; setGuardian("scanning"); setAnalysis(null); setError(""); setSheet(null); setValue(""); setJob(null); setScreenshot(null); setSaveNotice("");
      void api<Analysis>(`/analyses/${encodeURIComponent(id)}`, { signal, headers: { "X-Access-Token": token } })
        .then(async result => {
          if (signal.aborted) return;
          const valid = validateAnalysis({ ...result, access_token: token });
          await presentResult(scan, valid, scanStarted);
        })
        .catch(e => { if (!signal.aborted) { setError(messageOf(e)); setGuardian("idle"); } });
    };
    const onHashChange = () => open(new URLSearchParams(window.location.hash.slice(1)));
    open(sharedResult.current); window.addEventListener("hashchange", onHashChange);
    return () => { controller?.abort(); window.removeEventListener("hashchange", onHashChange); };
  }, []);
  const runAnalysis = async (text = value, source = mode, ocr = job) => {
    cancelAnalysis(); pendingSave.current = null;
    if (source === "screenshot" && (!text.trim() || !ocr || ocr.status !== "completed")) { if (screenshot) setSheet("ocr"); return; }
    if (!text.trim()) return;
    if (soundEnabledRef.current) resultAudio.arm();
    const scan = new ScanRequest<Analysis>(source); activeScan.current = scan;
    const controller = scan.controller; request.current = controller;
    setScanAction(source === "screenshot" ? "wait" : "cancel");
    const scanStarted = performance.now();
    setSheet(null); setAnalysis(null); setError(""); setSaveNotice(""); setGuardian("scanning");
    try {
      const result = await api<Analysis>("/analyses", { method: "POST", signal: controller.signal, body: JSON.stringify(analysisPayload(source, text, ocr)) });
      if (controller.signal.aborted) return;
      const valid = validateAnalysis(result);
      await presentResult(scan, valid, scanStarted, true);
    } catch (e) {
      if (!controller.signal.aborted && activeScan.current === scan) {
        const uncertain = source === "screenshot" && (!(e instanceof ApiError) || e.status === 0 || e.status >= 500 || e.status === 409);
        if (uncertain) setJob(null);
        activeScan.current = null; request.current = null; setScanAction("cancel");
        setError(messageOf(e) + (uncertain ? " Status penggunaan job OCR tidak dapat dipastikan. Mulai OCR baru atau gunakan masukan teks." : "")); setGuardian("idle");
      }
    }
  };
  const saveResult = async (result: Analysis) => {
    if (saving.current || !result.access_token) return;
    if (Date.parse(result.expires_at) <= Date.now()) { pendingSave.current = null; setSaveNotice("Hasil kedaluwarsa. Lakukan pemeriksaan baru."); return; }
    if (authRef.current.status !== "authenticated") { pendingSave.current = result; setSheet("login"); return; }
    saving.current = true; const controller = new AbortController(); saveRequest.current = controller;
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
    setSaveNotice(""); setError(""); setSheet("detail");
  };
  const reset = () => { cancelAnalysis(); pendingSave.current = null; setSheet(null); setGuardian("idle"); setAnalysis(null); setValue(""); setScreenshot(null); setJob(null); setError(""); setSaveNotice(""); };
  const cancelScan = () => { const scan = activeScan.current; if (scan?.phase === "revealing") { scan.skip(); return; } if (scan?.source === "screenshot") return; cancelAnalysis(); setGuardian("idle"); setAnalysis(null); setError(""); };
  const changeMode = (next: InputMode) => { if (next === mode) return; reset(); setMode(next); };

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

    const transition = document.startViewTransition(async () => {
      flushSync(() => setDark(next));
      // Capture the new theme only after its original artwork is decoded.
      await document.querySelector<HTMLImageElement>(".wayang-artwork--active")?.decode().catch(() => undefined);
    });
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
      className={`app ${stageClass} ${dark ? "dark" : ""} ${isResult ? "app--result" : ""} app--${guardian}`}
    >
      <div className="stage">
        <WayangBackdrop dark={dark} state={guardian} />
        <StageHeader risk={isResult ? risk : "safe"} onLogin={() => setSheet("login")} />
        <CenterStage guardian={guardian} isResult={isResult} risk={risk} score={analysis?.risk_score ?? 0} analysis={analysis} />
        <div className="disclaimer">PENILAIAN RISIKO,<br />BUKAN KEPUTUSAN HUKUM<br />ATAU JAMINAN KEAMANAN</div>
        <Rail mode={mode} setMode={changeMode} openSheet={setSheet} dark={dark} onToggleTheme={toggleTheme} soundEnabled={soundEnabled} onToggleSound={toggleSound} />
        <InputArea
          mode={mode} setMode={setMode} value={value} setValue={setValue}
          guardian={guardian} isResult={isResult} risk={risk} score={analysis?.risk_score ?? 0}
          screenshot={screenshot} onSelectScreenshot={file => { setScreenshot(file); setJob(null); }}
          onAnalyze={() => runAnalysis()} onReset={reset} onCancel={cancelScan} scanAction={scanAction} openSheet={setSheet}
        />
        {error && <div className="stage-error" role="alert">{error}<button type="button" onClick={() => setError("")}>Tutup</button></div>}
        {saveNotice && sheet !== "detail" && <p role="status">{saveNotice}</p>}
      </div>

      <Suspense fallback={sheet ? <Sheet title="Memuat panel…" eyebrow="CERNO" onClose={closeSheet}><p role="status">Memuat…</p></Sheet> : null}>
      {sheet === "detail" && analysis && <DetailSheet key={analysis.id} analysis={analysis} historical={historical} onClose={closeSheet} reset={reset} save={() => void saveResult(analysis)} saveNotice={saveNotice} />}
      {sheet === "ocr" && screenshot && <OcrSheet file={screenshot} job={job} setJob={setJob} onClose={closeSheet} analyze={(text, reviewedJob) => { setValue(text); void runAnalysis(text, "screenshot", reviewedJob); }} />}
      {sheet === "report" && <ReportSheet onClose={closeSheet} />}
      {sheet === "history" && <HistorySheet key={auth.user?.id || auth.status} onClose={closeSheet} openLogin={() => setSheet("login")} openDetail={openHistory} />}
      {sheet === "login" && <LoginSheet onClose={closeSheet} onSuccess={user => { completedLogin.current = user.id; setSheet(pendingSave.current ? "detail" : null); }} />}
      {sheet === "admin" && auth.status === "authenticated" && auth.user?.role === "admin" && <AdminSheet onClose={closeSheet} />}
      </Suspense>
    </main>
  );
}

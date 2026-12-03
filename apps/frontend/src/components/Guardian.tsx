import { useLayoutEffect, useRef } from "react";
import type { GuardianState, Risk } from "../types";
import { orbAsset, sceneRisk } from "../lib/scene";
import { syncOrbRotation } from "../lib/motion";

const risks: Risk[] = ["safe", "suspicious", "danger"];
export default function Guardian({ variant, score }: { variant: GuardianState; score?: number }) {
  const showScore = variant !== "idle" && variant !== "scanning";
  const rotor = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const element = rotor.current;
    if (!element) return;
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    const sync = () => syncOrbRotation(element, variant, preference.matches);
    sync();
    preference.addEventListener("change", sync);
    return () => preference.removeEventListener("change", sync);
  }, [variant]);
  useLayoutEffect(() => {
    const element = rotor.current;
    return () => element?.getAnimations().forEach(animation => animation.cancel());
  }, []);
  return (
    <div className={`guardian guardian--${variant}`}>
      {variant === "idle" && <div className="idle-orbits" aria-hidden="true"><div className="idle-orbit idle-orbit--outer"><i/><i/><i/></div><div className="idle-orbit idle-orbit--inner"><i/><i/></div><div className="idle-pulse"/><div className="idle-pulse idle-pulse--echo"/></div>}
      <div className="guardian-halo" aria-hidden="true" />
      <svg className="guardian-ring" viewBox="0 0 400 400" aria-hidden="true">
        <path d="M200 29c37 0 54 17 84 30 30 12 58 13 77 39 19 25 13 53 18 84 5 31 19 55 7 84-12 30-40 39-64 60-24 21-37 47-69 53-31 6-54-13-85-17-31-4-58 6-83-13-25-19-25-48-37-77-12-29-34-49-29-81 5-31 31-45 50-70 19-25 25-53 55-66 29-13 49-26 76-26Z" />
        <circle className="ring-inner" cx="200" cy="200" r="169" />
        <circle className="ring-trail" cx="200" cy="200" r="184" />
      </svg>
      <div className="guardian-art">
        <div className="orb-rotor" ref={rotor}>
          {risks.map(risk => <img key={risk} data-orb-risk={risk} className={`guardian-orb${sceneRisk(variant) === risk ? " guardian-orb--active" : ""}`} src={`${import.meta.env.BASE_URL}${orbAsset(risk)}`} alt="" width="275" height="275" />)}
        </div>
        <div className="orb-reflection" aria-hidden="true" />
        <div className="guardian-readout" aria-live="polite" aria-atomic="true">
          {variant === "idle" && <span className="question-mark" aria-label="Belum diperiksa">?</span>}
          {variant === "scanning" && <span className="scan-mark" aria-label="Memeriksa"><i /><i /><i /></span>}
          {showScore && <><strong>{score}</strong><span className="score-label">/100 · RISK SCORE</span></>}
        </div>
      </div>
      {showScore && <div className="guardian-arrival" aria-hidden="true" />}
    </div>
  );
}

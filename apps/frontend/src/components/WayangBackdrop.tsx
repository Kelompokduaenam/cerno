import { useEffect, useLayoutEffect, useRef } from "react";
import type { CSSProperties } from "react";
import type { GuardianState, Risk } from "../types";
import { backgroundAsset, sceneRisk } from "../lib/scene";
import { revealFromEye, shouldReveal } from "../lib/eyeReveal";

const risks: Risk[] = ["safe", "suspicious", "danger"];
export default function WayangBackdrop({ dark, state }: { dark: boolean; state: GuardianState }) {
  const risk = sceneRisk(state);
  const backdrop = useRef<HTMLDivElement>(null);
  const flash = useRef<HTMLDivElement>(null);
  const previous = useRef({ dark, risk });
  useEffect(() => {
    backdrop.current?.querySelectorAll<HTMLImageElement>(".wayang-artwork").forEach(image => { void image.decode().catch(() => undefined); });
  }, [dark]);
  useLayoutEffect(() => {
    const old = previous.current;
    previous.current = { dark, risk };
    const root = backdrop.current, eye = flash.current;
    if (!root || !eye || !shouldReveal(old, { dark, risk }, window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    const outgoing = root.querySelector<HTMLImageElement>(`[data-art-risk="${old.risk}"]`);
    const incoming = root.querySelector<HTMLImageElement>(`[data-art-risk="${risk}"]`);
    if (outgoing && incoming) return revealFromEye(root, outgoing, incoming, eye);
  }, [dark, risk]);

  return <div className="wayang-backdrop" ref={backdrop} aria-hidden="true">
    {risks.map(variant => {
      const active = risk === variant;
      return <img key={`${dark}-${variant}`} data-art-risk={variant} className={`wayang-artwork${active ? " wayang-artwork--active" : ""}`} src={`${import.meta.env.BASE_URL}${backgroundAsset(dark, variant)}`} alt="" decoding="async" fetchPriority={active ? "high" : "auto"} />;
    })}
    <div className="wayang-ambient" />
    <div ref={flash} className="wayang-eye-flash" style={{ "--eye-glow-mask": `url("${import.meta.env.BASE_URL}assets/wayang-eye-glow.png")` } as CSSProperties}><span style={{ maskImage: `url("${import.meta.env.BASE_URL}assets/wayang-eye-local.svg")` }} /></div>
    {state === "idle" && <div className="idle-atmosphere"><div className="idle-light-flow"/><span className="wayang-spark wayang-spark--one"/><span className="wayang-spark wayang-spark--two"/><span className="wayang-spark wayang-spark--three"/><span className="wayang-spark wayang-spark--four"/></div>}
  </div>;
}

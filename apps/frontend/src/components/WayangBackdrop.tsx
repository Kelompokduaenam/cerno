import type { GuardianState, Risk } from "../types";
import { backgroundAsset, sceneRisk } from "../lib/scene";

const risks: Risk[] = ["safe", "suspicious", "danger"];
export default function WayangBackdrop({ dark, state }: { dark: boolean; state: GuardianState }) {
  const risk = sceneRisk(state);
  const isResult = state === risk;
  return <div className="wayang-backdrop" aria-hidden="true">
    {[false, true].flatMap(night => risks.map(variant => {
      const active = dark === night && risk === variant;
      return <img key={`${night}-${variant}`} className={`wayang-artwork${active ? " wayang-artwork--active" : ""}`} src={`${import.meta.env.BASE_URL}${backgroundAsset(night, variant)}`} alt="" decoding="async" fetchPriority={active ? "high" : "low"} />;
    }))}
    <div className="wayang-ambient" />
    {state === "idle" && <div className="idle-atmosphere"><div className="idle-light-flow"/><span className="wayang-spark wayang-spark--one"/><span className="wayang-spark wayang-spark--two"/><span className="wayang-spark wayang-spark--three"/><span className="wayang-spark wayang-spark--four"/></div>}
    {isResult && <div key={state} className="wayang-ripple" />}
  </div>;
}

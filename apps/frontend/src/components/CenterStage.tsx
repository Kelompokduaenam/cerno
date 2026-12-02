import Guardian from "./Guardian";
import { sceneIndicators } from "../lib/scene";
import { RISK_COPY } from "../lib/contracts";
import type { Analysis } from "../lib/contracts";
import type { GuardianState, Risk } from "../types";

type Props = {
  guardian: GuardianState;
  isResult: boolean;
  risk: Risk;
  score: number;
  analysis: Analysis | null;
};

export default function CenterStage({ guardian, isResult, risk, score, analysis }: Props) {
  return (
    <div className={`center-stage ${isResult ? "center-stage--result" : ""}`}>
      {isResult && (
        <div className="risk-heading">
          <span className="risk-icon">{risk === "safe" ? "✓" : "!"}</span>
          <div><span>HASIL ANALISIS</span><h1>{RISK_COPY[risk]}</h1></div>
        </div>
      )}
      <div className="guardian-wrap">
        {isResult && analysis && (
          <div className="evidence-cloud" aria-label="Pola yang ditemukan pada masukan">
            {sceneIndicators(analysis).map(item => (
              <span key={item.text}><i aria-hidden="true">{item.symbol}</i><b>{item.text}</b></span>
            ))}
          </div>
        )}
        <Guardian variant={guardian} score={score} />
      </div>
      {guardian === "idle" && <div className="idle-caption"><span className="idle-ready"><i aria-hidden="true"/> SIAP MEMERIKSA</span><b>Bedakan sebelum percaya.</b><small>Masukkan pesan, URL, atau screenshot.</small></div>}
      {guardian === "scanning" && (
        <div className="scan-caption"><span /><b>Membandingkan pola pesan</b><small>Mohon tunggu, jangan buka tautan dulu.</small></div>
      )}
    </div>
  );
}

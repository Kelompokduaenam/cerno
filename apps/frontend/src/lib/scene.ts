import type { GuardianState, Risk } from "../types";
import type { Analysis } from "./contracts";

export function sceneRisk(state: GuardianState): Risk {
  return state === "idle" || state === "scanning" ? "safe" : state;
}
export function backgroundAsset(dark: boolean, state: GuardianState): string {
  return `assets/background-${dark ? "dark" : "light"}-${sceneRisk(state)}.webp`;
}
export function orbAsset(state: GuardianState): string {
  return `assets/orb-${sceneRisk(state)}.svg`;
}

export type SceneIndicator = { text: string; symbol: "!" | "✓" | "·" };
/** Display only observed backend signals. A low score does not establish safety. */
export function sceneIndicators(analysis: Analysis): SceneIndicator[] {
  const indicators: SceneIndicator[] = analysis.evidence.map(e => ({ text: e.title, symbol: e.weight > 0 ? "!" : "·" }));
  for (const s of analysis.ai_signals ?? []) {
    if (s.status === "completed") indicators.push({ text: `${s.task === "text" ? "AI teks" : "AI URL"}: ${s.label ?? "diperiksa"}`, symbol: "·" });
  }
  if (analysis.checks.text_rules === "completed" && analysis.evidence.length === 0) {
    indicators.push({ text: "Tidak ada pola aturan terdeteksi", symbol: "✓" });
  }
  if (analysis.checks.url_reputation === "not_checked" || analysis.checks.url_reputation === "not_configured") {
    indicators.push({ text: "Reputasi URL belum diperiksa", symbol: "·" });
  }
  if (!indicators.length) indicators.push({ text: "Lihat rincian pemeriksaan", symbol: "·" });
  return indicators.filter((item, index, all) => all.findIndex(other => other.text === item.text) === index).slice(0, 3);
}

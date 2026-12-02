import type { GuardianState } from "../types";
import { RISK_COPY } from "./contracts";
import { sceneRisk } from "./scene";
export function updateBrand(state: GuardianState) {
  const result = state === "safe" || state === "suspicious" || state === "danger";
  const variant = sceneRisk(state);
  const href = `${import.meta.env.BASE_URL}assets/favicon-${variant}.svg`;
  const existing = document.querySelector<HTMLLinkElement>("link#cerno-favicon");
  const link = existing ?? document.createElement("link");
  link.id = "cerno-favicon"; link.rel = "icon"; link.type = "image/svg+xml";
  if (link.getAttribute("href") !== href) link.href = href;
  if (!existing) document.head.append(link);
  document.title = result ? `${RISK_COPY[state]} · CERNO` : state === "scanning" ? "Memeriksa… · CERNO" : "CERNO — Bedakan sebelum percaya";
}

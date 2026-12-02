import type { GuardianState } from "../types";

export const MIN_SCAN_MS = 1050;
/** Keep even instant responses legible, without delaying slow requests or errors. */
export function scanDelay(start: number, now: number, reduced: boolean): number {
  return reduced ? 0 : Math.max(0, MIN_SCAN_MS - (now - start));
}
export function finishScanMotion(start: number, signal: AbortSignal): Promise<void> {
  const delay = scanDelay(start, performance.now(), window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  if (delay <= 0 || signal.aborted) return Promise.resolve();
  return new Promise(resolve => {
    const finish = () => { window.clearTimeout(timer); signal.removeEventListener("abort", finish); resolve(); };
    const timer = window.setTimeout(finish, delay);
    signal.addEventListener("abort", finish, { once: true });
  });
}
/** Crystal rotates independently of text. Preserve the angle across phases and settle upright. */
export function syncOrbRotation(rotor: HTMLElement, state: GuardianState, reduced: boolean): void {
  if (!rotor.animate || !rotor.getAnimations) return;
  const transform = getComputedStyle(rotor).transform;
  const matrix = transform === "none" ? null : new DOMMatrixReadOnly(transform);
  const angle = matrix ? ((Math.atan2(matrix.b, matrix.a) * 180 / Math.PI) % 360 + 360) % 360 : 0;
  rotor.getAnimations().forEach(animation => animation.cancel());
  if (reduced) return;
  const rotation = (deg: number) => `rotate(${deg}deg)`;
  if (state === "scanning") {
    rotor.animate([{ transform: rotation(angle) }, { transform: rotation(angle + 360) }], { duration: 1450, iterations: Infinity, easing: "linear" });
  } else if (angle > .5 && angle < 359.5) {
    const target = angle < 35 && state === "idle" ? 0 : 360;
    rotor.animate([{ transform: rotation(angle) }, { transform: rotation(target) }], { duration: 650, easing: "cubic-bezier(.12,.72,.20,1)" });
  }
}

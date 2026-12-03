import type { Risk } from "../types";

const ART_WIDTH = 2724, ART_HEIGHT = 1689;
// The local mask's viewBox is 1840 551 216 128: same path as the user's original tracing.
const EYE = { x: 1948, y: 615, width: 216, height: 128 };
export const EYE_REVEAL_MS = 1600;
export const EYE_IGNITION_MS = 320;
// Deliberate ignition, a small local spread, then a sweep across the scene.
// Both clip motion and orb arrival use this exact same timeline.
export const REVEAL_STOPS = [
  { ms: 0, fraction: 0 },
  { ms: EYE_IGNITION_MS, fraction: 0 },
  { ms: 520, fraction: .10 },
  { ms: 800, fraction: .34 },
  { ms: 1210, fraction: .76 },
  { ms: EYE_REVEAL_MS, fraction: 1 },
] as const;

export function eyeGeometry(width: number, height: number, positionX = .5, positionY = .5) {
  const scale = Math.max(width / ART_WIDTH, height / ART_HEIGHT);
  const x = (width - ART_WIDTH * scale) * positionX + EYE.x * scale;
  const y = (height - ART_HEIGHT * scale) * positionY + EYE.y * scale;
  const radius = Math.ceil(Math.hypot(Math.max(Math.abs(x), Math.abs(width - x)), Math.max(Math.abs(y), Math.abs(height - y)))) + 2;
  return { x, y, radius, width: EYE.width * scale, height: EYE.height * scale };
}
export function waveArrival(fraction: number): number {
  const target = Math.min(1, Math.max(0, fraction));
  if (target === 0) return EYE_IGNITION_MS;
  for (let i = 2; i < REVEAL_STOPS.length; i++) {
    const a = REVEAL_STOPS[i - 1], b = REVEAL_STOPS[i];
    if (target <= b.fraction) return Math.round(a.ms + (b.ms - a.ms) * (target - a.fraction) / (b.fraction - a.fraction));
  }
  return EYE_REVEAL_MS;
}
export function shouldReveal(previous: {dark: boolean; risk: Risk}, next: {dark: boolean; risk: Risk}, reduced: boolean) {
  // Includes result -> idle (reset) and any other same-theme change of risk.
  return !reduced && previous.dark === next.dark && previous.risk !== next.risk;
}

/** One fullscreen clip, local opacity/transform only; no animated filters. */
export function revealFromEye(backdrop: HTMLElement, outgoing: HTMLImageElement, incoming: HTMLImageElement, flash: HTMLElement): () => void {
  if (!incoming.animate || !CSS.supports('clip-path', 'circle(1px at 1px 1px)')) return () => {};
  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (preference.matches) return () => {};
  const position = getComputedStyle(incoming).objectPosition.split(/\s+/);
  const percent = (value?: string) => value?.endsWith('%') ? parseFloat(value) / 100 : .5;
  const g = eyeGeometry(backdrop.clientWidth, backdrop.clientHeight, percent(position[0]), percent(position[1]));
  const circle = (radius: number) => `circle(${radius}px at ${g.x}px ${g.y}px)`;
  const stage = backdrop.closest<HTMLElement>('.stage');
  const orb = stage?.querySelector<HTMLElement>('.guardian-wrap');
  const rect = backdrop.getBoundingClientRect(), orbRect = orb?.getBoundingClientRect();
  const arrival = orbRect ? waveArrival(Math.hypot(orbRect.left + orbRect.width / 2 - rect.left - g.x, orbRect.top + orbRect.height / 2 - rect.top - g.y) / g.radius) : 900;
  const oldOrb = stage?.querySelector<HTMLImageElement>(`[data-orb-risk="${outgoing.dataset.artRisk}"]`);
  const newOrb = stage?.querySelector<HTMLImageElement>(`[data-orb-risk="${incoming.dataset.artRisk}"]`);
  const animations: Animation[] = [];
  let ended = false;
  const finish = () => {
    if (ended) return;
    ended = true;
    animations.forEach(a => a.cancel());
    incoming.style.removeProperty('clip-path');
    incoming.style.removeProperty('will-change');
    outgoing.classList.remove('wayang-artwork--underlay');
    backdrop.classList.remove('wayang-backdrop--revealing');
    flash.classList.remove('wayang-eye-flash--active');
    for (const image of [oldOrb, newOrb]) {
      image?.style.removeProperty('opacity');
      image?.style.removeProperty('transition');
    }
    window.removeEventListener('resize', finish);
    preference.removeEventListener('change', finish);
  };
  outgoing.classList.add('wayang-artwork--underlay');
  backdrop.classList.add('wayang-backdrop--revealing');
  incoming.style.clipPath = circle(0);
  incoming.style.willChange = 'clip-path';
  flash.style.left = `${g.x}px`; flash.style.top = `${g.y}px`;
  flash.style.width = `${g.width}px`; flash.style.height = `${g.height}px`;
  // Keep the crystal in the outgoing colour until the wave reaches it.
  if (oldOrb && newOrb && oldOrb !== newOrb) {
    for (const image of [oldOrb, newOrb]) image.style.transition = 'none';
    oldOrb.style.opacity = '1'; newOrb.style.opacity = '0';
  }
  window.addEventListener('resize', finish, { once: true });
  preference.addEventListener('change', finish);
  const start = () => {
    if (ended) return;
    flash.classList.add('wayang-eye-flash--active');
    const wave = incoming.animate(REVEAL_STOPS.map(s => ({ clipPath: circle(g.radius * s.fraction), offset: s.ms / EYE_REVEAL_MS })), { duration: EYE_REVEAL_MS, easing: 'linear', fill: 'both' });
    animations.push(wave);
    if (oldOrb && newOrb && oldOrb !== newOrb) {
      // New artwork is already stacked above the old artwork by the active class.
      const duration = Math.min(340, EYE_REVEAL_MS - arrival);
      animations.push(newOrb.animate([{ opacity: 0 }, { opacity: 1 }], { delay: arrival, duration, easing: 'ease-out', fill: 'both' }));
    }
    // Keep result text from stealing focus from the eye before the wave arrives.
    // WAAPI opacity is temporary; the existing CSS drift/breathing continues independently.
    stage?.querySelectorAll<HTMLElement>('.risk-heading, .guardian-readout strong, .score-label, .evidence-cloud > span').forEach((el, i) => {
      const delay = Math.min(arrival + (i > 2 ? 80 + (i - 3) * 65 : 30), EYE_REVEAL_MS - 220);
      animations.push(el.animate([{ opacity: 0 }, { opacity: 1 }], { delay, duration: Math.min(300, EYE_REVEAL_MS - delay), easing: 'ease-out', fill: 'both' }));
    });
    stage?.querySelectorAll<HTMLElement>('.idle-orbits, .idle-caption, .question-mark').forEach(el => {
      const opacity = el.classList.contains('question-mark') ? .48 : 1;
      animations.push(el.animate([{ opacity: 0 }, { opacity }], { delay: arrival, duration: Math.min(260, EYE_REVEAL_MS - arrival), easing: 'ease-out', fill: 'both' }));
    });
    const pulse = stage?.querySelector<HTMLElement>('.guardian-arrival');
    if (pulse) animations.push(pulse.animate([{ opacity: 0, transform: 'scale(.96)', offset: 0 }, { opacity: .65, transform: 'scale(1)', offset: .12 }, { opacity: 0, transform: 'scale(1.65)', offset: 1 }], { delay: arrival, duration: Math.min(650, EYE_REVEAL_MS - arrival), easing: 'ease-out', fill: 'both' }));
    wave.onfinish = finish;
  };
  // Predecode all three current-mode assets; start immediately if already ready.
  if (incoming.complete && incoming.naturalWidth > 0) start();
  else incoming.decode().then(start, finish);
  return finish;
}

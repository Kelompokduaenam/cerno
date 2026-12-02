import type { Risk } from "../types";

export const SOUND_KEY = "cerno-result-sound";
export function soundPreference(): boolean {
  try { return localStorage.getItem(SOUND_KEY) !== "off"; } catch { return true; }
}
export function persistSoundPreference(enabled: boolean): void {
  try { localStorage.setItem(SOUND_KEY, enabled ? "on" : "off"); } catch { /* storage may be unavailable */ }
}

type Tone = { hz: number; offset: number; duration: number; gain: number };
// Original, short glass-like cues. All three share one timbre and differ in contour.
export const RESULT_CUES: Record<Risk, readonly Tone[]> = {
  safe: [{ hz: 523.25, offset: 0, duration: .46, gain: .065 }, { hz: 659.25, offset: .105, duration: .48, gain: .062 }, { hz: 783.99, offset: .23, duration: .53, gain: .056 }],
  suspicious: [{ hz: 523.25, offset: 0, duration: .39, gain: .07 }, { hz: 466.16, offset: .18, duration: .45, gain: .075 }],
  danger: [{ hz: 392, offset: 0, duration: .43, gain: .079 }, { hz: 293.66, offset: .17, duration: .54, gain: .085 }, { hz: 196, offset: .17, duration: .42, gain: .035 }],
};

/** Audio is unlocked only by a user-initiated scan. No autoplay on shared/history views. */
export class ResultAudio {
  private context: AudioContext | null = null;
  private output: GainNode | null = null;
  private voices = new Set<OscillatorNode>();

  arm(): void {
    try {
      const Audio = window.AudioContext ?? (window as Window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
      if (!Audio) return;
      if (!this.context || this.context.state === "closed") {
        this.context = new Audio();
        this.output = this.context.createGain();
        this.output.gain.value = .8;
        this.output.connect(this.context.destination);
      }
      if (this.context.state !== "running") void this.context.resume().catch(() => undefined);
    } catch { /* audio never blocks analysis */ }
  }

  play(risk: Risk): boolean {
    const ctx = this.context, output = this.output;
    if (!ctx || !output || ctx.state !== "running" || document.hidden) return false;
    this.stop();
    try {
      const start = ctx.currentTime + .16;
      for (const tone of RESULT_CUES[risk]) {
        for (const [ratio, amplitude, decay] of [[1, 1, 1], [2, .13, .56], [3.01, .035, .34]]) {
          const osc = ctx.createOscillator(), envelope = ctx.createGain();
          const at = start + tone.offset, end = at + tone.duration * decay;
          osc.type = "sine";
          osc.frequency.value = tone.hz * ratio;
          envelope.gain.setValueAtTime(.0001, at);
          envelope.gain.exponentialRampToValueAtTime(tone.gain * amplitude, at + .025);
          envelope.gain.exponentialRampToValueAtTime(.0001, end);
          osc.connect(envelope); envelope.connect(output);
          this.voices.add(osc);
          osc.onended = () => { this.voices.delete(osc); osc.disconnect(); envelope.disconnect(); };
          osc.start(at); osc.stop(end + .01);
        }
      }
      return true;
    } catch { this.stop(); return false; }
  }

  stop(): void {
    for (const voice of this.voices) { try { voice.stop(); } catch { /* already ended */ } }
    this.voices.clear();
  }

  dispose(): void {
    this.stop();
    const ctx = this.context;
    this.context = null; this.output = null;
    if (ctx && ctx.state !== "closed") void ctx.close().catch(() => undefined);
  }
}

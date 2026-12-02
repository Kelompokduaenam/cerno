export class ScanRequest<T> {
  readonly controller = new AbortController();
  readonly motion = new AbortController();
  phase: "sending" | "revealing" | "done" = "sending";
  private result: T | null = null;
  constructor(readonly source: "text" | "url" | "screenshot" | "shared") {}
  accept(result: T): boolean {
    if (this.controller.signal.aborted || this.phase !== "sending") return false;
    this.result = result; this.phase = "revealing"; return true;
  }
  skip(): void { if (this.phase === "revealing") this.motion.abort(); }
  take(): T | null {
    if (this.controller.signal.aborted || this.phase !== "revealing") return null;
    const result = this.result; this.result = null; this.phase = "done"; return result;
  }
  cancel(): void { this.controller.abort(); this.motion.abort(); this.result = null; }
}

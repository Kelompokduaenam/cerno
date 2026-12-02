import { useAuth } from "../auth/AuthProvider";
import { Icon } from "./Icon";
import type { InputMode, SheetName } from "../types";

const modeItems: { mode: InputMode; icon: string; short: string; label: string }[] = [
  { mode: "text", icon: "text", short: "Aa", label: "Teks pesan" },
  { mode: "url", icon: "link", short: "://", label: "URL" },
  { mode: "screenshot", icon: "image", short: "", label: "Screenshot" },
];

export default function Rail({ mode, setMode, openSheet, dark, onToggleTheme, soundEnabled = true, onToggleSound }: {
  mode: InputMode; setMode: (m: InputMode) => void; openSheet: (s: SheetName) => void; dark: boolean; onToggleTheme: (button: HTMLButtonElement) => void; soundEnabled?: boolean; onToggleSound?: () => void;
}) {
  const auth = useAuth();
  const actions = [
    { icon: "flag", label: "Lapor anonim", sheet: "report" as SheetName },
    { icon: "clock", label: "Riwayat", sheet: "history" as SheetName },
    { icon: "shield", label: "Admin", sheet: "admin" as SheetName },
  ];
  return (
    <nav className="rail" data-mode={mode} aria-label="Pilih jenis pemeriksaan dan menu">
      <span className="rail-selection" aria-hidden="true"><span key={mode} className="rail-selection-core" /></span>
      {modeItems.map((item) => (
        <button key={item.mode} className={mode === item.mode ? "active" : ""} onClick={() => setMode(item.mode)} aria-label={item.label} aria-pressed={mode === item.mode} data-tip={item.label}>
          {item.short || <Icon name={item.icon} />}
        </button>
      ))}
      <span className="rail-divider" />
      {actions.filter(item => item.sheet !== "admin" || (auth.status === "authenticated" && auth.user?.role === "admin")).map((item) => (
        <button key={item.label} onClick={() => openSheet(item.sheet)} aria-label={item.label} data-tip={item.label}><Icon name={item.icon} /></button>
      ))}
      {onToggleSound && <button type="button" className="rail-sound" onClick={onToggleSound} aria-label="Suara hasil pemeriksaan" aria-pressed={soundEnabled} data-tip={soundEnabled ? "Matikan suara" : "Aktifkan suara"}><Icon name={soundEnabled ? "volume" : "volume-off"} /></button>}
      <button onClick={(event) => onToggleTheme(event.currentTarget)} aria-label={dark ? "Gunakan mode terang" : "Gunakan mode gelap"} data-tip={dark ? "Mode terang" : "Mode gelap"}><Icon name={dark ? "sun" : "moon"} /></button>
    </nav>
  );
}

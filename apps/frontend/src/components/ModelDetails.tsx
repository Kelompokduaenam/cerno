import type { MetricValue, ModelMetadata } from "../lib/contracts";
import { checkLabel, formatNumber } from "../lib/contracts";
const metricLabel = (key: string) => ({support: "Jumlah sampel", per_class: "Per kelas", precision: "Precision", recall: "Recall", "f1-score": "F1", "macro avg": "Rata-rata macro", "weighted avg": "Rata-rata berbobot"} as Record<string,string>)[key] || checkLabel(key);
function Metrics({ values }: { values: Record<string, MetricValue> }) {
  if (!Object.keys(values).length) return <p>Metrik evaluasi belum tersedia.</p>;
  return <dl className="metric-list">{Object.entries(values).map(([key,value]) => <div key={key}><dt>{metricLabel(key)}</dt><dd>{value !== null && typeof value === "object" && !Array.isArray(value)
    ? <details><summary>Rincian {metricLabel(key)}</summary><Metrics values={value}/></details>
    : typeof value === "number" && Number.isFinite(value) ? formatNumber(value, key === "support" ? 0 : 4) : "Tidak tersedia"}</dd></div>)}</dl>;
}
export default function ModelDetails({ model: m }: { model: ModelMetadata }) {
  return <div className="model-details"><h3>{m.name}</h3><p>{m.version || "Versi belum tersedia"} · {checkLabel(m.kind)}</p><p>Evaluasi: {checkLabel(m.evaluation_status)}{m.evaluation_split ? ` · split ${m.evaluation_split}` : ""}{m.evaluation_sample_count != null ? ` · ${m.evaluation_sample_count} sampel` : ""}</p>{m.runtime_status && <p>Runtime: {checkLabel(m.runtime_status)}{m.code ? ` (${m.code})` : ""}</p>}{m.threshold != null && <p>Ambang model: {formatNumber(m.threshold, 4)}</p>}{m.contributes_to_risk_score != null && <p>{m.contributes_to_risk_score ? "Berkontribusi pada skor risiko" : "Tidak berkontribusi pada skor risiko"}</p>}{m.score_calibrated === false && <p className="fine-print">Skor model belum terkalibrasi.</p>}{m.evaluation_metrics ? <><p className="fine-print">Metrik rasio memakai skala 0–1; jumlah sampel adalah hitungan. Ini metrik evaluasi, bukan probabilitas prediksi.</p><Metrics values={m.evaluation_metrics}/></> : <p>Metrik evaluasi belum tersedia.</p>}</div>;
}

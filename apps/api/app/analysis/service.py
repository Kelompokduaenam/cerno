from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analysis.models import Analysis
from app.auth.models import User
from app.db import as_utc, utcnow
from app.errors import problem
from app.security import verify_token
from app.url.domain import URL_PATTERN, normalize_url
from app.url.application import inspect_url
from app.analysis.domain import redact, text_evidence, risk_level, recommendations

VERSION = "baseline-rules-v1"


def assess(text: str, explicit_url: str | None, db: Session) -> dict:
    from app.ai.registry import registry
    from app.config import settings
    hybrid = registry.mode == 'final' and settings.risk_policy == 'hybrid-v1'
    if explicit_url is not None:
        text = ''
    urls = [explicit_url] if explicit_url else URL_PATTERN.findall(text)
    limited = False
    if hybrid:
        from app.ai.features import canonical_url
        unique = {}
        for raw in urls:
            try:
                key = canonical_url(raw)
            except (ValueError, UnicodeError):
                raise problem(422, 'URL tidak valid', 'Periksa URL yang terdapat pada masukan.')
            if key not in unique:
                if len(unique) == 5:
                    limited = True
                    break
                unique[key] = key
        urls = list(unique.values())
    score, evidence = text_evidence(text)
    text_rule_score = score
    url_rule_scores = []
    community_by_host = {}
    url_results = []
    for raw in urls[:5]:
        url_check = inspect_url(raw)
        host = url_check["host"]
        flags = url_check["lexical_flags"]
        url_rule_scores.append(min(10*len(flags),20))
        if flags:
            score += min(10 * len(flags), 20)
            evidence.append({"code": "struktur_url", "title": "Struktur URL perlu diperiksa", "description": f"Domain {host} memiliki ciri yang perlu diverifikasi.", "weight": min(10 * len(flags), 20)})
        from app.community.service import community_signal
        if hybrid and host in community_by_host:
            community = community_by_host[host]
        else:
            community = community_signal(db, raw, "url")
            community_by_host[host] = community
        if community.get("accepted_count", 0):
            score += min(community["accepted_count"] * 3, 15)
        url_results.append({**url_check, "community": community})
    score = min(score, 100)
    level = risk_level(score)
    result = {"risk_score": score, "risk_level": level, "evidence": evidence, "checks": {"text_rules": "completed", "url_reputation": "not_checked" if urls else "not_applicable"}, "url_results": url_results, "limitations": ["Skor berasal dari aturan awal, belum dari model AI terlatih."] + (["Reputasi URL belum diperiksa oleh provider eksternal."] if urls else []), "recommendations": recommendations(level, bool(urls)), "version": VERSION}
    from app.ai.registry import registry
    result.update(ai_signals=[], models=registry.metadata(), risk_policy_version=VERSION)
    if registry.mode in {"candidate", "final"}:
        signals = result['ai_signals']
        if text.strip():
            signals.append(registry.predict('text',text))
        for index, raw in enumerate(urls[:5]):
            signals.append(registry.predict('url',raw,url_index=index))
        if registry.mode == 'final' and any(s['status'] != 'completed' for s in signals):
            raise problem(503, 'Layanan AI belum tersedia', 'Analisis final belum dapat diselesaikan. Coba lagi setelah layanan AI pulih.')
        for task in ('text','url'):
            relevant = [s for s in signals if s['task'] == task]
            result['checks']['ai_'+task] = ('error' if any(s['status']=='error' for s in relevant) else 'unavailable' if any(s['status']=='unavailable' for s in relevant) else 'completed') if relevant else 'not_applicable'
        result['limitations'][0] = 'Skor utama berasal dari aturan. Sinyal AI kandidat validation belum dipakai menentukan skor dan belum terkalibrasi.'
        if registry.mode == 'final':
            result['limitations'][0] = 'Skor utama berasal dari aturan. Sinyal model lulus gate test disajikan terpisah, belum terkalibrasi dan tidak menentukan skor utama.'
        if any(s['status'] != 'completed' for s in signals):
            result['limitations'].append('Sebagian sinyal AI kandidat tidak tersedia atau gagal; skor tetap berasal dari aturan.')
        if any(s['truncated'] for s in signals):
            result['limitations'].append('Model teks hanya memeriksa 4000 karakter pertama setelah normalisasi.')
    else:
        result['checks'].update(ai_text='not_checked', ai_url='not_checked')
    if hybrid:
        from app.analysis.policy import combine, VERSION as policy_version
        try:
            breakdown = combine(result['ai_signals'],text_rule_score,url_rule_scores,
                                [v['score_contribution'] for v in community_by_host.values()])
        except ValueError:
            raise problem(503, 'Layanan AI belum tersedia', 'Sinyal AI tidak dapat dipakai untuk analisis gabungan.')
        result.update(risk_score=breakdown['final_score'],risk_level=risk_level(breakdown['final_score']),
                      version=policy_version,risk_policy_version=policy_version,score_breakdown=breakdown)
        result['recommendations'] = recommendations(result['risk_level'],bool(urls))
        result['limitations'][0] = 'Skor gabungan merupakan indeks kebijakan AI, aturan dan komunitas; bukan probabilitas penipuan. Bobot evidence aturan tidak dijumlahkan langsung menjadi skor.'
        for model in result['models']:
            model['contributes_to_risk_score'] = any(s['task'] in model['name'] and s.get('used_for_score') for s in result['ai_signals'])
        if limited:
            result['limitations'].append('Hanya lima URL kanonis unik pertama yang diperiksa.')
            result['checks']['url_coverage'] = 'incomplete'
    return result



def authorize_analysis(db: Session, analysis_id: str, token: str | None, user: User | None) -> Analysis:
    analysis = db.get(Analysis, analysis_id)
    if analysis is None or as_utc(analysis.expires_at) <= utcnow():
        raise problem(404, "Hasil tidak ditemukan", "Hasil tidak ada atau masa aksesnya sudah habis.")
    if user and analysis.owner_id == user.id:
        return analysis
    if not token or not verify_token(token, analysis.token_hash):
        raise problem(403, "Akses ditolak", "Token akses hasil tidak sah.")
    return analysis


def analysis_metrics(db: Session) -> dict:
    rows = db.execute(select(Analysis.risk_level, func.count(Analysis.id)).where(Analysis.expires_at > utcnow()).group_by(Analysis.risk_level)).all()
    distribution = {"low": 0, "medium": 0, "high": 0}
    for level, count in rows:
        distribution[level] = count
    return {"analysis_count": sum(distribution.values()), "risk_distribution": distribution}

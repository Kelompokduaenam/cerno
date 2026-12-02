"""Fixed product index policy; not a calibrated probability."""
import math
import json
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
VERSION='hybrid-risk-v1'
def half_up(value):return int(Decimal(str(value)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def ai_index(probability,threshold):
    if not math.isfinite(probability) or not 0<=probability<=1 or not 0<threshold<1:raise ValueError('Invalid model signal')
    return 50*probability/threshold if probability<threshold else 50+50*(probability-threshold)/(1-threshold)
def combine(signals,text_rule_score,url_rule_scores,community_points):
    if not signals or any(s['status']!='completed' for s in signals):raise ValueError('AI signals required')
    indexed=[ai_index(s['model_score'],s['threshold']) for s in signals]
    winner=max(range(len(signals)),key=lambda i:indexed[i])
    rules=max(min(max(text_rule_score,0)/90,1),max([min(max(v,0)/20,1) for v in url_rule_scores] or [0]))
    ai_points=.8*indexed[winner];rule_points=20*rules
    base=half_up(ai_points+rule_points)
    requested=max([min(15,max(0,v)) for v in community_points] or [0])
    final=min(base+requested,69 if base<70 else 100)
    for i,s in enumerate(signals):s['used_for_score']=i==winner
    return dict(policy_version=VERSION,ai_weight=.8,rules_weight=.2,ai_index=indexed[winner],
        selected_signal={'task':signals[winner]['task'],'url_index':signals[winner].get('url_index')},
        ai_points=ai_points,rules_normalized=rules,rules_points=rule_points,base_score=base,
        community_requested=requested,community_applied=final-base,community_limited=final<base+requested,
        final_score=final,calibrated=False,evidence_weights_additive=False)
def metadata():
    report=json.loads(Path(__file__).with_name('policy_validation.json').read_text())
    return dict(validation=report,version=VERSION,ai_weight=.8,rules_weight=.2,medium_threshold=30,high_threshold=70,
                community_cap=15,community_can_create_high=False,evaluation_split='validation',
                evaluation_status=report['evaluation_status'],independent_test_evaluated=False)

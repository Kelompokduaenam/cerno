import pytest
from app.analysis.policy import combine,ai_index,half_up
from app.analysis.domain import risk_level

def signal(p,task='text',t=.575,index=None):
 s=dict(task=task,status='completed',model_score=p,threshold=t)
 if index is not None:s['url_index']=index
 return s

def test_mapping_rounding_and_boundaries():
 assert [ai_index(p,.575) for p in [0,.575,1]]==[0,50,100]
 assert half_up(29.5)==30 and half_up(69.5)==70
 assert [risk_level(n) for n in [29,30,69,70]]==['low','medium','medium','high']

def test_strongest_signal_and_rule_maximum():
 signals=[signal(.1),signal(1,'url',.675,0)]
 r=combine(signals,90,[20,20],[0])
 assert r['final_score']==100 and r['selected_signal']=={'task':'url','url_index':0}
 assert r['rules_points']==20 and [s['used_for_score'] for s in signals]==[False,True]
 r2=combine([signal(.575),signal(.675,'url',.675,0)],0,[],[])
 assert r2['selected_signal']['task']=='text'

def test_community_cannot_create_high_or_accumulate():
 p=.575+(1-.575)*.7
 base=combine([signal(p)],0,[],[])['base_score']
 assert base<70
 r=combine([signal(p)],0,[],[15,15,100])
 assert r['final_score']==69 and r['community_requested']==15 and r['community_limited']
 assert combine([signal(1)],0,[],[15])['final_score']==95
 assert combine([signal(0)],0,[],[15])['final_score']==15

def test_missing_or_invalid_signal_rejected():
 with pytest.raises(ValueError):combine([],0,[],[])
 with pytest.raises(ValueError):ai_index(float('nan'),.575)
 with pytest.raises(ValueError):combine([dict(task='text',status='unavailable')],0,[],[])

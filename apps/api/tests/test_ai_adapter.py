import json
from pathlib import Path
from types import SimpleNamespace
import pytest
pytest.importorskip("sklearn")
from app.ai.registry import Registry
from app.ai import features

def config(path):
 return SimpleNamespace(ai_mode='candidate',production=False,ai_model_dir=str(path),ai_psl_library='',ai_psl_data='')

def test_loader_rejects_bad_manifest_and_checksum(tmp_path):
 r=Registry();r.load(config(tmp_path));assert r.entries['text']['code']=='MODEL_MISSING'
 m={'schema_version':1,'task':'text_risk','labels':['non_risky','risky'],'positive_label':'risky','class_encoding':{'0':'non_risky','1':'risky'},'threshold':.55,'provisional':True,'gate_passed':False,'evaluation':{'split':'validation'},'preprocessing_version':'83841398aab9','artifact':{'file':'text_model.joblib','sha256':'expected'}};(tmp_path/'text_model.joblib').write_bytes(b'bad')
 (tmp_path/'text_manifest.json').write_text(json.dumps(m));r.load(config(tmp_path))
 assert r.entries['text']['code']=='CHECKSUM_MISMATCH'
 m['class_encoding']={'0':'risky','1':'non_risky'}
 (tmp_path/'text_manifest.json').write_text(json.dumps(m));r.load(config(tmp_path))
 assert r.entries['text']['code']=='MANIFEST_INVALID'

def test_text_preprocessing_and_no_cache():
 assert features.clean_text('Halo  OTP: 123456')=='halo otp sensitive_credential'
 assert len(features.clean_text('a'*5000))==4000
 assert not hasattr(features.lexical,'cache_info')

def test_psl_mismatch_and_missing(tmp_path):
 import pytest
 with pytest.raises(ValueError,match='PSL_MISSING'):features.configure_psl('','','expected')
 library=tmp_path/'lib';data=tmp_path/'data';library.write_bytes(b'x');data.write_bytes(b'x')
 with pytest.raises(ValueError,match='PSL_MISMATCH'):features.configure_psl(str(library),str(data),'different')

def test_inference_failure_is_explicit():
 class Broken:
  def predict_proba(self,value):raise ValueError('never expose input')
 r=Registry();r.mode='candidate';r.entries['text']={'status':'ready','code':None,'model':Broken(),'manifest':{'threshold':.55}}
 signal=r.predict('text','private')
 assert signal['status']=='error' and signal['code']=='INFERENCE_FAILED' and signal['model_score'] is None

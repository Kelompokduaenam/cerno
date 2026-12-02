import json,hashlib
import pytest
from app.ai import release

def test_release_files_rejected_on_mutation(tmp_path,monkeypatch):
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    files={'freeze.json':b'freeze','cerno_features.py':b'features','public_suffix_list.dat':b'psl','text_model.joblib':b'model'}
    for name,value in files.items():(tmp_path/name).write_bytes(value)
    manifest={'provisional':False,'gate_passed':True,'evaluation':{'split':'test'},'freeze_sha256':sha(tmp_path/'freeze.json'),'threshold':.575}
    path=tmp_path/'text_manifest.json';path.write_text(json.dumps(manifest))
    catalog={'freeze_sha256':manifest['freeze_sha256'],'preprocessing_sha256':sha(tmp_path/'cerno_features.py'),'psl_sha1':hashlib.sha1(b'psl').hexdigest(),'models':{'text':{'manifest_sha256':sha(path),'threshold':.575,'artifact_sha256':sha(tmp_path/'text_model.joblib')}}}
    monkeypatch.setattr(release,'CATALOG',catalog)
    release.validate_final(tmp_path,'text')
    for name,code in [('freeze.json','FREEZE_MISMATCH'),('cerno_features.py','PREPROCESSING_MISMATCH'),('text_model.joblib','CHECKSUM_MISMATCH'),('public_suffix_list.dat','PSL_MISMATCH')]:
        original=(tmp_path/name).read_bytes();(tmp_path/name).write_bytes(b'bad')
        with pytest.raises(ValueError,match=code):release.validate_final(tmp_path,'text')
        (tmp_path/name).write_bytes(original)
    manifest['provisional']=True;path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='RELEASE_MISMATCH'):release.validate_final(tmp_path,'text')

def test_final_failure_only_affects_relevant_input(monkeypatch):
    from app.analysis.service import assess
    from app.ai.registry import registry
    from fastapi import HTTPException
    monkeypatch.setattr(registry,'mode','final')
    monkeypatch.setattr(registry,'metadata',lambda:[])
    monkeypatch.setattr(registry,'predict',lambda task,*a,**k:dict(task=task,status='completed' if task=='text' else 'unavailable',truncated=False))
    assert assess('Pengumuman kampus',None,None)['checks']['ai_text']=='completed'
    monkeypatch.setattr('app.community.service.community_signal',lambda *a,**k:dict(status='checked',accepted_count=0,score_contribution=0))
    with pytest.raises(HTTPException) as error:assess('', 'https://example.org/',None)
    assert error.value.status_code==503
    monkeypatch.setattr(registry,'mode','candidate')
    assert assess('', 'https://example.org/',None)['checks']['ai_url']=='unavailable'

def test_psl_system_library_name_is_not_rewritten(tmp_path,monkeypatch):
    pytest.importorskip('sklearn')
    from app.ai import features
    class Function:
        def __call__(self,*args):return 1
    class Library:
        psl_load_file=Function()
        psl_registrable_domain=Function()
    seen=[]
    monkeypatch.setattr(features.ctypes,'CDLL',lambda name:seen.append(name) or Library())
    monkeypatch.setattr(features.ctypes.util,'find_library',lambda name:'libpsl.so.5')
    for key in ['_psl','_context','PSL_SHA1']:monkeypatch.setattr(features,key,None)
    data=tmp_path/'psl.dat';data.write_bytes(b'fixture')
    features.configure_psl('',str(data),hashlib.sha1(b'fixture').hexdigest())
    assert seen==['libpsl.so.5']

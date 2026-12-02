"""Prepare reviewed local models without executing supplied Python modules."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys,tempfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'apps/api'))
from app.ai.release import CATALOG,validate_final
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['candidate','final'],default='candidate');p.add_argument('--source',type=Path);p.add_argument('--activate-local',action='store_true');a=p.parse_args()
source=a.source or (root/'.local/ai-finalization/run-review-v1/cerno_ml_output/final-review-v1/artifacts' if a.mode=='final' else root/'docs/CERNO_AI_Handover/integration_candidate/artifacts')
expected={'text':('030c65851195526c765e3ea1e4661847ae2914f7844e045b024282ebd7105fc7',.55),'url':('aa104c64f36dbb984eddf35ca9f1437dc395129ff1317602d7e8eea94c4e3a5f',.675)}
files=[]
for task in ['text','url']:
 m=json.loads((source/f'{task}_manifest.json').read_text())
 spec=CATALOG['models'][task] if a.mode=='final' else dict(artifact_sha256=expected[task][0],threshold=expected[task][1])
 if m['artifact']['file']!=f'{task}_model.joblib' or m['artifact']['sha256']!=spec['artifact_sha256'] or abs(m['threshold']-spec['threshold'])>1e-10 or hashlib.sha256((source/f'{task}_model.joblib').read_bytes()).hexdigest()!=spec['artifact_sha256']:
  raise SystemExit('Model checksum/threshold mismatch')
 files.extend([(source/f'{task}_manifest.json',f'{task}_manifest.json'),(source/f'{task}_model.joblib',f'{task}_model.joblib')])
local=root/'models/local';local.mkdir(parents=True,exist_ok=True)
if a.mode=='final':
 files.extend([(source/'cerno_features.py','cerno_features.py'),(source/'public_suffix_list.dat','public_suffix_list.dat'),(source.parent/'freeze.json','freeze.json')])
 stage=Path(tempfile.mkdtemp(prefix='staging-final-',dir=local))
 for original,name in files:shutil.copyfile(original,stage/name)
 for task in ['text','url']:validate_final(stage,task)
 dest=local/'final-75701caa'
 if dest.exists():
  if any(not (dest/name).exists() or (stage/name).read_bytes()!=(dest/name).read_bytes() for _,name in files):raise SystemExit('Existing final release differs; not overwritten')
  for _,name in files:(stage/name).unlink()
  stage.rmdir()
 else:stage.rename(dest)
else:
 dest=local
 for original,name in files:shutil.copyfile(original,dest/name)
if a.activate_local:
 env=root/'apps/api/.env'
 if not env.is_file():raise SystemExit('Prepare apps/api/.env first; model files prepared, configuration unchanged')
 updates={'AI_MODE':a.mode,'AI_MODEL_DIR':dest.as_posix()}
 if a.mode=='final':
  updates['AI_PSL_DATA']=(dest/'public_suffix_list.dat').as_posix()
  if sys.platform=='win32':updates['AI_PSL_LIBRARY']='C:/Program Files/Git/mingw64/bin/libpsl-5.dll'
 lines=env.read_text(encoding='utf-8').splitlines();lines=[line for line in lines if line.split('=',1)[0].strip() not in updates]
 env.write_text('\n'.join(lines+[f'{k}={v}' for k,v in updates.items()])+'\n',encoding='utf-8')
print('Prepared local '+a.mode+' models'+('; local configuration activated, restart API' if a.activate_local else '; activation remains opt-in'))

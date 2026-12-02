"""Copy trusted handover candidate bytes locally; never execute its scripts."""
from pathlib import Path
import argparse,hashlib,json,shutil
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=root/'docs/CERNO_AI_Handover/integration_candidate/artifacts');a=p.parse_args()
expected={'text':('030c65851195526c765e3ea1e4661847ae2914f7844e045b024282ebd7105fc7',.55),'url':('aa104c64f36dbb984eddf35ca9f1437dc395129ff1317602d7e8eea94c4e3a5f',.675)}
# Validate everything before writing destination files.
for task,(digest,threshold) in expected.items():
 m=json.loads((a.source/f'{task}_manifest.json').read_text())
 if m['artifact']['file']!=f'{task}_model.joblib' or m['artifact']['sha256']!=digest or abs(m['threshold']-threshold)>1e-10 or hashlib.sha256((a.source/f'{task}_model.joblib').read_bytes()).hexdigest()!=digest:
  raise SystemExit('Candidate checksum/threshold mismatch')
dest=root/'models/local';dest.mkdir(parents=True,exist_ok=True)
for task in expected:
 for filename in [f'{task}_manifest.json',f'{task}_model.joblib']:
  shutil.copyfile(a.source/filename,dest/filename)
print('Candidate models copied to ignored models/local; AI_MODE remains opt-in.')

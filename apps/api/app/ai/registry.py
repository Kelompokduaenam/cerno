"""Only approved local model files; no training, network or input caching."""
import hashlib
import json
import sys
import time
from pathlib import Path
from app.config import settings

ADAPTER_VERSION = 'final-adapter-v1'

class Registry:
    def __init__(self):
        self.entries = {}
        self.mode = 'disabled'

    def load(self, config=settings):
        self.mode = config.ai_mode
        self.entries = {}
        if self.mode == 'candidate' and config.production:
            raise RuntimeError('AI candidate mode is development only')
        if self.mode == 'disabled':
            return
        for task, labels in [('text', ['non_risky','risky']), ('url', ['benign','phishing'])]:
            entry = {'status':'unavailable','code':'MODEL_MISSING','manifest':None,'model':None}
            self.entries[task] = entry
            try:
                root = Path(config.ai_model_dir).resolve()
                manifest = json.loads((root / f'{task}_manifest.json').read_text(encoding='utf-8'))
                common = (manifest['schema_version'] == 1 and manifest['task'] == task+'_risk'
                          and manifest['labels'] == labels and manifest['positive_label'] == labels[1]
                          and manifest['class_encoding'] == {'0':labels[0],'1':labels[1]}
                          and 0 < manifest['threshold'] < 1)
                if not common:
                    raise ValueError('MANIFEST_INVALID')
                if self.mode == 'final':
                    from .release import validate_final
                    validate_final(root, task)
                elif (not manifest['provisional'] or manifest['gate_passed']
                      or manifest['evaluation']['split'] != 'validation'
                      or manifest['preprocessing_version'] != '83841398aab9'):
                    raise ValueError('MANIFEST_INVALID')
                entry['manifest'] = manifest
                filename = manifest['artifact']['file']
                if filename != f'{task}_model.joblib':
                    raise ValueError('MANIFEST_INVALID')
                artifact = root / filename
                if hashlib.sha256(artifact.read_bytes()).hexdigest() != manifest['artifact']['sha256']:
                    raise ValueError('CHECKSUM_MISMATCH')
                import numpy, sklearn, joblib
                actual = {'numpy':numpy.__version__,'scikit-learn':sklearn.__version__,'joblib':joblib.__version__}
                if any(manifest['runtime']['libraries'].get(k) != v for k,v in actual.items()):
                    raise ValueError('RUNTIME_MISMATCH')
                from . import features
                # Pickle references this original module name; never import from handover.
                sys.modules['cerno_features'] = features
                if task == 'url':
                    if manifest['features'] != features.FEATURE_NAMES:
                        raise ValueError('FEATURES_MISMATCH')
                    features.configure_psl(config.ai_psl_library, config.ai_psl_data or str(root/'public_suffix_list.dat'), manifest['public_suffix_list_sha1'])
                model = joblib.load(artifact)
                if list(model.classes_) != [0,1]:
                    raise ValueError('CLASSES_MISMATCH')
                entry.update(status='ready',code=None,model=model)
            except ValueError as error:
                code = str(error)
                entry['code'] = code if code in {'MANIFEST_INVALID','CHECKSUM_MISMATCH','RUNTIME_MISMATCH','FEATURES_MISMATCH','PSL_MISSING','PSL_MISMATCH','PSL_INVALID','CLASSES_MISMATCH','RELEASE_MISMATCH','FREEZE_MISMATCH','PREPROCESSING_MISMATCH'} else 'MODEL_INVALID'
            except ImportError:
                entry['code'] = 'DEPENDENCY_MISSING'
            except FileNotFoundError:
                entry['code'] = 'MODEL_MISSING'
            except Exception:
                entry['code'] = 'MODEL_LOAD_FAILED'

    def metadata(self):
        items = []
        for task, entry in self.entries.items():
            m = entry['manifest'] or {}
            final = self.mode == 'final'
            items.append(dict(name='CERNO '+task+(' final' if final else ' candidate'),
                version=m.get('model_version'), kind='trained_final' if final else 'trained_candidate',
                runtime_status=entry['status'], code=entry['code'],
                evaluation_status='test_gate_passed' if final and entry['status']=='ready' else 'final_unavailable' if final else 'validation_candidate',
                evaluation_split=m.get('evaluation',{}).get('split'),
                evaluation_sample_count=m.get('evaluation',{}).get('sample_count'),
                evaluation_metrics=m.get('evaluation',{}).get('metrics'),threshold=m.get('threshold'),
                provisional=m.get('provisional'),gate_passed=m.get('gate_passed'),
                score_calibrated=False, contributes_to_risk_score=self.mode=='final' and settings.risk_policy=='hybrid-v1', adapter_version=ADAPTER_VERSION))
        return items

    def predict(self,task,value,url_index=None):
        e = self.entries.get(task,{}); m = e.get('manifest') or {}
        result = dict(task=task,status='unavailable',code=e.get('code','AI_DISABLED'),model_score=None,
                      label=None,threshold=m.get('threshold'),calibrated=False,model_version=m.get('model_version'),
                      dataset_version=m.get('dataset_version'),preprocessing_version=m.get('preprocessing_version'),
                      adapter_version=ADAPTER_VERSION,duration_ms=0,truncated=False)
        if url_index is not None:
            result['url_index'] = url_index
        if e.get('status') != 'ready':
            return result
        start = time.perf_counter()
        try:
            from .features import normalized_text
            import math
            if task == 'text':
                result['truncated'] = len(normalized_text(value)) > 4000
            scores = e['model'].predict_proba([value])
            if scores.shape != (1,2):
                raise ValueError()
            score = float(scores[0,1])
            if not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError()
            result.update(status='completed',code=None,model_score=score,label=m['labels'][int(score >= m['threshold'])])
        except Exception:
            result.update(status='error',code='INFERENCE_FAILED')
        result['duration_ms'] = round((time.perf_counter()-start)*1000,3)
        return result

registry = Registry()

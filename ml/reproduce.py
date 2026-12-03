"""Explicit, offline fixed-recipe training/evaluation. Never run by imports or CI.

Uses the curated frozen split files, not new/randomly generated holdouts.
Artifacts are NEW experimental outputs, never replacements for reviewed-v1.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from ml.common import CATALOG, ROOT, digest, private_output, runtime_features, verify, write_json


def read_split(path, task, split):
    import pandas as pd
    # Pin the exact post-adjudication split, not raw labels or an older handover.
    manifest = json.loads((ROOT/'models/releases/reviewed-v1'/f'{task}_manifest.public.json').read_text())
    if digest(path) != manifest['dataset']['split_sha256']:
        raise ValueError('Curated split checksum mismatch')
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    required = {'sample_id', 'label', 'group', 'split', 'x'}
    if not required <= set(frame.columns) or not frame.sample_id.is_unique:
        raise ValueError('Invalid curated split schema')
    if not set(frame.split) <= {'train', 'validation', 'test'} or frame.groupby('group').split.nunique().max() != 1:
        raise ValueError('Invalid group separation')
    if not set(frame.label) <= set(manifest['labels']):
        raise ValueError('Unexpected labels')
    selected = frame.loc[frame.split == split].copy()
    if selected.label.nunique() != 2:
        raise ValueError('Both classes required')
    return selected


def make_pipeline(task, config, features):
    from sklearn.pipeline import Pipeline, FeatureUnion
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    classifier = LogisticRegression(C=config['C'], class_weight=config['class_weight'], max_iter=2000, random_state=42)
    if task == 'url':
        return Pipeline([('features', features.URLFeatures()), ('scale', StandardScaler()), ('clf', classifier)])
    grams = config['ngram']
    union = FeatureUnion([
        ('word', TfidfVectorizer(preprocessor=features.clean_text, ngram_range=tuple(grams[0]), sublinear_tf=True, min_df=1)),
        ('char', TfidfVectorizer(preprocessor=features.clean_text, analyzer='char', ngram_range=tuple(grams[1]), sublinear_tf=True, min_df=1)),
    ])
    return Pipeline([('features', union), ('clf', classifier)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare', 'train', 'evaluate'])
    parser.add_argument('--task', choices=['text', 'url'], required=True)
    parser.add_argument('--splits', required=True, help='Private curated split CSV, exact frozen hash required')
    parser.add_argument('--source-release', required=True, help='Trusted frozen seven-file directory')
    parser.add_argument('--output', required=True)
    parser.add_argument('--split', choices=['validation', 'test'], default='validation')
    parser.add_argument('--allow-test-evaluation', action='store_true')
    parser.add_argument('--model', help='Own locally trained model or trusted frozen model')
    parser.add_argument('--model-sha256')
    parser.add_argument('--trust-local-artifact', action='store_true')
    parser.add_argument('--psl-library', default='')
    args = parser.parse_args()
    os.umask(0o077)
    if args.command == 'evaluate' and args.split == 'test' and not args.allow_test_evaluation:
        parser.error('Test already opened historically. Explicit new authorization is required, never tune from test.')
    source = Path(args.source_release).resolve()
    verify(source)
    manifest = json.loads((source/f'{args.task}_manifest.json').read_text(encoding='utf8'))
    # Read input only after all explicit command gates have passed.
    split = 'train' if args.command in ('prepare', 'train') else args.split
    if args.command == 'evaluate' and (not args.model or not args.model_sha256 or not args.trust_local_artifact):
        parser.error('Explicit trusted model path and expected SHA-256 required')
    frame = read_split(args.splits, args.task, split)
    output = private_output(args.output)
    provenance = dict(task=args.task, split=split, split_file_sha256=digest(args.splits),
                      source_freeze_sha256=CATALOG['freeze_sha256'], new_experiment=True)
    if args.command == 'prepare':
        # No resplit or raw data export: verify curated input and save aggregate receipt.
        write_json(output/'preparation.json', {**provenance, 'rows': len(frame), 'class_counts': frame.label.value_counts().to_dict()})
        print('Curated split identity/schema checked. No training or scoring.')
        return
    features = runtime_features()
    if args.task == 'url':
        features.configure_psl(args.psl_library, str(source/'public_suffix_list.dat'), CATALOG['psl_sha1'])
    import joblib
    positive = manifest['positive_label']
    y = frame.label.eq(positive).astype(int)
    if args.command == 'train':
        model = make_pipeline(args.task, manifest['hyperparameters'], features)
        model.fit(frame.x, y)
        destination = output/f'{args.task}_model.joblib'
        joblib.dump(model, destination)
        selected = {key: manifest['hyperparameters'][key] for key in ('C', 'class_weight', 'ngram')}
        selected.update(max_iter=2000, random_state=42)
        write_json(output/'training.json', {**provenance, 'model_sha256': digest(destination),
            'threshold': manifest['threshold'], 'parameters': selected,
            'note': 'Fixed historical recipe. No tuning, validation or test prediction. Not a released model.'})
        print('New private experiment written. Frozen production artifacts unchanged.')
    else:
        if not args.model or not args.model_sha256 or not args.trust_local_artifact or digest(args.model) != args.model_sha256:
            raise ValueError('Explicit trusted artifact path and matching SHA-256 required before deserialization')
        model = joblib.load(args.model)
        from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix, average_precision_score
        scores = model.predict_proba(frame.x)[:, 1]
        predictions = scores >= manifest['threshold']
        metrics = dict(precision=float(precision_score(y, predictions, zero_division=0)),
            recall=float(recall_score(y, predictions, zero_division=0)),
            macro_f1=float(f1_score(y, predictions, average='macro', zero_division=0)),
            average_precision=float(average_precision_score(y, scores)), confusion_matrix=confusion_matrix(y, predictions).tolist())
        write_json(output/'evaluation.json', {**provenance, 'model_sha256': args.model_sha256,
                   'threshold': manifest['threshold'], 'metrics': metrics})
        print('Aggregate private evaluation written. No per-row outputs or threshold selection.')


if __name__ == '__main__': main()

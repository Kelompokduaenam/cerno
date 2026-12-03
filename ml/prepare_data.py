"""Curate private raw inputs using approved labels and historical groups. No resplit."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from ml.common import digest, private_output, runtime_features, verify, write_json


def read_csv(path):
    import pandas as pd
    for encoding in ('utf-8-sig', 'cp1252', 'latin1'):
        try:
            frame = pd.read_csv(path, encoding=encoding, sep=None, engine='python')
            frame.columns = frame.columns.astype(str).str.strip().str.lower()
            return frame
        except UnicodeDecodeError:
            continue
    raise ValueError('Unsupported CSV encoding')


def column(frame, choices):
    return next(name for name in choices if name in frame.columns)


def clean(frame):
    conflicts = frame.groupby('x').label.nunique()
    frame = frame.loc[~frame.x.isin(conflicts[conflicts > 1].index)]
    return frame.drop_duplicates('x').reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source-release', 'text-raw', 'url-raw', 'review', 'original-text-splits',
                 'original-url-splits', 'original-text-splits-sha256', 'original-url-splits-sha256', 'output'):
        parser.add_argument('--'+name, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    source = Path(args.source_release)
    verify(source)
    freeze = json.loads((source/'freeze.json').read_text())
    for task in ('text', 'url'):
        if digest(getattr(args,task+'_raw')) != freeze['raw_sha256'][task]:
            raise ValueError('Raw input identity mismatch')
        if digest(getattr(args,'original_'+task+'_splits')) != getattr(args,'original_'+task+'_splits_sha256'):
            raise ValueError('Historical split identity mismatch')
    if digest(args.review) != freeze['review_sha256']:
        raise ValueError('Adjudicated review mismatch')
    output = private_output(args.output)
    import pandas as pd
    cf = runtime_features()
    text_raw, url_raw = read_csv(args.text_raw), read_csv(args.url_raw)
    def labels(series): return series.astype(str).str.strip().str.lower().str.replace(r'\.0$','',regex=True)
    mapping = {'0':'normal','1':'fraud','2':'promo','normal':'normal','fraud':'fraud','promo':'promo',
        'penipuan':'fraud','promosi':'promo','sms normal':'normal','sms fraud':'fraud','sms promo':'promo',
        'ham':'normal','normal sms':'normal','sms penipuan':'fraud','sms promosi':'promo'}
    text = pd.DataFrame({'raw': text_raw[column(text_raw,['teks','text','sms','message','pesan','v2'])],
        'source_label': labels(text_raw[column(text_raw,['label','kategori','class','target','v1'])]).map(mapping)}).dropna().copy()
    text['x'] = text.raw.map(cf.clean_text)
    text = text.loc[text.x.str.len() > 0].copy()
    text['sample_id'] = [hashlib.sha256(f'{i}|{s}'.encode()).hexdigest()[:20] for i,s in zip(text.index,text.x)]
    review = pd.read_csv(args.review,dtype=str).fillna('')
    if not review.sample_id.is_unique: raise ValueError('Duplicate review IDs')
    text = text.merge(review[['sample_id','final_label']], on='sample_id', how='left', validate='1:1')
    if not text.final_label.isin(['risky','non_risky','exclude']).all(): raise ValueError('Incomplete reviewed labels')
    text['label'] = text.final_label
    text = clean(text.loc[text.label != 'exclude'].copy())
    url = pd.DataFrame({'raw': url_raw[column(url_raw,['url','raw_url','link'])],
        'label': labels(url_raw[column(url_raw,['label','class','target','status'])]).map({'0':'benign','1':'phishing','benign':'benign','legitimate':'benign','phishing':'phishing'})}).dropna()
    def canonical(value):
        try: return cf.canonical_url(value)
        except (ValueError,UnicodeError): return None
    url['x'] = url.raw.map(canonical)
    url = url.dropna(subset=['x']).copy()
    url['sample_id'] = [hashlib.sha256(f'{i}|{s}'.encode()).hexdigest()[:20] for i,s in zip(url.index,url.x)]
    url = clean(url)
    for task, frame in (('text',text),('url',url)):
        old = pd.read_csv(getattr(args,'original_'+task+'_splits'),dtype={'x':str,'group':str,'split':str},keep_default_na=False)
        merged = frame.merge(old[['x','group','split']],on='x',how='left',validate='1:1')
        if merged.split.isna().any() or merged.groupby('group').split.nunique().max() != 1:
            raise ValueError('Inputs differ from historical holdout, refusing automatic resplit')
        path = output/f'{task}_splits.csv'
        merged[['sample_id','label','group','split','x']].to_csv(path,index=False)
        if digest(path) != freeze['split_sha256'][task]:
            raise ValueError('Curated split differs from frozen bytes. Private output retained, do not train.')
    write_json(output/'receipt.json', {'source_freeze_sha256': digest(source/'freeze.json'),
        'status':'matched_frozen_curated_splits', 'training_performed':False, 'evaluation_performed':False})
    print('Private curated splits match freeze. No new split, training or scoring.')


if __name__ == '__main__': main()

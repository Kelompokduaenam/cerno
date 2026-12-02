
import re, math, unicodedata, ipaddress
from collections import Counter
from urllib.parse import urlsplit
import numpy as np
import ctypes, ctypes.util
from sklearn.base import BaseEstimator, TransformerMixin
_psl = None
_context = None
PSL_SHA1 = None

def configure_psl(library, data, expected):
    import os, hashlib
    from pathlib import Path
    global _psl, _context, PSL_SHA1
    library = library or ctypes.util.find_library("psl")
    if not library or not data or not Path(data).is_file():
        raise ValueError("PSL_MISSING")
    if hashlib.sha1(Path(data).read_bytes()).hexdigest() != expected:
        raise ValueError("PSL_MISMATCH")
    dll_directory = os.add_dll_directory(str(Path(library).resolve().parent)) if os.name == 'nt' else None
    try:
        lib = ctypes.CDLL(str(Path(library).resolve()) if Path(library).is_file() else library)
        lib.psl_load_file.argtypes = [ctypes.c_char_p]
        lib.psl_load_file.restype = ctypes.c_void_p
        context = lib.psl_load_file(str(Path(data).resolve()).encode())
        if not context:
            raise ValueError("PSL_INVALID")
        lib.psl_registrable_domain.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        lib.psl_registrable_domain.restype = ctypes.c_char_p
        _psl, _context, PSL_SHA1 = lib, context, expected
    finally:
        if dll_directory:
            dll_directory.close()

def registered(h):
    if _psl is None:
        raise ValueError("PSL_MISSING")
    v = _psl.psl_registrable_domain(_context, h.encode('ascii'))
    return v.decode('ascii') if v else h
FEATURE_NAMES = ['length','host_length','path_length','query_length','dot_count','subdomains','digit_ratio','hyphen_count','at_count','percent_count','slash_count','query_pairs','https','ip_host','punycode','keyword_host','entropy']
def normalized_text(text):
    s = unicodedata.normalize('NFKC',str(text))
    s = re.sub(r'https?://[^\s<>\'\"]+|www\.[^\s<>\'\"]+', ' URL_REDACTED ', s, flags=re.I)
    s = re.sub(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b',' EMAIL_REDACTED ',s)
    s = re.sub(r'(?<!\w)(?:\+?62|0)[\d\s-]{8,15}\d(?!\w)',' PHONE_REDACTED ',s)
    s = re.sub(r'(?i)\b(otp|pin|password|kata sandi)\s*[:=]?\s*\d{4,8}\b',r'\1 SENSITIVE_CREDENTIAL ',s)
    s = re.sub(r'\b\d{6,}\b',' NUMBER_REDACTED ',s)
    return ' '.join(s.lower().split())

def clean_text(text):
    return normalized_text(text)[:4000]
def template(text):
    return ' '.join(re.sub(r'[^\w]+',' ',re.sub(r'\d+',' NUM ',clean_text(text))).split())
def parsed_url(raw):
    p = urlsplit(str(raw).strip().rstrip('.,;!?)'))
    if p.scheme.lower() not in ('http','https') or not p.hostname or p.username or p.password:
        raise ValueError('invalid http(s) URL')
    h = p.hostname.encode('idna').decode('ascii').lower().rstrip('.')
    if not h or len(h)>253 or any(c.isspace() for c in h): raise ValueError('invalid host')
    port = p.port
    return p,h,port
def canonical_url(raw):
    p,h,port=parsed_url(raw)
    authority = f'[{h}]' if ':' in h else h
    if port and (p.scheme.lower(),port) not in [('http',80),('https',443)]: authority += f':{port}'
    return p.scheme.lower()+'://'+authority+(p.path or '/')+('?' + p.query if p.query else '')
def domain_group(raw):
    _,h,_=parsed_url(raw)
    try: return str(ipaddress.ip_address(h))
    except ValueError: pass
    return registered(h)
def lexical(raw):
    s=canonical_url(raw); p,h,_=parsed_url(s); reg=registered(h)
    try: ipaddress.ip_address(h); ip=1
    except ValueError: ip=0
    entropy=-sum((v/len(s))*math.log2(v/len(s)) for v in Counter(s).values())
    return [len(s),len(h),len(p.path),len(p.query),h.count('.'),max(0,h.count('.')-reg.count('.')),
            sum(c.isdigit() for c in s)/len(s),s.count('-'),s.count('@'),s.count('%'),s.count('/'),
            len(p.query.split('&')) if p.query else 0,int(p.scheme=='https'),ip,int('xn--' in h),
            int(bool(re.search(r'login|verify|secure|validasi|hadiah',h,re.I))),entropy]
class URLFeatures(BaseEstimator,TransformerMixin):
    def fit(self,X,y=None): return self
    def transform(self,X): return np.asarray([lexical(s) for s in X],dtype=float)
RULES=[(r'\b(otp|pin|password|kata sandi|kode verifikasi)\b',40),(r'\b(segera|dalam \d+ menit|hari ini juga|terakhir|akan diblokir|terblokir)\b',25),(r'\b(admin|bank|kurir|pajak|polisi|dukungan resmi)\b',10),(r'\b(transfer|bayar|rekening|biaya admin)\b',15)]
def text_rule(s): return sum(w for p,w in RULES if re.search(p,str(s),re.I))/90
def url_rule(s):
    _,h,_=parsed_url(s)
    return sum([h.startswith('xn--') or '.xn--' in h,h.count('.')>=3,bool(re.search(r'login|verify|secure|validasi|hadiah',h,re.I))])/3

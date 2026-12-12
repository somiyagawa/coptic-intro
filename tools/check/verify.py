# -*- coding: utf-8 -*-
"""tools/add2.py などに書いた例文 s('…') / b('…') を、コーパスの本文の中で探す。

    python3 tools/check/verify.py [ファイル…]        既定は tools/add2.py、tools/ang.py、tools/add3.py

補助記号・ハイフン・｜・⸗・† を外し、ⲑ を ⲧϩ にそろえて比べる。9文字より短いものは引用とみなさない。
  REF?       本文には在るが、すぐ後ろに書いた章節では見つからない（別の箇所の引用、または章節の誤り）
  not found  どの索引にも無い（綴りを直して引いた箇所、作例、文法書の形。理由を確かめて記録に残す）
"""
import re, sys, os, pickle, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.environ.get('COPTIC_CORPORA') or os.path.expanduser('~/.cache/coptic-intro')
files = sys.argv[1:] or [os.path.join(HERE, '..', f) for f in ('add2.py', 'ang.py', 'add3.py')]
def norm(x):
    x = unicodedata.normalize('NFD', x)
    x = ''.join(c for c in x if not unicodedata.combining(c))
    return re.sub(r'[\s\-|⸗.,·:;⳿\'’`†…]+', '', x).lower().replace('ⲑ', 'ⲧϩ')
def load(n):
    # 正規化した本文と原綴りの本文をつないで比べる（どちらかに在ればよい。原綴りは新約の二つの索引にだけある）
    return [(r[0], r[1], r[2], norm(' '.join(g for g, _ in r[3])) + ' ' + norm(r[5] if len(r) > 5 and r[5] else '')) for r in pickle.load(open(os.path.join(DIR, n + '.pkl'), 'rb'))]
dial = {'snt': 's', 'sot': 's', 'allS': 's', 'bnt': 'b'}
corp = {n: load(n) for n in dial}
tot = 0; miss = []
for f in files:
    src = open(f, encoding='utf-8').read()
    for m in re.finditer(r"\b([sb])\('([^']*)'\)", src):
        d, ex = m.group(1), m.group(2); k = norm(ex)
        if len(k) < 9: continue
        tot += 1
        refs = ['%s %s:%s' % (bk, ch, vs) for n in corp if dial[n] == d for bk, ch, vs, t in corp[n] if k in t]
        tail = src[m.end():m.end() + 260].replace('\n', ' ')
        c = re.search(r'(\d+):(\d+)', tail); c = c.group(0) if c else None
        if not refs: miss.append((d, ex, c, tail[:90]))
        elif c and not any(r.endswith(' ' + c) for r in refs):
            print('REF? %s %s | 書いた章節 %s | 在った箇所 %s (%d)' % (d, ex, c, refs[:3], len(refs)))
print('--- not found')
for d, ex, c, tail in miss: print(d, ex, '| 書いた章節', c, '|', tail)
print('調べた例文', tot, ' 見つからないもの', len(miss))

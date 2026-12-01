# -*- coding: utf-8 -*-
"""コーパスを引く道具（tools/check/corpora.sh で索引を作ってから使う）。

    python3 tools/check/cq.py verse snt Matthew 5 16        その節の本文（R）と、語を形態素に切った形（S）
    python3 tools/check/cq.py find snt 'ⲉⲧⲃⲉϫⲉ' [件数]      正規表現に合う節を数えて、はじめの数件を出す
    python3 tools/check/cq.py books snt                      書名の一覧（書名の綴りは索引ごとに違う）

索引は snt（サイード新約）、bnt（ボハイラ新約）、sot（サイード旧約）、allS（そのほかの文書）。
章は整数、節は文字列。コーパスの形態素の切り方には誤りがあるので、数えるときは本文（R）に正規表現をかける。
"""
import sys, re, os, pickle
DIR = os.environ.get('COPTIC_CORPORA') or os.path.expanduser('~/.cache/coptic-intro')
_c = {}
def D(n):
    if n not in _c: _c[n] = pickle.load(open(os.path.join(DIR, n + '.pkl'), 'rb'))
    return _c[n]
def seg(r, w=2000):
    out = []
    for g, toks in r[3]:
        if toks and toks[0][1] == 'PUNCT': continue
        out.append('-'.join(n for n, p, l in toks) if toks else g)
    return ' '.join(out)[:w]
def txt(r): return ' '.join(g for g, _ in r[3])
def verse(n, book, ch, vs):
    for r in D(n):
        if r[0] == book and str(r[1]) == str(ch) and str(r[2]) == str(vs): return r
def find(n, pat, maxn=5, w=260, books=None):
    rx = re.compile(pat); hits = [r for r in D(n) if (not books or r[0] in books) and rx.search(txt(r))]
    for r in hits[:maxn]: print('   %s %s:%s  %s' % (r[0], r[1], r[2], seg(r)[:w]))
    print(' [%s] /%s/ %d 節' % (n, pat, len(hits)))
    return hits
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['verse']:
        r = verse(a[1], a[2], a[3], a[4])
        if r is None: print('見つかりません'); sys.exit(1)
        print('R:', txt(r)); print('S:', seg(r))
        if r[4]: print('T:', r[4])
    elif a[:1] == ['find']: find(a[1], a[2], int(a[3]) if len(a) > 3 else 5)
    elif a[:1] == ['books']:
        seen = []
        for r in D(a[1]):
            if r[0] not in seen: seen.append(r[0])
        print(len(seen), ' '.join(seen[:120]))
    else: print(__doc__)

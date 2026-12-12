# -*- coding: utf-8 -*-
"""コーパスを引く道具（tools/check/corpora.sh で索引を作ってから使う）。

    python3 tools/check/cq.py verse snt Matthew 5 16        その節の原綴りの本文（O）、正規化した本文（R）、語を形態素に切った形（S）
    python3 tools/check/cq.py find snt 'ⲉⲧⲃⲉϫⲉ' [件数]      正規化した本文で、正規表現に合う節を数えて、はじめの数件を出す
    python3 tools/check/cq.py ofind bnt 'ⲉⲣⲏⲟⲩ' [件数]      原綴りの本文で、同じことをする（新約の二つの索引だけ）
    python3 tools/check/cq.py books snt                      書名の一覧（書名の綴りは索引ごとに違う）

索引は snt（サイード新約）、bnt（ボハイラ新約）、sot（サイード旧約）、allS（そのほかの文書）。
章は整数、節は文字列。コーパスの形態素の切り方には誤りがあるので、数えるときは本文に正規表現をかける。

【大事】R と S は、機械が作った正規化の層である。綴りを標準の形に直してあり、とくにボハイラ方言では本文と違う形になることがある
（ⲛⲟⲩⲉⲣⲏⲟⲩ → ⲛⲟⲩⲉⲣⲏⲩ、ⲛⲑⲛⲁⲩ → ⲛⲧⲛⲁⲩ、ⲙⲡⲁⲧⲉϥⲓ → ⲙⲡⲁⲧϥⲓ、ϧⲉⲛⲑⲙⲏϯ → ϧⲉⲛⲧⲙⲏϯ、ⲇⲉⲙⲱⲛ → ⲇⲁⲓⲙⲱⲛ。2026-12-13 に確かめた）。
語形・綴り・「新約聖書に例がない」の判断は、かならず原綴りの本文（O、ofind）で行う。ボハイラ方言の語形を数えるときは ofind を使う。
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
def otxt(r): return r[5] if len(r) > 5 and r[5] else txt(r)       # 原綴りの本文（索引に無ければ正規化した本文）
def verse(n, book, ch, vs):
    for r in D(n):
        if r[0] == book and str(r[1]) == str(ch) and str(r[2]) == str(vs): return r
def find(n, pat, maxn=5, w=260, books=None, orig=False):
    rx = re.compile(pat); f = otxt if orig else txt
    hits = [r for r in D(n) if (not books or r[0] in books) and rx.search(f(r))]
    for r in hits[:maxn]: print('   %s %s:%s  %s' % (r[0], r[1], r[2], (otxt(r) if orig else seg(r))[:w]))
    print(' [%s%s] /%s/ %d 節' % (n, '・原綴り' if orig else '', pat, len(hits)))
    return hits
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['verse']:
        r = verse(a[1], a[2], a[3], a[4])
        if r is None: print('見つかりません'); sys.exit(1)
        if len(r) > 5 and r[5]: print('O:', r[5])
        print('R:', txt(r)); print('S:', seg(r))
        if r[4]: print('T:', r[4])
    elif a[:1] == ['find']: find(a[1], a[2], int(a[3]) if len(a) > 3 else 5)
    elif a[:1] == ['ofind']: find(a[1], a[2], int(a[3]) if len(a) > 3 else 5, orig=True)
    elif a[:1] == ['books']:
        seen = []
        for r in D(a[1]):
            if r[0] not in seen: seen.append(r[0])
        print(len(seen), ' '.join(seen[:120]))
    else: print(__doc__)

# -*- coding: utf-8 -*-
"""冠詞と名詞の間・前置詞の後にハイフンを入れる表（tools/hyph_table.py）の下書きを作る（2026-12-16、7A-26）。
    python3 tools/check/mkhyph.py > 下書き        コーパスの形態素の切り方（正規化の層）で、ページのグロスの無い語を切ってみる。
切り方は機械の案なので、かならず目で確かめてから tools/hyph_table.py に入れる（コーパスの切り方には誤りがある）。"""
import re, sys, os, pickle, collections, unicodedata
DIR = os.path.expanduser('~/.cache/coptic-intro')
DET = {'ART', 'PPOS', 'PDEM'}
NOSUF = {'PPERO', 'PPERS', 'PPERI', 'PUNCT'}
def bare(w): return ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c) and c not in '⸗†')
def analyses(idx):
    A = collections.defaultdict(collections.Counter)
    for n in idx:
        for r in pickle.load(open(os.path.join(DIR, n + '.pkl'), 'rb')):
            for g, toks in r[3]:
                toks = [x for x in toks if x[1] != 'PUNCT']
                for i in range(len(toks)):
                    for j in range(i + 1, min(len(toks), i + 5) + 1):
                        A[''.join(x[0] for x in toks[i:j])][tuple((x[0], x[1].split('_')[0]) for x in toks[i:j])] += 1
    return A
def cut(rw, an):
    """an: ((form, pos), …)。ハイフンを入れる位置（もとの字の数）を返す"""
    pos = []; k = 0
    for (f, p), (f2, p2) in zip(an, an[1:]):
        k += len(f)
        if p in DET or (p == 'PREP' and p2 not in NOSUF): pos.append(k)
    return pos
def apply(rw, pos):
    out = ''; n = 0
    for ch in unicodedata.normalize('NFC', rw):
        base = [c for c in unicodedata.normalize('NFD', ch) if not unicodedata.combining(c) and c not in '⸗†']
        if base and n in pos: out += '-'
        out += ch; n += len(base)
    return out
UNIT = re.compile(r'<span class="rb"><span class="rt" aria-hidden="true"><span class="rl">[^<]*</span><span class="rk">((?:[^<]|<i class="kc">|</i>|<b class="ac">|</b>)*)</span></span><span class="rw">([^<]+)</span></span>')
NOUN = {'N', 'NPROP', 'NUM'}
ONE = {'ⲛⲟⲩⲱⲧ', 'ⲛϩⲟⲩⲟ', 'ⲛϣⲟⲣⲡ', 'ⲉⲡⲉⲥⲏⲧ', 'ⲙⲫⲣⲏϯ', 'ⲙⲡⲉⲙⲑⲟ', 'ⲙⲡⲉⲥⲏⲧ', 'ⲙⲙⲁⲩ', 'ⲉⲃⲟⲗ', 'ⲉϩⲟⲩⲛ', 'ⲉϩⲣⲁⲓ', 'ⲉϧⲟⲩⲛ', 'ⲉϩⲣⲏⲓ', 'ⲛⲑⲉ', 'ⲛⲧⲉⲩⲛⲟⲩ', 'ⲛⲧⲉⲓϩⲉ', 'ⲙⲡⲁⲓⲣⲏϯ'}
def good(an):
    if len(an) < 2 or an[-1][1] not in NOUN | {'V', 'VSTAT'}: return False
    pre = [p for _, p in an[:-1]]
    if any(p not in DET | {'PREP'} for p in pre): return False
    if an[-1][1] in ('V', 'VSTAT') and pre[-1] not in DET: return False
    return True
if __name__ == '__main__':
    AA = {'s': analyses(['snt', 'sot']), 'b': analyses(['bnt'])}
    for d, f in (('s', 'sahidic.html'), ('b', 'bohairic.html')):
        t = open(f, encoding='utf-8').read(); h = t[:t.find('<script id="data"')]
        c = collections.Counter(); kn = {}
        for rk, rw in UNIT.findall(h):
            if re.search('[︤-︦]', rw) or '-' in rw: continue
            c[rw] += 1; kn[rw] = re.sub('<[^>]+>', '', rk)
        ok = []; doubt = []; miss = []
        for rw, n in sorted(c.items(), key=lambda x: -x[1]):
            b = bare(rw); naka = kn[rw].count('・')
            if b in ONE: continue
            dd = 'b' if '̀' in unicodedata.normalize('NFD', rw) else 's' if '̄' in unicodedata.normalize('NFD', rw) else d
            A = AA[dd] if b in AA[dd] else AA['sb'.replace(dd, '')]
            if b not in A:
                if naka: miss.append('%s(%s)' % (rw, kn[rw]))
                continue
            (an, m), = A[b].most_common(1); tot = sum(A[b].values())
            if not good(an):
                if naka: miss.append('%s(%s)[%s]' % (rw, kn[rw], '/'.join(x[0] + ':' + x[1] for x in an)))
                continue
            new = apply(rw, cut(rw, an))
            (ok if m * 10 >= tot * 9 or len(cut(rw, an)) == naka else doubt).append('%s→%s' % (rw, new) + ('' if m * 10 >= tot * 9 else '?%d/%d' % (m, tot)))
        print(d, 'OK', len(ok), sum(c[x.split('→')[0]] for x in ok)); print(' '.join(ok))
        print(d, 'DOUBT', len(doubt)); print(' '.join(doubt))
        print(d, 'MISS', len(miss)); print(' '.join(miss))

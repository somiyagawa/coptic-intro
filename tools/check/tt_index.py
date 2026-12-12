# -*- coding: utf-8 -*-
"""Coptic SCRIPTORIUM の TT 形式（sahidica.nt / bohairic.nt）を節ごとの語の並びにする。

一つの節は (書名, 章, 節, [(正規化した語のまとまり, [(norm, pos, lemma), …]), …], 英訳, 原綴りの本文)。
最後の「原綴りの本文」は orig_group を空白でつないだもの（2026-12-13 に足した）。正規化の層（norm_group）は機械が作ったもので、
とくにボハイラ方言では本文と違う形になることがある（ⲛⲟⲩⲉⲣⲏⲟⲩ → ⲛⲟⲩⲉⲣⲏⲩ、ⲛⲑⲛⲁⲩ → ⲛⲧⲛⲁⲩ、ⲙⲡⲁⲧⲉϥⲓ → ⲙⲡⲁⲧϥⲓ、ϧⲉⲛⲑⲙⲏϯ → ϧⲉⲛⲧⲙⲏϯ、
ⲇⲉⲙⲱⲛ → ⲇⲁⲓⲙⲱⲛ）。語形や綴りを確かめるときは、原綴りの本文を見ること。
一つのファイルに二つの章が入っていることがある（サイード方言のヨハネ 7 章のファイルは、7:1–52 の後に 8:12–59 が続く）。
節の番号が小さくなったら、次の章に入ったものとして章の番号を一つ進める。
"""
import re, glob, os, pickle, sys
def load(d):
    out = []   # (book, chap, verse, [ (group, [(norm,pos,lemma), ...]) ... ], translation, orig)
    for f in sorted(glob.glob(os.path.join(d, '*.tt'))):
        b = os.path.basename(f)[:-3]; m = re.match(r'\d+_(.*)_(\d+)$', b)
        book, chap = (m.group(1), int(m.group(2))) if m else (b, 0)
        verse = None; groups = []; orig = []; cur = None; tr = ''; last = 0
        for line in open(f, encoding='utf-8'):
            line = line.rstrip('\n')
            m = re.match(r'<verse_n verse_n="([^"]*)"(?: translation="([^"]*)")?', line)
            if m:
                if verse is not None: out.append((book, chap, verse, groups, tr, ' '.join(orig)))
                verse = m.group(1); tr = m.group(2) or ''; groups = []; orig = []
                if verse.isdigit():
                    if int(verse) < last: chap += 1
                    last = int(verse)
                continue
            m = re.match(r'<translation translation="([^"]*)"', line)
            if m and not tr: tr = m.group(1); continue
            m = re.match(r'<orig_group orig_group="([^"]*)"', line)
            if m: orig.append(m.group(1)); continue
            m = re.match(r'<norm_group[^>]*norm_group="([^"]*)"', line)
            if m:
                cur = (m.group(1), []); groups.append(cur)
                o = re.search(r'\borig_group="([^"]*)"', line)
                if o: orig.append(o.group(1))
                continue
            m = re.match(r'<norm ', line)
            if m and cur is not None:
                g = lambda k: (re.search(r'\b%s="([^"]*)"' % k, line) or [None, ''])[1]
                cur[1].append((g('norm'), g('pos'), g('lemma')))
        if verse is not None: out.append((book, chap, verse, groups, tr, ' '.join(orig)))
    return out
if __name__ == '__main__':
    d = load(sys.argv[1]); pickle.dump(d, open(sys.argv[2], 'wb')); print(len(d), 'verses')

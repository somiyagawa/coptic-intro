# -*- coding: utf-8 -*-
"""Coptic SCRIPTORIUM の TT 形式（sahidica.nt / bohairic.nt）を節ごとの語の並びにする。"""
import re, glob, os, pickle, sys
def load(d):
    out = []   # (book, chap, verse, [ (group, [(norm,pos,lemma), ...]) ... ], translation)
    for f in sorted(glob.glob(os.path.join(d, '*.tt'))):
        b = os.path.basename(f)[:-3]; m = re.match(r'\d+_(.*)_(\d+)$', b)
        book, chap = (m.group(1), int(m.group(2))) if m else (b, 0)
        verse = None; groups = []; cur = None; tr = ''
        for line in open(f, encoding='utf-8'):
            line = line.rstrip('\n')
            m = re.match(r'<verse_n verse_n="([^"]*)"(?: translation="([^"]*)")?', line)
            if m:
                if verse is not None: out.append((book, chap, verse, groups, tr))
                verse = m.group(1); tr = m.group(2) or ''; groups = []; continue
            m = re.match(r'<norm_group[^>]*norm_group="([^"]*)"', line)
            if m: cur = (m.group(1), []); groups.append(cur); continue
            m = re.match(r'<norm ', line)
            if m and cur is not None:
                g = lambda k: (re.search(r'\b%s="([^"]*)"' % k, line) or [None, ''])[1]
                cur[1].append((g('norm'), g('pos'), g('lemma')))
        if verse is not None: out.append((book, chap, verse, groups, tr))
    return out
if __name__ == '__main__':
    d = load(sys.argv[1]); pickle.dump(d, open(sys.argv[2], 'wb')); print(len(d), 'verses')

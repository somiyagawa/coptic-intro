# -*- coding: utf-8 -*-
"""TT 形式の文書を文（new_sent）ごとの語の並びにする。節番号・訳があれば添える。"""
import re, glob, os, pickle, sys
def load(files):
    out = []
    for f in sorted(files):
        name = os.path.basename(f)[:-3]
        verse = ''; tr = ''; chap = ''; groups = []; cur = None
        def flush():
            nonlocal groups
            if groups: out.append((name, chap, verse, groups, tr))
            groups = []
        for line in open(f, encoding='utf-8'):
            line = line.rstrip('\n')
            if line.startswith('<verse_n '):
                flush(); m = re.search(r'\bverse_n="([^"]*)"', line); verse = m.group(1) if m else ''
                m = re.search(r'\btranslation="([^"]*)"', line); tr = m.group(1) if m else ''
                m = re.search(r'\bvname="([^"]*)"', line)
                if m: name = m.group(1).rsplit(':', 1)[0]
                continue
            m = re.match(r'<chapter_n chapter_n="([^"]*)"', line)
            if m: chap = m.group(1); continue
            m = re.match(r'<translation translation="([^"]*)"', line)
            if m: tr = m.group(1); continue
            m = re.match(r'<norm_group[^>]*norm_group="([^"]*)"', line)
            if m:
                cur = (m.group(1), []); pend = cur; continue
            if line.startswith('<norm '):
                g = lambda k: (re.search(r'\b%s="([^"]*)"' % k, line) or [None, ''])[1]
                if 'new_sent="true"' in line and not re.match(r'<verse', line):
                    # 文の切れ目：これまでの群を出す（今の群がまだ空なら、その前で切る）
                    if cur is not None and not cur[1]:
                        flush()
                if cur is not None:
                    if not cur[1]: groups.append(cur)
                    cur[1].append((g('norm'), g('pos'), g('lemma')))
        flush()
    return out
if __name__ == '__main__':
    files = [f for a in sys.argv[2:] for f in glob.glob(a, recursive=True)]
    d = load(files); pickle.dump(d, open(sys.argv[1], 'wb')); print(len(files), 'files', len(d), 'units')

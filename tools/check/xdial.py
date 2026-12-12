# -*- coding: utf-8 -*-
"""もう一方の方言の語の読みが、その方言の版の読みと合っているかを調べる（2026-12-13）。

    python3 tools/check/xdial.py          # 二つのページ（sahidic.html、bohairic.html）を読んで、食い違う読みを並べる

サイード方言版に引くボハイラ方言の語は教会の読み方（カナはカタカナだけ）、ボハイラ方言版に引くサイード方言の語は大学の授業の読み方で書く。
どちらの方言の語かは、tools/restyle.py の dialect_of で見分ける（綴り＝上線・ジンキム・ϧ、欄＝表の欄の見出し、前後＝すぐ前の地の文）。
「前後」で見分けたものには見誤りがある（「ボハイラでは ϭ になる語があります（ϫⲟⲉⲓⲥ / ϭⲟⲓⲥ）」の ϫⲟⲉⲓⲥ など）ので、直す前に一つずつ目で確かめること。
食い違いは tools/xread.py の表で直してある（2026-12-13）。「違う」が 0 でなければ、新しく足した語なので、目で確かめて xread.py の表か EXCLUDE に足す。
"""
import re, sys, os, unicodedata, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import restyle, rb, xread
TAG = re.compile(r'<[^>]+>')
def page(name):
    t = open(name + '.html', encoding='utf-8').read()
    return re.sub(r'<b class="ac">(.*?)</b>', r'\1', t)
def units(t, home):
    a = t.find('<script id="data"')
    for m in restyle.HEAD.finditer(t):
        if m.start() > a: break
        w = restyle.word_at(t, m.end())
        if w: yield m, w, restyle.dialect_of(t, m.start(), w, home)
def run(own, other, home, oth):
    lex = {}
    for m, w, d in units(other, oth):
        if d == oth: lex.setdefault(w, collections.Counter())[TAG.sub('', m.group(4))] += 1
    same = 0; rows = []; none = []; skip = 0
    for m, w, d in units(own, home):
        if d != oth: continue
        nf = unicodedata.normalize('NFD', w); k = TAG.sub('', m.group(4))
        why = ('綴り' if ('̄' in nf if oth == 's' else ('̀' in nf or 'ϧ' in w))
               else '欄' if ('サイード' if oth == 's' else 'ボハイラ') in restyle.column_header(own, m.start()) else '前後')
        sec = own.rfind('<section class="view', 0, m.start()); sid = re.search(r'id="([^"]+)"', own[sec:sec + 90]).group(1)
        ctx = restyle.plain_before(own, m.start(), 150); ctx = ctx[max(ctx.rfind('。'), ctx.rfind('\n'), 0):][-46:].strip()
        if (sid, w) in xread.EXCLUDE[home]: skip += 1; continue                 # 目で確かめた見誤り（tools/xread.py）
        if w not in lex: none.append((why, sid, w, k, ctx)); continue
        kb = lex[w].most_common(1)[0][0]
        if oth == 'b': kb = kb.translate(rb.KATA)
        if kb.replace('・', '') != k.replace('・', ''): rows.append((why, sid, w, k, kb, ctx))
        else: same += 1
    print('  同じ %d　違う %d　相手の版に無い語形 %d　見誤りとして除いたもの %d' % (same, len(rows), len(none), skip))
    for r in rows: print('    %s %-5s %s %s → %s ｜ %s' % r)
    if none: print('   相手の版に無い語形：' + ' '.join('%s(%s)=%s' % (w, sid, k) for why, sid, w, k, ctx in none))
if __name__ == '__main__':
    S, B = page('sahidic'), page('bohairic')
    print('サイード方言版の中のボハイラ方言の語（→ ボハイラ方言版の読み）'); run(S, B, 's', 'b')
    print('ボハイラ方言版の中のサイード方言の語（→ サイード方言版の読み）'); run(B, S, 'b', 's')

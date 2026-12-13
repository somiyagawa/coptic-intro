# -*- coding: utf-8 -*-
"""ページの中の、章節を添えた引用を、コーパスの本文と機械的に照らす（2026-12-13 に作った）。

    python3 tools/check/quotes.py sahidic.html gr25 gr27        その章だけ
    python3 tools/check/quotes.py bohairic.html                  全部の章
    python3 tools/check/quotes.py bohairic.html -v               正規化の層にだけ合う語も出す（下の【大事】を見る）

章節（マタイ 14:17 など）を見つけ、その前にあるコプト語（同じ項目の中、表なら同じ行。一つ前の章節より後ろ）を一語ずつ、その節の本文の中で探す。
補助記号・ハイフン・⸗・† は外して比べる。原綴りの本文と正規化した本文のどちらかに在れば、合うとみなす。
出てくるのは「合わない語」だけで、その多くは引用ではない語（見出しの語形、型の名前、同じ行にあるもう一方の方言の訳、説明の中の語）である。
一行ずつ読んで、引用そのものが本文と違っているものだけを拾う。2026-12-13 の時点で、サイード方言版 83 行、ボハイラ方言版 40 行が出て、
引用の誤りは残っていない（この数が増えたら、増えた行を見る）。

【大事】-v で出る「正規化の層にだけ合う語」は、機械が書き換えた形に引用が合っていて、原綴りの本文とは違うことを示す。
ボハイラ方言版では、これは誤りである（2026-12-13 に五か所見つけて直した：ⲙ̀ⲡⲁⲧ⸗ϥ-、ϧⲉⲛ-ⲧ̀ⲙⲏϯ、ⲟⲩⲇⲁⲓⲙⲱⲛ）。0 行であること。
サイード方言版では、標準の形にそろえて引いた語（ϯⲟⲩ、ⲟⲩⲟⲉⲓⲛ など）がここに出る。課の「文法の詳説」の冒頭に断りがある。
ボハイラ方言版の「キリスト」は、宮川さんの決定（2026-12-13）で、章節つきの引用でも教会の本の形 ⲡⲓⲭ̀ⲣⲓⲥⲧⲟⲥ と書く。本文が ⲡⲭⲣⲓⲥⲧⲟⲥ なら合うとみなす。
"""
import re, sys, os, pickle, unicodedata
DIR = os.environ.get('COPTIC_CORPORA') or os.path.expanduser('~/.cache/coptic-intro')
JB = ['マタイ', 'マルコ', 'ルカ', 'ヨハネ', '使徒', 'ローマ', '一コリント', '二コリント', 'ガラテヤ', 'エフェソ', 'フィリピ', 'コロサイ', '一テサロニケ', '二テサロニケ',
      '一テモテ', '二テモテ', 'テトス', 'フィレモン', 'ヘブライ', 'ヤコブ', '一ペトロ', '二ペトロ', '一ヨハネ', '二ヨハネ', '三ヨハネ', 'ユダ', '黙示録']
SB = ('Matthew Mark Luke John Acts_of_the_Apostles Romans 1_Corinthians 2_Corinthians Galatians Ephesians Philippians Colossians 1_Thessalonians 2_Thessalonians '
      '1_Timothy 2_Timothy Titus Philemon Hebrews James 1_Peter 2_Peter 1_John 2_John 3_John Jude Revelation').split()
BB = ('Matthew Mark Luke John Acts Romans I_Corinthians II_Corinthians Galathians Ephesians Philippians Colossians I_Thessalonians II_Thessalonians '
      'I_Timothy II_Timothy Titus Philemon Hebrews James I_Peter II_Peter I_John II_John III_John Jude Revelation').split()
def norm(x):
    x = unicodedata.normalize('NFD', x)
    x = ''.join(c for c in x if not unicodedata.combining(c))
    return re.sub(r'[\s\-|⸗.,·:;⳿\'’`†…]+', '', x).lower().replace('ⲑ', 'ⲧϩ').replace('ⲫ', 'ⲡϩ').replace('ⲭ', 'ⲕϩ')
_c = {}
def D(n):
    if n not in _c: _c[n] = {(r[0], str(r[1]), str(r[2])): r for r in pickle.load(open(os.path.join(DIR, n + '.pkl'), 'rb'))}
    return _c[n]
def words(h):
    """HTML の断片から、コプト語の語（表示される形）を順に取り出す"""
    h = re.sub(r'<span class="rt" aria-hidden="true">.*?</span></span>', '', h, flags=re.S)
    h = re.sub(r'<span class="w1">.*?</span>', '', h, flags=re.S)
    h = re.sub(r'<span class="g[lp]">.*?</span>(?=<span class="gp">|</span>)', '', h, flags=re.S)
    h = re.sub(r'<sup[^>]*>.*?</sup>', '', h, flags=re.S)
    t = re.sub(r'<[^>]+>', '', h)
    return re.findall(r'[Ⲁ-⳿Ϣ-ϯ][Ⲁ-⳿Ϣ-ϯ̀-ͯ︤-︦⸗\-]*', t)
def check(f, sids, verbose=False):
    d = 'b' if 'boh' in os.path.basename(f) else 's'; corp = 'bnt' if d == 'b' else 'snt'; books = BB if d == 'b' else SB
    t = open(f, encoding='utf-8').read(); k = t.find('<script id="data"'); t = t[:k] if k >= 0 else t
    if not sids: sids = re.findall(r'<section class="view lesson" id="([^"]+)"', t)
    ref = re.compile('(' + '|'.join(JB) + r') (\d+):(\d+)')
    other = '̀ϧ' if d == 's' else '̄'          # もう一方の方言の語（同じ行の別の欄）は調べない
    n = bad = only = 0
    for sid in sids:
        i = t.index('<section class="view lesson" id="%s"' % sid); j = t.index('</section>', i); x = t[i:j]
        for m in ref.finditer(x):
            a = max(x.rfind(o, 0, m.start()) for o in ('<tr>', '<li>', '。', '<p>', '）、'))
            prev = [p.end() for p in ref.finditer(x, max(0, a), m.start())]
            if prev: a = max(a, prev[-1])
            ws = [w for w in words(x[a:m.start()]) if not any(c in unicodedata.normalize('NFD', w) for c in other)]
            if not ws: continue
            r = D(corp).get((books[JB.index(m.group(1))], m.group(2), m.group(3))); n += 1
            if r is None: print('%s %s  その節が索引に無い' % (sid, m.group(0))); bad += 1; continue
            rt = ' '.join(g for g, _ in r[3]); ot = r[5] if len(r) > 5 and r[5] else rt; nv, no = norm(rt), norm(ot)
            long = [w for w in ws if len(norm(w)) > 2 and not w.endswith('-')]
            # 2026-12-13（宮川さんの答え）：ボハイラ方言版の「キリスト」は、章節つきの引用でも教会の本の形 ⲡⲓⲭ̀ⲣⲓⲥⲧⲟⲥ で書く（校訂本文は ⲡⲭⲣⲓⲥⲧⲟⲥ）。本文に ⲡⲭⲣⲓⲥⲧⲟⲥ が在れば、合うとみなす
            if d == 'b' and norm('ⲡⲭⲣⲓⲥⲧⲟⲥ') in no: long = [w for w in long if norm(w).replace(norm('ⲡⲓⲭⲣⲓⲥⲧⲟⲥ'), norm('ⲡⲭⲣⲓⲥⲧⲟⲥ')) not in no or norm('ⲡⲓⲭⲣⲓⲥⲧⲟⲥ') not in norm(w)]
            miss = [w for w in long if norm(w) not in nv and norm(w) not in no]
            onlyn = [w for w in long if norm(w) in nv and norm(w) not in no]
            if onlyn and verbose: only += 1; print('%s %s  正規化の層にだけ合う語: %s\n      原綴り: %s' % (sid, m.group(0), ' '.join(onlyn), ot[:220]))
            if miss:
                bad += 1; print('%s %s  合わない語: %s' % (sid, m.group(0), ' '.join(miss)))
                print('      引用: %s\n      原綴り: %s' % (' '.join(ws)[:170], ot[:230]))
    print('%s  調べた章節 %d、合わない語のある行 %d%s' % (os.path.basename(f), n, bad, '、正規化の層にだけ合う行 %d' % only if verbose else ''))
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '-v']
    if not a: print(__doc__)
    else: check(a[0], a[1:], '-v' in sys.argv)

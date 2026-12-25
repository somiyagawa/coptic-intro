# -*- coding: utf-8 -*-
"""講読の課の本文を、節ごとに新約聖書コーパスの原綴りの本文と一語ずつ照らす（2026-12-13 に作った）。

    python3 tools/check/reading.py            二冊とも
    python3 tools/check/reading.py s          サイード方言版だけ（b はボハイラ方言版だけ）

調べる課：サイード方言版 第19課（マタイ 6:9–13）、第20課（ヨハネ 1）、第21課（マタイ 5）、第23課（ルカ 15）、第24課（一コリント 13）、
ボハイラ方言版 第19課（マタイ 6:9–13）、第20課（ヨハネ 1）、第23課（マタイ 5）、第25課（ルカ 1:46–50。2026-12-22 から）、
サイード方言版 第25課・ボハイラ方言版 第26課（ルカ 2:10–14。2026-12-25 から。tools/readings.py）。ボハイラ方言版 第26課は 11節 ⲡ︤ⲭ︦ⲥ︥、13節 ⲉ̀ⲫ︤ϯ︥、14節 ⲙ̀ⲫ︤ϯ︥（略記）が出る
（11節は、コーパスが ⲛⲟⲩⲥⲱⲧⲏ ⲣⲉⲧⲉ と切っているので、その語も出る）。本文の中の節の番号で区切り、その節の原綴りの本文と比べる
（補助記号・分かち書き・句読点は無視する）。節の番号の無い第19課は、9〜13 節をつないだ本文の中で一語ずつ探す。
新約聖書でない課（サイード方言版 第22課、ボハイラ方言版 第21・22・24課）は調べない。ボハイラ方言版の第22・24課と第19課の結びは、lit.py で教会の本を引く。

2026-12-13（18:23 の回）から出るもの（どれも課の冒頭か文法注で断ってある。これ以外が出たら、本文を見る）：
  サイード方言版  第21課 3節（初めの ϫⲉ を省いた）　第24課 8節（節の前半だけ）
                  （第19〜21課で標準の形にそろえていた語 ⲉⲧϥ̄-・ⲉⲧⲛ̄-・ⲛⲁϩⲙⲛ̄・ⲟⲩⲟⲉⲓⲛ・ⲛ̄ⲛ̄ⲣⲱⲙⲉ・ⲣ̄ϩⲏⲃⲉ・ⲥⲉⲡⲥⲱⲡ⸗ は、宮川さんの決定で本文の綴りに戻した）
  ボハイラ方言版  第19課 ⲛⲏⲉ̀ⲧⲉⲣⲟⲛ と結びの句（教会で唱える形。時課の祈りに在る。結びの ⲡⲓⲭ̀ⲣⲓⲥⲧⲟⲥ も出る）　第20課 1・2節 ⲫ︤ϯ︥（聖名の略記）、4節 ⲡⲉ ⲉ̀ⲧⲉ ⲛ̀ϧⲏⲧϥ
                  （時課の祈りの形。コーパスは ⲡⲉⲧⲉⲛϧⲏⲧϥ）　第23課 3・8節 ⲡ︤ⲛ︦ⲁ︥・ⲫ︤ϯ︥（略記）　第25課 47節 ⲫ︤ϯ︥（略記）
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quotes as Q
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PASS = {'s': [('l19', 'snt', 'Matthew', 6, range(9, 14)), ('l20', 'snt', 'John', 1, None), ('l21', 'snt', 'Matthew', 5, None),
              ('l23', 'snt', 'Luke', 15, None), ('l24', 'snt', '1_Corinthians', 13, None), ('l25', 'snt', 'Luke', 2, None)],
        'b': [('l19', 'bnt', 'Matthew', 6, range(9, 14)), ('l20', 'bnt', 'John', 1, None), ('l23', 'bnt', 'Matthew', 5, None), ('l25', 'bnt', 'Luke', 1, None), ('l26', 'bnt', 'Luke', 2, None)]}
COP = r'[Ⲁ-⳿Ϣ-ϯ][Ⲁ-⳿Ϣ-ϯ̀-ͯ︤-︦⸗\-]*'
def orig(corp, book, ch, vs):
    r = Q.D(corp).get((book, str(ch), str(vs)))
    if r is None: return None
    return r[5] if len(r) > 5 and r[5] else ' '.join(g for g, _ in r[3])
def run(d):
    page = os.path.join(ROOT, 'sahidic.html' if d == 's' else 'bohairic.html'); t = open(page, encoding='utf-8').read(); bad = 0
    for sid, corp, book, ch, whole in PASS[d]:
        i = t.index('<section class="view lesson" id="%s"' % sid); j = t.index('</section>', i); x = t[i:j]
        a = x.index('<h3>本文</h3>'); e = x.index('</blockquote>', a); blk = x[a:e]
        blk = re.sub(r'<span class="rt" aria-hidden="true">.*?</span></span>', '', blk, flags=re.S)
        blk = re.sub(r'<span class="w1">.*?</span>', '', blk, flags=re.S)
        blk = re.sub(r'<span class="g[lp]">.*?</span>(?=<span class="gp">|</span>)', '', blk, flags=re.S)
        txt = re.sub(r'<[^>]+>', ' ', blk)
        print('== %s %s　%s %d' % (os.path.basename(page), sid, book, ch))
        if whole:
            ws = re.findall(COP, txt); ot = ' '.join(orig(corp, book, ch, v) for v in whole); no = Q.norm(ot)
            miss = [w for w in ws if Q.norm(w) not in no]
            print('  %d–%d節  %s' % (whole[0], whole[-1], '語はみな本文に在る' if not miss else 'ちがう語: ' + ' '.join(miss)))
            if miss: bad += 1; print('      原綴り: %s' % ot[:420])
            continue
        parts = re.split(r'(?<![\d:])(\d{1,2})(?=\s)', txt)
        for k in range(1, len(parts), 2):
            vs = parts[k]; ws = re.findall(COP, parts[k + 1]); ot = orig(corp, book, ch, vs)
            if ot is None: print('  %s節  索引に無い' % vs); bad += 1; continue
            no = Q.norm(ot); same = Q.norm(''.join(ws)) == Q.norm(re.sub(r'[.·,:;]', '', ot))
            if same: continue
            miss = [w for w in ws if Q.norm(w) not in no]; bad += 1
            print('  %s節  %s' % (vs, 'ちがう語: ' + ' '.join(miss) if miss else '語は在るが、範囲か並びがちがう'))
            print('      ページ: %s\n      原綴り: %s' % (' '.join(ws)[:300], ot[:300]))
    print('%s  本文とちがう節 %d' % (os.path.basename(page), bad))
if __name__ == '__main__':
    for d in ([a for a in sys.argv[1:] if a in ('s', 'b')] or ['s', 'b']): run(d)

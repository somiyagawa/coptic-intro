# -*- coding: utf-8 -*-
"""教会の本（典礼書）で、ボハイラ方言の語形を探す。教会で実際に使う形（「教会の形」）を確かめるのに使う。

    python3 tools/check/lit.py get                  本を取ってきて文字に起こす（置き場所は ~/.cache/coptic-intro/lit）
    python3 tools/check/lit.py find 'ⲁϥϭⲓⲥⲁⲣⲝ' [件数]  その綴りを含む行を数えて、はじめの数件を出す（補助記号と大文字・小文字は区別しない）
    python3 tools/check/lit.py find 'ⲡⲓⲁⲧϣⲧⲁϩⲟϥ|ⲁⲧϣⲧⲁϩⲟϥ'   | で区切ると、どれかを含む行

本は、カナダの聖ビショイ教会（saintbishoy.ca）が公開している、コプト語・英語・アラビア語の対訳の PDF（2026-12-13 に確かめた）：
    agpeya    時課の祈り（アグピア）            kholagy   三つの聖体礼儀（バシリオス、グレゴリオス、キュリロス）
    vespers   晩課と朝課の香の祈り              psalmody  主日の詩編頌（年間）        kiahk  キアハク月の主日の詩編頌
    psalms    詩編（151 編）
コプト語は CS フォント（Avva Shenouda など）の文字コードで入っている：ⲏ=y、ⲑ=;、ⲫ=v、ⲭ=,、ⲯ='、ϣ=s、ϥ=f、ϧ=q、ϩ=h、ϫ=j、ϭ=[、ϯ=]、
ジンキムは字の前の `、聖名の上線は =。この道具は、探す語をこの文字コードに直してから探し、見つかった行をユニコードに直して出す。
英語とアラビア語の欄も同じ行に入っているので、出力にはローマ字がコプト文字に化けた部分が混じる（コプト語の欄は左側）。
"""
import sys, os, re, subprocess, unicodedata
DIR = os.path.join(os.environ.get('COPTIC_CORPORA') or os.path.expanduser('~/.cache/coptic-intro'), 'lit')
BOOKS = [('agpeya', 'Rites_Agpeya_Book'), ('kholagy', 'Rites_Liturgy_Full'), ('vespers', 'Rites_Liturgy_Vespers_Matins_Full'),
         ('psalmody', 'Rites_Psalmody_Annual_Sundays_FrJacob'), ('kiahk', 'Rites_Psalmody_Kiahk_Sundays_FrJacob'), ('psalms', 'Rites_Book_Psalms')]
URL = 'https://saintbishoy.ca/wp-content/uploads/%s.pdf'
LOW = dict(zip('abgdezy;iklmnxoprctuv,\'wsfqhj[]', 'ⲁⲃⲅⲇⲉⲍⲏⲑⲓⲕⲗⲙⲛⲝⲟⲡⲣⲥⲧⲩⲫⲭⲯⲱϣϥϧϩϫϭϯ'))
UP = dict(zip('ABGDEZY:IKLMNXOPRCTUV<"WSFQHJ{}', 'ⲁⲃⲅⲇⲉⲍⲏⲑⲓⲕⲗⲙⲛⲝⲟⲡⲣⲥⲧⲩⲫⲭⲯⲱϣϥϧϩϫϭϯ'))
REV = {v: k for k, v in LOW.items()}
def to_cs(w):
    """ユニコードの語を、探すための形（小文字の CS 文字コード、補助記号なし）にする"""
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))
    return ''.join(REV.get(c, c) for c in w.replace('-', '').replace('⸗', ''))
def fold(line):
    """本の一行を、探すための形にする（大文字を小文字に、ジンキムと上線を外す）"""
    return ''.join({':': ';', '<': ',', '"': "'", '{': '[', '}': ']'}.get(c, c.lower()) for c in line if c not in '`=')
def to_uni(line):
    """本の一行をユニコードにする（ジンキムは字の後ろの U+0300）"""
    out = []; jk = False
    for c in line:
        if c == '`': jk = True; continue
        if c == '=': continue
        u = LOW.get(c) or UP.get(c)
        if u: out.append(u + ('̀' if jk else ''))
        else: out.append(c)
        jk = False
    return ''.join(out)
def get():
    os.makedirs(DIR, exist_ok=True)
    for name, f in BOOKS:
        pdf = os.path.join(DIR, name + '.pdf'); txt = os.path.join(DIR, name + '.txt')
        if not os.path.exists(pdf): subprocess.run(['curl', '-sS', '-m', '300', '-o', pdf, URL % f], check=True)
        if not os.path.exists(txt): subprocess.run(['pdftotext', '-layout', pdf, txt], check=True)
        print(name, os.path.getsize(txt), '字')
def find(pat, maxn=4, width=150):
    alts = [to_cs(a) for a in pat.split('|')]; tot = 0; per = {}; shown = 0
    for name, _ in BOOKS:
        p = os.path.join(DIR, name + '.txt')
        if not os.path.exists(p): continue
        for line in open(p, encoding='utf-8', errors='replace'):
            f = fold(line)
            hit = [a for a in alts if a in f]
            if not hit: continue
            tot += 1; per[name] = per.get(name, 0) + 1
            if shown < maxn:
                k = f.index(hit[0]); raw = line.rstrip('\n')
                # 折りたたむ前の行で、同じあたりを出す（` と = の分だけずれるので、広めに取る）
                a = max(0, k - 40); print('   [%s] %s' % (name, to_uni(raw[a:a + width]).strip())); shown += 1
    print(' [典礼書] /%s/ %d 行 %s' % (pat, tot, ' '.join('%s %d' % x for x in per.items())))
    return tot
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['get']: get()
    elif a[:1] == ['find']: find(a[1], int(a[2]) if len(a) > 2 else 4)
    else: print(__doc__)

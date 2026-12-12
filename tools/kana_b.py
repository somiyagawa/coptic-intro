# -*- coding: utf-8 -*-
"""教会ボハイラ方言のカタカナ読み：ⲏ を「イー」と書く（2026-12-13、宮川さんの指示「カナを『イー』に変える。教会ボハイラ方言では」）。

もとの本文（src/base/）と、読みを作る規則（tools/rb.py）は、ⲏ をエ段で書いている（ϣⲏⲣⲓ シェーリ、ⲁ̀ⲙⲏⲛ アメーン）。
ここでは、語の綴りとカナを対応づけて、ⲏ に当たる拍だけをイ段に直す（シーリ、アミーン）。子音はもとのカナのまま（ⲁⲣⲭⲏ アルシェー → アルシー、ⲭⲏⲙⲓ ケーミ → キーミ）。
長音符「ー」の有無は変えない（強勢のない ⲏ は短いまま：ⲙⲁⲑⲏⲧⲏⲥ マせテース → マすぃティース）。
同じ音が続く所は一つにまとめる：ⲏⲓ は「イー」（ⲛⲏⲓ ネーイ → ニー、ⲡⲓ-ⲏⲓ ピ・エーイ → ピ・イー）、語頭か母音の後の ⲓⲏ も「イー」（ⲓⲏⲥⲟⲩⲥ イエスース → イースース）。

    eta(w, k)   w：語の綴り（ジンキム・⸗・聖名の略記を含んでよい）。k：カナ（<i class="kc">…</i> か [ ] の小さい字を含んでよい）
                戻り値 (新しいカナ, 状態)。状態は 'none'（ⲏ が無い）、'ok'、'done'（もうイ段）、'nomatch'（対応が取れない。カナは変えない）

使う所：tools/restyle.py（もとの本文の読みと語彙データ）、tools/rb.py（規則と OVERRIDE で作る読み）。強勢の印（tools/accent.py）は、ボハイラ方言の ⲏ をイ段として対応を取る。
サイード方言の語（大学の授業の読み方）は変えない。ボハイラ方言版の中のサイード方言の語、サイード方言版の中のボハイラ方言の語の見分け方は、restyle.py の dialect_of にある。
"""
import re, unicodedata
import accent

E2I = {'エ': 'イ', 'ケ': 'キ', 'ゲ': 'ギ', 'セ': 'スィ', 'ゼ': 'ズィ', 'テ': 'ティ', 'デ': 'ディ', 'ネ': 'ニ', 'ヘ': 'ヒ', 'ベ': 'ビ', 'ペ': 'ピ', 'メ': 'ミ', 'レ': 'リ',
       'え': 'い', 'け': 'き', 'せ': 'すぃ', 'て': 'てぃ', 'ね': 'に', 'へ': 'ひ', 'め': 'み', 'れ': 'り'}
KEEP = set('シジチキイしじちきい')            # シェ → シ、ジェ → ジ、チェ → チ、キェ → キ、イェ → イ

def to_i(mora):
    """エ段の一拍（大きい字＋小さい字）をイ段にする"""
    if len(mora) == 1: return E2I.get(mora)
    if mora[-1] in 'ェぇ':
        head = mora[:-1]
        return head if head[-1] in KEEP else head + ('ィ' if mora[-1] == 'ェ' else 'ぃ')
    return None

def eta(w, k):
    if 'ⲏ' not in w: return k, 'none'
    raw = w.replace('|', '').replace('†', '')
    ex = accent.expand(raw, 'b')
    full = (ex[0] + ex[1]) if ex else raw.replace('-', '').replace('⸗', '')
    br = '[' in k                                                       # rb.py の書き方（小さい字を [ ] で書く）
    k1 = re.sub(r'\[([^\]]*)\]', r'<i class="kc">\1</i>', k) if br else k
    tok = accent.tokens(k1); mo = accent.morae(tok)
    ns = accent.nuclei(full, 'b', eta='e')
    al = accent.align([x[0] for x in ns], [x[0] for x in mo])
    nf = unicodedata.normalize('NFD', full)
    edits = []                                                           # (拍の番号, 核の番号)
    for n, (cls, pos, kind) in enumerate(ns):
        if kind != 'ⲏ': continue
        if al[n] is None: 
            # もうイ段になっているか
            al2 = accent.align([x[0] for x in accent.nuclei(full, 'b', eta='i')], [x[0] for x in mo])
            return k, 'done' if all(a is not None for a in al2) else 'nomatch'
        edits.append((al[n], n))
    out = list(tok); drop = set()
    for m, n in edits:
        cls, i0, i1 = mo[m]; new = to_i(''.join(tok[i0:i1]))
        if new is None: return k, 'nomatch'
        out[i0] = new
        for j in range(i0 + 1, i1): out[j] = ''
        long = i1 < len(tok) and tok[i1] == 'ー'
        # ⲏⲓ：すぐ後ろの「イ」（ⲓ のわたり音）をまとめる
        pos = ns[n][1]; nxt = ns[n + 1] if n + 1 < len(ns) else None
        if nxt and nxt[2] == 'g' and nf[nxt[1]] == 'ⲓ' and nxt[1] == pos + 1 and al[n + 1] is not None:
            c2, j0, j1 = mo[al[n + 1]]
            between = ''.join(tok[i1:j0])
            if ''.join(tok[j0:j1]) in ('イ', 'い') and between in ('', 'ー'):
                if long: drop.update(range(j0, j1))
                else: out[j0] = 'ー'
        # ⲓⲏ：語頭か母音の後の ⲓ（「イ」だけの拍）をまとめる
        prv = ns[n - 1] if n else None
        if prv and prv[2] == 'ⲓ' and prv[1] == pos - 1 and al[n - 1] is not None and new in ('イ', 'い'):
            c0, h0, h1 = mo[al[n - 1]]
            if ''.join(tok[h0:h1]) in ('イ', 'い') and ''.join(tok[h1:i0]) == '':
                drop.update(range(h0, h1))
                if not long: out[i0] = new + 'ー'
    k2 = ''.join(x for j, x in enumerate(out) if j not in drop)
    if br: k2 = re.sub(r'<i class="kc">(.*?)</i>', r'[\1]', k2)
    return k2, 'ok'

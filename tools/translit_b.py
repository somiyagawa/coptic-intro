# -*- coding: utf-8 -*-
"""教会ボハイラ方言のラテン文字の転写：ⲃ は v、ⲟⲩ は u と書く（2026-12-13、宮川さんの指示「教会ボハイラのラテン文字翻字では、bはv、ouはuで」）。

読みを作る規則（tools/rb.py の latin）ともとの本文は、ⲃ を b、ⲟⲩ を ou と書いている。ここで、作り直しの終わりに、ボハイラ方言の語の転写だけを書き換える。
  - 読みの一単位（ルビの rl）：ボハイラ方言版では、サイード方言の語（restyle.dialect_of が 's' と見る語。xread.EXCLUDE の見誤りは除く）のほかすべて。
    サイード方言版では、引用されたボハイラ方言の語（dialect_of が 'b' と見る語。xread.EXCLUDE の見誤りは除く）。xread.apply と同じ見分け方。
  - ボハイラ方言版の語彙の表の「転写」の欄、語彙のデータ（カードとクイズの "m"）。
  - ボハイラ方言版の文字の表（第1課）と、転写の方式を書いた文（序、文法1）は add3.translit_text_b が直す。
ギリシア語由来の語の ⲩ は、もとから u（ⲡⲓⲥⲧⲉⲩⲓⲛ pisteuin）。ⲱⲟⲩ は ôu になる（ⲙⲱⲟⲩ môu）。発音記号（/…/、[…]）は変えない。

    conv(lat)       転写の文字列を書き換える
    apply(t, d)     d：ページの方言。add3.apply から、xread の後、強勢の印の前に呼ぶ
"""
import re

def conv(lat):
    return lat.replace('ou', 'u').replace('b', 'v')

def apply(t, d, stats=None):
    import restyle, xread
    st = stats if stats is not None else {}
    a = t.find('<script id="data"'); head, rest = (t[:a], t[a:]) if a >= 0 else (t, '')
    def f(m):
        lat = m.group(2)
        if 'b' not in lat and 'ou' not in lat: return m.group(0)
        w = restyle.word_at(head, m.end())
        dial = restyle.dialect_of(head, m.start(), w, d) if w else d
        if w and (xread.section_id(head, m.start()), w) in xread.EXCLUDE[d]: dial = d      # 見誤りとして除いた語は、ページの方言の語
        if dial != 'b': return m.group(0)
        st['rl'] = st.get('rl', 0) + 1
        return m.group(1) + conv(lat) + m.group(3) + m.group(4) + m.group(5)
    head = restyle.HEAD.sub(f, head)
    if d == 'b':
        # 語彙の表：見出しに「転写」のある欄
        def tb(m):
            x = m.group(0); he = x.find('</thead>')
            if he < 0: return x
            ths = [re.sub(r'<[^>]+>', '', h) for h in re.findall(r'<th[^>]*>(.*?)</th>', x[:he], flags=re.S)]
            if '転写' not in ths: return x
            j = ths.index('転写')
            def row(r):
                cells = list(re.finditer(r'<td>(.*?)</td>', r.group(0), flags=re.S))
                if len(cells) <= j: return r.group(0)
                c = cells[j]; v = c.group(1)
                if '<' in v or ('b' not in v and 'ou' not in v): return r.group(0)
                st['table'] = st.get('table', 0) + 1
                return r.group(0)[:c.start(1)] + conv(v) + r.group(0)[c.end(1):]
            return x[:he] + re.sub(r'<tr>.*?</tr>', row, x[he:], flags=re.S)
        head = re.sub(r'<table>.*?</table>', tb, head, flags=re.S)
        # 語彙のデータ："m": "転写　カナ"
        def dm(m):
            st['data'] = st.get('data', 0) + 1
            return m.group(1) + conv(m.group(2)) + m.group(3)
        rest = re.sub(r'("m": ")([^"　]*)(　)', dm, rest)
    return head + rest

# -*- coding: utf-8 -*-
"""冠詞と名詞の間・前置詞の後にハイフンを入れる（2026-12-16、宮川さんの指示「ⲡ-ⲣⲏ, ϩⲓ-」「ⲟⲩ-ⲣⲱⲙⲉ」「二冊とも全部そろえる」「ⲛ̄ϭⲓ- はサイード方言の場合、ハイフンをつける」。REVIEW.md 7A-26）。
作り直しのいちばん最後に働く（add3.apply の終わり）。グロスの無い語（<span class="rw">語</span>）だけを変える。カナ・転写・強勢の印は変えない。
  (1) 語形の表（tools/hyph_table.py）にある語は、切った形に置き換える。ⲛⲉⲧ → ⲛ-ⲉⲧ はサイード方言版だけ（ボハイラ方言版の ⲛⲉⲧ-ⲁ⸗ϥ- は否定の第二完了）。
  (2) 前置詞と ⲛ̄ϭⲓ の後の空白を、ハイフンにする（後ろに、同じまとまりの語が続くときだけ）。ボハイラ方言の ⲛ̀ϫⲉ は変えない。
  (3) 地の文で ⲛ̄ϭⲓ とだけ挙げる所は ⲛ̄ϭⲓ- と書く（サイード方言版と、ボハイラ方言版に引くサイード方言の形）。
  (4) 活用の基などの結びつく形と、その後の名詞の間の空白を詰める（ⲁ- ⲡ-ⲣⲱⲙⲉ → ⲁ-ⲡ-ⲣⲱⲙⲉ。2026-12-19）。
  (5) 関係節の中の主語の印をハイフンで切る（ⲉⲧ⸗ⲟⲩ- → ⲉⲧ-ⲟⲩ-。2026-12-22）。
  (6) 現在の関係節の形を挙げる所も ⲉⲧ-ϥ̄- と切る（サイード方言版 第10課・付録A。2026-12-22 の 9:23 の回）。
語彙のデータ（<script id="data">）は、下の DATA に挙げた見出しだけを変える。"""
import re
from hyph_table import TABLE
# (7) ⲫⲏ・ⲑⲏ・ⲛⲏ と関係節（2026-12-22、宮川さんの決定：決めることフォーム coptic-intro-20261222-02「ⲉⲧ-・ⲉⲑ-・ⲉ̀ⲧ-ⲁ⸗ の前はハイフン、ⲉ̀ⲧⲉ の前は空白」）。
#     続けて書いていた、グロスの無い一語の形。ⲛⲏⲉ̀ⲧⲉⲣⲟⲛ（第19課。教会の本の綴りとして引く形）は変えない
TABLE.update({'ⲫⲏⲉⲧ': 'ⲫⲏ-ⲉⲧ', 'ⲑⲏⲉⲧ': 'ⲑⲏ-ⲉⲧ', 'ⲛⲏⲉⲧ': 'ⲛⲏ-ⲉⲧ', 'ⲛⲏⲉ\u0300ⲧ': 'ⲛⲏ-ⲉ\u0300ⲧ', 'ⲫⲏⲉⲧⲥⲱⲧⲉⲙ': 'ⲫⲏ-ⲉⲧ-ⲥⲱⲧⲉⲙ', 'ⲛⲏⲉⲧⲥⲱⲧⲉⲙ': 'ⲛⲏ-ⲉⲧ-ⲥⲱⲧⲉⲙ',
              'ⲛⲏⲉⲑⲟⲩⲁⲃ': 'ⲛⲏ-ⲉⲑ-ⲟⲩⲁⲃ', 'ⲫⲏⲉⲑⲛⲏⲟⲩ': 'ⲫⲏ-ⲉⲑ-ⲛⲏⲟⲩ', 'ⲛⲏⲉⲑⲙⲱⲟⲩⲧ': 'ⲛⲏ-ⲉⲑ-ⲙⲱⲟⲩⲧ'})
PREP = set('''ϩⲛ̄ ϩⲙ̄ ⲙⲛ̄ ⲛ̄ϭⲓ ⲉϫⲛ̄ ⲉϫⲙ̄ ϩⲓϫⲛ̄ ϩⲓϫⲙ̄ ⲙⲛ̄ⲛ̄ⲥⲁ ⲛ̄ⲥⲁ ϩⲓⲧⲛ̄ ϩⲓⲧⲙ̄ ⲛⲁϩⲣⲛ̄ ϩⲁϩⲧⲛ̄ ⲉⲧⲃⲉ ⲛ̄ⲧⲉ
ϧⲉⲛ ⲛⲉⲙ ⲉⲑⲃⲉ ⲛ̀ⲧⲉ ⲉ̀ϫⲉⲛ ϩⲓϫⲉⲛ ⲙⲉⲛⲉⲛⲥⲁ ⲛ̀ⲥⲁ ϩⲓⲧⲉⲛ ϧⲁ ⲓⲥϫⲉⲛ ϩⲓ ϣⲁ ϩⲁ ⲕⲁⲧⲁ ⲡⲁⲣⲁ ⲭⲱⲣⲓⲥ ⲟⲩⲃⲉ'''.split())
def apply(t, d, st=None):
    st = {} if st is None else st
    i = t.find('<script id="data"'); head, rest = (t[:i], t[i:]) if i >= 0 else (t, '')
    def word(m):
        w = m.group(1)
        s = m.string
        if s.rfind('<span class="bc">', 0, m.start()) > s.rfind('</div>', 0, m.start()): st['fig'] = st.get('fig', 0) + 1; return m.group(0)   # 図の部品の中は変えない（読みが重なる）
        if w == 'ⲛⲉⲧ' and d == 's': st['table'] = st.get('table', 0) + 1; return '<span class="rw">ⲛ-ⲉⲧ</span>'
        if w in TABLE: st['table'] = st.get('table', 0) + 1; return '<span class="rw">' + TABLE[w] + '</span>'
        return m.group(0)
    head = re.sub(r'<span class="rw">([^<]+)</span>', word, head)
    def prep(m):
        if m.group(1) not in PREP: return m.group(0)
        s = m.string
        if s.rfind('<span class="bc">', 0, m.start()) > s.rfind('</div>', 0, m.start()): st['fig'] = st.get('fig', 0) + 1; return m.group(0)   # 図の部品の中は、読みが重なるので空白のまま
        st[m.group(1)] = st.get(m.group(1), 0) + 1; return m.group(0)[:-len(m.group(2)) - 1] + '-<wbr>' + m.group(2)       # 折り返しは、もとの空白の位置でできるようにする
    head = re.sub(r'<span class="rw">([^<]+)</span></span> (<span class="rb)', prep, head)
    def prep2(m):                                              # 「ϩⲙ̄- ⲡ-ⲧⲣⲉ⸗ϥ-」のように、ハイフンの後に空白が残っている所
        if m.group(1) not in PREP: return m.group(0)
        s = m.string
        if s.rfind('<span class="bc">', 0, m.start()) > s.rfind('</div>', 0, m.start()): return m.group(0)
        st['- '] = st.get('- ', 0) + 1; return m.group(0).replace('</span></span>- <', '</span></span>-<')
    head = re.sub(r'<span class="rw">([^<]+)</span></span>- (<span class="rb)', prep2, head)
    # (3) 地の文で ⲛ̄ϭⲓ とだけ挙げる所は ⲛ̄ϭⲓ- と書く（7A-26 (e)。2026-12-16 の 18:23 の回）。グロスの付いた語の一行目と、既に後ろにハイフンのある所は変えない
    NK = 'ⲛ\u0304ϭⲓ'
    if d == 's':
        head, n = re.subn(r'(<span class="rw">' + NK + r'</span></span></span>)(?!-|</span>)', r'\1-', head); st['ⲛ̄ϭⲓ とだけ'] = n
    else:
        head, n = re.subn(r'(<span class="copt" lang="cop">' + NK + r'</span>)(?!-)', r'\1-', head)
        head, m = re.subn(r'( ' + NK + r') (<span class="rb")', r'\1-<wbr>\2', head); st['ⲛ̄ϭⲓ とだけ'] = n + m
    # (4) 活用の基・存在の述語・所有代名詞などの結びつく形と、その後の名詞の間の空白を詰める（7A-26 の残り ⑧。2026-12-19）。
    #     「ⲁ- ⲡ-ⲣⲱⲙⲉ ⲥⲱⲧⲙ̄」→「ⲁ-ⲡ-ⲣⲱⲙⲉ ⲥⲱⲧⲙ̄」（宮川さんの例 ⲙ̄ⲡⲉ-ⲗⲁⲁⲩ・ⲉⲣⲉ-ⲧⲉϥ-ϭⲓϫ と同じ）。後ろが語として完結しているときだけ
    #     （「ⲡⲉ- ⲧⲉ- ⲛⲉ-」のように接頭辞を並べる所は、後ろにもハイフンが続くので当たらない）。図の部品の中、ボハイラ方言の ⲛ̀ϫⲉ の後、
    #     ϫⲉ- の後（引用の印。前置詞・活用の基ではない）、接頭辞の一覧の ⲉⲑ- ⲉ̀ⲧⲉ は変えない。
    KEEP = {'ⲛ\u0300ϫⲉ', 'ϫⲉ', 'ⲉⲑ'}
    def base(m):
        if m.group(1) in KEEP: return m.group(0)
        s = m.string
        if s.rfind('<span class="bc">', 0, m.start()) > s.rfind('</div>', 0, m.start()): return m.group(0)
        st['基の後の空白'] = st.get('基の後の空白', 0) + 1; return m.group(0).replace('</span></span>- <', '</span></span>-<wbr><', 1)
    head = re.sub(r'<span class="rw">([^<]+)</span></span>- (<span class="rb"(?:(?!<span class="rw">).)*?<span class="rw">[^<]+</span></span>)(?!(?:</span>)?-)', base, head, flags=re.S)
    # (5) 関係節の中の主語の印は、⸗ ではなくハイフンで切る（7A-26 の残り ⑤。2026-12-22）：ⲉⲧ⸗ⲟⲩ- → ⲉⲧ-ⲟⲩ-、ⲉⲧ⸗ϥ̄- → ⲉⲧ-ϥ̄-、ⲉ̀ⲧⲉ⸗ϥ- → ⲉ̀ⲧⲉ-ϥ-。
    #     宮川さんの例（2026-12-16）ⲛ-ⲉⲧ-ⲟⲩ-ⲛⲁ-ⲥⲡ̄ⲥⲱⲡ⸗ⲟⲩ・ⲡ-ⲉⲧ-ⲟⲩ-ⲛⲁ-ϯϩⲟ・ⲡ-ⲉⲧ-ⲛ̄-ⲛⲁ-ⲟⲩⲟⲙ⸗ϥ と同じ形。続くのは人称接尾辞ではなく、現在形の主語の印（ϥ-、ⲟⲩ-）なので、文法の上でもハイフンが合う。
    #     完了の関係節（ⲉⲛⲧⲁ⸗ϥ-、ⲉ̀ⲧ-ⲁ⸗ϥ-）は、活用の基 ⲁ⸗ に付く語尾なので変えない。グロスの区切り（rel=3sg.m → rel-3sg.m、「・」→「-」）もそろえる
    #     グロスの rel= は、どれも現在の関係節（完了は rel.prf=）なので、まとめて直せる。数が変わったら止まるので、そのときは目で確かめる
    head, n = re.subn(r'(?<![\u2c80-\u2cff\u0300\u0304])((?:[ⲡⲧⲛ]-?|ⲛⲏ-)?(?:ⲉⲧⲉ?|ⲉ\u0300ⲧⲉ?))⸗', r'\1-', head); st['関係節の主語の印'] = n
    assert not re.search('ⲉ\u0300?ⲧⲉ?⸗', head)
    head, g = re.subn(r'(<i class="sc">rel</i>)=', r'\1-', head); head, k = re.subn(r'〜する（所の）・', '〜する（所の）-', head)
    st['そのグロス'] = g; assert g == k, ('関係節のグロス', g, k)
    if d == 's':                                               # 第三未来の切り方（決まり：ⲉ⸗ϥ-ⲉ-）。ヨハネ 13:34・15:12 の ⲉⲧⲉⲧⲛⲉⲙⲉⲣⲉ-（第3課、第13課）が、切らずに残っていた（⑤ と一緒に直すことにしていたもの）
        head, n = re.subn('<span class="rw">ⲉⲧⲉⲧⲛⲉⲙⲉⲣⲉ</span>', '<span class="rw">ⲉ⸗ⲧⲉⲧⲛ-ⲉ-ⲙⲉⲣⲉ</span>', head); assert n == 2, n
    if d == 's':                                               # (6) 現在の関係節の形を挙げる所（第10課の表と「文法の詳説」、付録A の転換の表）も、決まりどおり ⲉⲧ-ϥ̄- と切る（2026-12-22 の 9:23 の回。
        #     12月22日 7時台の回が、組5 を見る回に回したもの。ボハイラ方言版の同じ表は ⲉ̀ⲧⲉ-ϥ-・ⲉⲧ-ⲟⲩ-）。読み（エテフ）は変えない。数が変わったら止まる
        for w, k in (('ⲉⲧⲕ\u0304', 2), ('ⲉⲧϥ\u0304', 3), ('ⲉⲧⲥ\u0304', 1), ('ⲉⲧⲛ\u0304', 1), ('ⲉⲧⲉⲧⲛ\u0304', 2), ('ⲉⲧⲟⲩ', 1)):
            a = '<span class="rw">%s</span></span></span>-' % w; assert head.count(a) == k, (w, head.count(a), k)
            head = head.replace(a, '<span class="rw">ⲉⲧ-%s</span></span></span>-' % w[2:]); st['関係節の形の一覧'] = st.get('関係節の形の一覧', 0) + k
    # (7) ⲫⲏ・ⲑⲏ・ⲛⲏ の後：ⲉⲧ-・ⲉⲑ-・ⲉ̀ⲧ-ⲁ⸗ の前はハイフン、ⲉ̀ⲧⲉ の前は空白（グロスの無い語。グロスの付いた語の二行目 ⲛ̀-ⲛⲏ-ⲉ̀ⲧⲉ- は一つの単位なので変えない）。
    #     ⲉ̀ⲧⲉⲧⲉⲛ-・ⲉ̀ⲧⲉ-ⲛ-・ⲉ̀ⲧⲉⲙ̀ⲙⲁⲩ の前も、ⲉ̀ⲧⲉ の形なので空白のまま。数が変わったら止まるので、足した所を目で見て数を直す
    RT = r'(?:<span class="rt"(?:(?!<span class="rw">).)*?)?'
    def dem(m):
        st['ⲫⲏ ⲉⲧ- → ⲫⲏ-ⲉⲧ-'] = st.get('ⲫⲏ ⲉⲧ- → ⲫⲏ-ⲉⲧ-', 0) + 1; return m.group(1) + '-<wbr>' + m.group(2)
    head = re.sub(r'(<span class="rw">(?:ⲫⲏ|ⲑⲏ|ⲛⲏ)</span></span>) (<span class="rb">' + RT + r'<span class="rw">(?:(?:ⲉⲧ|ⲉⲑ)(?:-[^<]*)?|ⲉ\u0300ⲧ(?:-ⲁ[^<]*)?)</span>)', dem, head, flags=re.S)
    head, n = re.subn(r'(<span class="rw">(?:ⲫⲏ|ⲑⲏ|ⲛⲏ)</span></span>)-(?:<wbr>)?(<span class="rb">' + RT + r'<span class="rw">ⲉ\u0300ⲧⲉ</span>)', r'\1 \2', head, flags=re.S); st['ⲫⲏ-ⲉ̀ⲧⲉ → ⲫⲏ ⲉ̀ⲧⲉ'] = n
    want = {'s': (2, 0), 'b': (24, 3)}[d]; assert (st.get('ⲫⲏ ⲉⲧ- → ⲫⲏ-ⲉⲧ-', 0), n) == want, (st.get('ⲫⲏ ⲉⲧ- → ⲫⲏ-ⲉⲧ-', 0), n, want)
    # (9) ボハイラ方言の存在文の ⲟⲩⲟⲛ・ⲙ̀ⲙⲟⲛ の後は、ハイフン（2026-12-26、宮川さんの決定：決めることフォーム coptic-intro-20261226-01「ハイフンにそろえる」）。
    #     ⲟⲩⲟⲛ ⲟⲩ-ⲣⲱⲙⲓ → ⲟⲩⲟⲛ-ⲟⲩ-ⲣⲱⲙⲓ、ⲙ̀ⲙⲟⲛ ϣ̀ϫⲟⲙ → ⲙ̀ⲙⲟⲛ-ϣ̀ϫⲟⲙ。グロスの無い語で、後ろに存在文の主語の名詞が続くときだけ。
    #     変えないもの：所有の ⲟⲩⲟⲛ ⲛ̀ⲧⲁ⸗ϥ・ⲟⲩⲟⲛ ⲛ̀ⲧⲉ-（二語と決めたもの）、不定代名詞の ⲟⲩⲟⲛ ⲛⲓⲃⲉⲛ、「いいえ」の ⲙ̀ⲙⲟⲛ ⲙ̀ⲙⲟⲛ、語として挙げるだけの ⲟⲩⲟⲛ・ⲙ̀ⲙⲟⲛ。
    #     二冊とも（サイード方言版に引くボハイラ方言の文も）。数が変わったら止まるので、足した所を目で見て数を直す
    EX = []
    def exist(m):
        nx = m.group(3)
        if nx.startswith('ⲛ\u0300ⲧ') or nx in ('ⲛⲓⲃⲉⲛ', 'ⲛⲓⲙ', 'ⲙ\u0300ⲙⲟⲛ', 'ⲇⲉ', 'ⲉ\u0300ⲃⲟⲗ'): return m.group(0)      # ⲉ̀ⲃⲟⲗ：ϩⲁⲛ-ⲟⲩⲟⲛ ⲉ̀ⲃⲟⲗ ϧⲉⲛ-「〜のうちのある人々」（文法4、マタイ 9:3。2026-12-30）。ⲇⲉ：不定代名詞の ϩⲁⲛ-ⲟⲩⲟⲛ ⲇⲉ「ある人々は」（文法25、マタイ 28:17。2026-12-26 の 22:23 の回）
        st['ⲟⲩⲟⲛ・ⲙ̀ⲙⲟⲛ の後'] = st.get('ⲟⲩⲟⲛ・ⲙ̀ⲙⲟⲛ の後', 0) + 1; EX.append(m.group(1)[17:].split('<')[0] + '-' + nx)
        return m.group(1) + '-<wbr>' + m.group(2)
    head = re.sub(r'(<span class="rw">(?:ⲟⲩⲟⲛ|ⲙ\u0300ⲙⲟⲛ)</span></span>) ((?:<span class="copt" lang="cop">)?<span class="rb">' + RT + r'<span class="rw">([^<]+)</span>)', exist, head, flags=re.S)
    want = {'s': 5, 'b': 30}[d]; assert st.get('ⲟⲩⲟⲛ・ⲙ̀ⲙⲟⲛ の後', 0) == want, (st.get('ⲟⲩⲟⲛ・ⲙ̀ⲙⲟⲛ の後', 0), EX)
    # (10) 転換詞 ⲉⲧⲉ（ⲉ̀ⲧⲉ）と ⲛⲉ の後は、ハイフン（2026-12-26、宮川さんの決定：決めることフォーム coptic-intro-20261226-02「二つともハイフン」）。
    #     ⲉⲧⲉ ⲟⲩⲛ̄ⲧⲁ⸗ϥ → ⲉⲧⲉ-ⲟⲩⲛ̄ⲧⲁ⸗ϥ、ⲉ̀ⲧⲉ ⲟⲩⲟⲛ-ϣ̀ϫⲟⲙ → ⲉ̀ⲧⲉ-ⲟⲩⲟⲛ-ϣ̀ϫⲟⲙ、ⲛⲉ ⲟⲩⲟⲛ-ⲟⲩ-ⲣⲱⲙⲓ → ⲛⲉ-ⲟⲩⲟⲛ-ⲟⲩ-ⲣⲱⲙⲓ、ⲛⲉ ⲡⲓ-ⲥⲁϫⲓ ⲡⲉ → ⲛⲉ-ⲡⲓ-ⲥⲁϫⲓ ⲡⲉ。
    #     グロスの無い語で、後ろに語が続くとき。型を示す「ⲉⲧⲉ … ⲡⲉ」「ⲛⲉ … ⲡⲉ」も ⲉⲧⲉ- … ⲡⲉ・ⲛⲉ- … ⲡⲉ（サイード方言版は前から ⲛⲉ- … ⲡⲉ）。
    #     変えないもの：ⲫⲏ・ⲛⲏ と ⲉ̀ⲧⲉ の間の空白（2026-12-22 の決定）、名詞文の ⲛⲉ「である」（複数。マタイ 13:38 の ⲛⲉ ⲛ̄-ϣⲏⲣⲉ・ⲛⲁⲓ ⲛⲉ ⲛⲓ-ϣⲏⲣⲓ）、
    #     グロスの付いた語（二行目は前から ⲉⲧⲉ-・ⲛⲉ-）、語として挙げるだけの ⲉⲧⲉ・ⲛⲉ。数が変わったら止まるので、足した所を目で見て数を直す
    CV = []
    def conv(m):
        w, nx = m.group(2), m.group(4)
        if w == 'ⲛⲉ' and nx in ('ⲛ\u0304-ϣⲏⲣⲉ', 'ⲛⲓ-ϣⲏⲣⲓ'): st['ⲛⲉ「である」'] = st.get('ⲛⲉ「である」', 0) + 1; return m.group(0)
        k = 'ⲛⲉ の後' if w == 'ⲛⲉ' else 'ⲉⲧⲉ の後'; st[k] = st.get(k, 0) + 1; CV.append(w + '-' + nx)
        return m.group(1) + '-<wbr>' + m.group(3)
    head = re.sub(r'(<span class="rw">(ⲉ\u0300?ⲧⲉ|ⲛⲉ)</span></span>(?:</span>)?) ((?:<span class="copt" lang="cop">)?<span class="rb"[^>]*>' + RT + r'<span class="rw">([^<]+)</span>)', conv, head, flags=re.S)
    if d == 's':    # 冠詞の付いた ⲡ-ⲉⲧⲉ の後も同じ（ルカ 5:21 ⲛⲓⲙ ⲡ-ⲉⲧⲉ-ⲟⲩⲛ̄-ϭⲟⲙ ⲙ̄ⲙⲟ⸗ϥ。第12課「できる」と第17課「分裂文の実例」の 2 か所。2026-12-27 の 6:23 の回。グロスの付いた語の二行目は前から ⲡ-ⲉⲧⲉ-）
        head, n = re.subn(r'(<span class="rw">ⲡ-ⲉⲧⲉ</span></span>(?:</span>)?) ((?:<span class="copt" lang="cop">)?<span class="rb"[^>]*>' + RT + r'<span class="rw">ⲟⲩⲛ\u0304-ϭⲟⲙ</span>)', r'\1-<wbr>\2', head, flags=re.S)
        assert n == 2, n; st['ⲡ-ⲉⲧⲉ の後'] = n
    if d == 'b':    # ボハイラ方言版 第20課の注（コーパスの書き方を言う所）の ⲡ-ⲉⲧⲉ ⲛ̀ϧⲏⲧ⸗ϥ も同じ（2026-12-27 の 10:23 の回。同じ文の ⲉ̀ⲧⲉ-ⲛ̀ϧⲏⲧ⸗ϥ と同じ切り方）
        head, n = re.subn(r'(<span class="rw">ⲡ-ⲉⲧⲉ</span></span>(?:</span>)?) ((?:<span class="copt" lang="cop">)?<span class="rb"[^>]*>' + RT + r'<span class="rw">ⲛ\u0300ϧⲏⲧ⸗ϥ</span>)', r'\1-<wbr>\2', head, flags=re.S)
        assert n == 1, n; st['ⲡ-ⲉⲧⲉ の後'] = n
        # 練習 21-1 の解答（課の中）の型 ⲛⲉ … ⲡⲉ は、読みの入れ子が二重で、下の型の式に当たらない。付録B の同じ解答と同じ ⲛⲉ- … ⲡⲉ にする
        a = '<span class="rw">ⲛⲉ</span></span></span></span></span></span> … '; assert head.count(a) == 1, head.count(a)
        head = head.replace(a, a[:-3] + '- … ')
    want = {'s': (23, 4, 2), 'b': (27, 22, 2)}[d]; got = (st.get('ⲉⲧⲉ の後', 0), st.get('ⲛⲉ の後', 0), st.get('ⲛⲉ「である」', 0)); assert got == want, (got, want, CV)
    head, n = re.subn(r'(<span class="rw">(?:ⲉ\u0300?ⲧⲉ|ⲛⲉ)</span></span></span>)( ?… ?<span class="copt" lang="cop"><span class="rb">' + RT + r'<span class="rw">ⲡⲉ</span>)', r'\1-\2', head, flags=re.S); st['ⲉⲧⲉ- … ⲡⲉ'] = n
    assert n == {'s': 2, 'b': 10}[d], n
    # (11) ボハイラ方言の、事実に反する条件の ⲉ̀ⲛⲉ の後は、ハイフン（2026-12-27、宮川さんの決定：決めることフォーム coptic-intro-20261227-01「ハイフンにそろえる」。
    #     2026-12-28 の 6:23 の回）。ⲉ̀ⲛⲉ ⲙ̀ⲡⲓ-ⲓ̀ → ⲉ̀ⲛⲉ-ⲙ̀ⲡⲓ-ⲓ̀、ⲉ̀ⲛⲉ ⲟⲩⲟⲛⲧⲉ⸗ⲧⲉⲛ ⲛⲁϩϯ → ⲉ̀ⲛⲉ-ⲟⲩⲟⲛⲧⲉ⸗ⲧⲉⲛ ⲛⲁϩϯ。語として挙げるだけの所（表・地の文・語彙の表）も ⲉ̀ⲛⲉ-
    #     （サイード方言版の ⲉⲛⲉ- と同じ書き方）。グロスの付いた語（二行目は前から ⲉ̀ⲛⲉ-）と、語彙のデータの見出しは変えない。数が変わったら止まるので、足した所を目で見て数を直す。
    #     サイード方言の、問いを導く ⲉⲛⲉ（ジンキムなし）には当たらない
    if d == 'b':
        EN = 'ⲉ\u0300ⲛⲉ'
        head, n = re.subn(r'(<span class="rw">' + EN + r'</span></span>) (<span class="rb")', r'\1-<wbr>\2', head)
        head, k = re.subn(r'(<span class="rw">' + EN + r'</span></span></span>)(?!-)', r'\1-', head)
        st['ⲉ̀ⲛⲉ の後'] = n; st['ⲉ̀ⲛⲉ とだけ'] = k; assert (n, k) == (6, 9), (n, k)
        a = '<span class="rw">ⲉⲛⲉ</span></span></span>、ボハイラ'; assert head.count(a) == 1, head.count(a)   # 第14課 C「比較」で並べて挙げるサイード方言の ⲉⲛⲉ も、サイード方言版と同じ ⲉⲛⲉ-
        head = head.replace(a, a.replace('、', '-、'))
    # (12) サイード方言の、はい・いいえの問いを導く ⲉⲛⲉ の後も、ハイフン（2026-12-28、宮川さんの決定：決めることフォーム coptic-intro-20261228-01「ハイフンにそろえる」。
    #     2026-12-30 の回）。ⲉⲛⲉ ⲉⲝⲉⲥⲧⲉⲓ → ⲉⲛⲉ-ⲉⲝⲉⲥⲧⲉⲓ（文法17）、ϫⲉ-ⲉⲛⲉ ⲁ⸗ϥ-ⲱⲥⲕ → ϫⲉ-ⲉⲛⲉ-ⲁ⸗ϥ-ⲱⲥⲕ、語として挙げる ⲉⲛⲉ → ⲉⲛⲉ-（文法18「〜かどうか」）。
    #     ボハイラ方言版 文法17 に引くサイード方言の ⲉⲛⲉ ⲉⲝⲉⲥⲧⲉⲓ も同じ。文法11・付録E は前から ⲉⲛⲉ-。数が変わったら止まるので、足した所を目で見て数を直す
    head, n = re.subn(r'(<span class="rw">ⲉⲛⲉ</span></span>) (<span class="rb")', r'\1-<wbr>\2', head)
    head, k = re.subn(r'(<span class="rw">ⲉⲛⲉ</span></span></span>)(?!-)', r'\1-', head)
    st['問いの ⲉⲛⲉ の後'] = n; st['問いの ⲉⲛⲉ とだけ'] = k; assert (n, k) == {'s': (2, 1), 'b': (1, 0)}[d], (n, k)
    # (8) サイード方言版：不定冠詞 ⲟⲩ- と名詞が一つの単位になっている語の読み「ウー…」を、決まりどおり「ウ・…」にする（2026-12-25 の 22:23 の回。7A-21 の漏れ）。
    #     もとの本文で続け書きだった語（ⲟⲩϩⲁⲓ など）は、カナに中黒が無く、xread.article_ou（ⲟⲩ だけの単位を直す）にも当たらなかった。
    #     ⲟⲩ-ⲁⲅⲅⲉⲗⲟⲥ ウ・アンゲロス、ⲟⲩ-ⲣⲱⲙⲉ ウ・ローメ と同じ読みにそろえる。語形が増えたら止まるので、冠詞＋名詞であることを目で確かめて足す
    if d == 's':
        OU = {'ⲟⲩ-ϩⲁⲓ', 'ⲟⲩ-ⲕⲟⲩⲓ', 'ⲟⲩ-ⲙⲛ\u0304ⲧⲛⲁ', 'ⲟⲩ-ⲡⲣⲟⲫⲏⲧⲏⲥ', 'ⲟⲩ-ⲡⲣⲟⲫⲏⲧⲓⲁ', 'ⲟⲩ-ⲣⲁⲥⲟⲩ', 'ⲟⲩ-ⲥⲁⲧⲉⲉⲣⲉ', 'ⲟⲩ-ⲭⲱⲣⲁ'}
        def ou(m):
            assert m.group(3) in OU, m.group(3)
            st['ⲟⲩ- の読み'] = st.get('ⲟⲩ- の読み', 0) + 1; return m.group(1) + 'ウ・' + m.group(2) + m.group(3) + '</span>'
        head = re.sub(r'(<span class="rk">)(?:ウー|<b class="ac">ウ</b>ー)((?:(?!</span>).)*</span></span><span class="rw">)(ⲟⲩ-[^<]+)</span>', ou, head)   # ⲟⲩ-ⲕⲟⲩⲓ は、冠詞に強勢の印まで付いていた
        a = '<span class="rk">ヘン・<b class="ac">ク</b>イ</span></span><span class="rw">ϩⲉⲛ-ⲕⲟⲩⲓ</span>'; assert head.count(a) == 1, head.count(a)   # ⲕⲟⲩⲓ のカナは、ほかの 8 か所と同じ「クウィ」に（方針1）
        head = head.replace(a, '<span class="rk">ヘン・<i class="kc">ク</i>ウィ</span></span><span class="rw">ϩⲉⲛ-ⲕⲟⲩⲓ</span>')
        assert st.get('ⲟⲩ- の読み', 0) == 12, st.get('ⲟⲩ- の読み', 0)
    return head + data(rest, d, st)
# 語彙のデータ（クイズとカードの見出し）のうち、前置詞＋名詞の形（7A-26 の残り ②。2026-12-17）。本文の語彙の表と同じ切り方にする。読み（m）は変えない。
# カードは見出しの綴りで「覚えた」を記録するので、ここに挙げた見出しは、利用者の端末の記録が一度だけ消える。
DATA = {'s': {'ⲙ\u0304ⲙⲏⲛⲉ': 'ⲙ\u0304-ⲙⲏⲛⲉ'},
        'b': {'ⲙ\u0300ⲙⲏⲛⲓ': 'ⲙ\u0300-ⲙⲏⲛⲓ', 'ⲛ\u0300ⲥⲏⲟⲩ ⲛⲓⲃⲉⲛ': 'ⲛ\u0300-ⲥⲏⲟⲩ ⲛⲓⲃⲉⲛ', 'ϣⲁ ⲉ\u0300ⲛⲉϩ': 'ϣⲁ-ⲉ\u0300ⲛⲉϩ', 'ⲉⲑⲃⲉ ⲟⲩ': 'ⲉⲑⲃⲉ-ⲟⲩ',
              'ⲫⲏⲉⲧ-': 'ⲫⲏ-ⲉⲧ-', 'ⲛⲏⲉⲑⲟⲩⲁⲃ': 'ⲛⲏ-ⲉⲑ-ⲟⲩⲁⲃ'}}     # 後の二つは (7)（2026-12-22）
def data(rest, d, st):
    if not rest: return rest
    for old, new in DATA[d].items():
        a, z = '"h": "%s"' % old, '"h": "%s"' % new
        assert rest.count(a) == 2 and rest.count(z) == 0, (old, rest.count(a), rest.count(z))     # クイズに一つ、カードに一つ
        rest = rest.replace(a, z); st['data'] = st.get('data', 0) + 2
    return rest

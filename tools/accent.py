# -*- coding: utf-8 -*-
"""カタカナの読みに、強勢（アクセント）の位置の印を付ける（2026-12-11、宮川さんの依頼）。

強勢のある拍（カナ一字。小さい ァィゥェォャュョ が続けばそれも）を <b class="ac">…</b> で包む。見た目は tools/rs.css の .rk .ac（太字と、上の ´）。
書籍版は tools/book/tex.py が \\ac{…} にする。

印を付けるのは、エジプト語起源の語で、綴りから位置が決まるものだけ（文法1「強勢の位置の見つけ方」と同じ規則）：
  1. ⲏ・ⲟ・ⲱ がちょうど一か所にある語は、その音節。二か所以上ある語には付けない。
  2. それが無く、重ね書きの母音（ⲁⲁ・ⲉⲉ）が一か所にある語は、その音節。
  3. どちらも無い語は、語末の強勢のない母音（サイード -ⲉ、ボハイラ -ⲓ・ϯ）を除いて、最後の母音。母音字が無ければ、上線・ジンキムの音節。
     サイードで語末の ⲉ に強勢がある語は FINAL_E に挙げる。
付けないもの：
  - 後ろにハイフンが続く形（冠詞、前置詞、活用の基、連語形）と、⸗ の後ろの人称接尾辞。一続きのまとまりでは、最後の語だけに付ける。
  - ギリシア語由来の語（tools/accent_greek.txt。KELLIA の辞書 v1.2 で、ギリシア語の見出しを持つ項目の S・B の綴り）、
    固有名詞（NAMES、ギリシア語だけに使う字を含む語、グロスがカタカナだけの語）、強勢を持たない小辞（CLITIC）。
  - カナと綴りの対応が取れなかった語（数は作り直しのときに表示する）。

tools/accent_greek.txt の作り直し方は、REVIEW.md の記録（2026-12-11）にある。
"""
import os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
GREEK = set(open(os.path.join(HERE, 'accent_greek.txt'), encoding='utf-8').read().split()) | {'ⲇⲉ', 'ⲏ', 'ⲙⲏ', 'ⲅⲉ', 'ϩⲁⲣⲁ'}
NAMES = set('''ⲓⲏⲥⲟⲩⲥ ⲁⲫⲑⲟⲛⲓⲁ ⲡⲉⲧⲣⲟⲥ ⲡⲁⲩⲗⲟⲥ ⲙⲁⲣⲓⲁ ⲙⲁⲣⲓⲁⲙ ⲓⲁⲕⲱⲃ ⲁⲃⲣⲁϩⲁⲙ ⲁⲃⲣⲁⲁⲙ ⲓⲥⲁⲁⲕ ⲓⲥⲣⲁⲏⲗ ⲡⲓⲥⲣⲁⲏⲗ ⲥⲓⲱⲛ ⲥⲓⲙⲱⲛ ⲥⲁⲧⲁⲛⲁⲥ ⲑⲱⲙⲁⲥ ⲙⲁⲣⲕⲟⲥ ⲗⲟⲩⲕⲁⲥ ⲙⲁⲣⲑⲁ
ⲡⲓⲗⲁⲧⲟⲥ ⲕⲏⲫⲁⲥ ⲕⲏⲫⲁ ⲁⲛⲛⲁⲥ ⲁⲛⲛⲁ ⲕⲁⲓⲁⲫⲁⲥ ⲕⲁⲛⲁ ⲥⲁⲣⲣⲁ ⲉⲙⲙⲁⲛⲟⲩⲏⲗ ϩⲁⲗⲗⲏⲗⲟⲩⲓⲁ ⲁⲗⲗⲏⲗⲟⲩⲓⲁ ⲕⲁⲫⲁⲣⲛⲁⲟⲩⲙ ⲃⲏⲑⲗⲉⲉⲙ ⲓⲱⲛⲁ ⲓⲱⲛⲁⲥ ⲛⲱϩⲉ ⲙⲱⲥⲏⲥ ⲁⲁⲣⲱⲛ ⲁⲛⲧⲱⲛⲓⲟⲥ
ⲡⲁϩⲱⲙ ⲡⲁϧⲱⲙ ϣⲉⲛⲟⲩⲧⲉ ϣⲉⲛⲟⲩϯ ⲁⲑⲁⲛⲁⲥⲓⲟⲥ ⲕⲓⲣⲓⲁⲕⲟⲥ ⲃⲁⲣⲁⲃⲃⲁⲥ ϩⲏⲗⲉⲓⲁⲥ ⲏⲗⲓⲁⲥ ⲁⲛⲁⲛⲓⲁⲥ ⲛⲁⲑⲁⲛⲁⲏⲗ ⲫⲓⲗⲓⲡⲡⲟⲥ ⲧⲓⲙⲟⲑⲉⲟⲥ ⲥⲧⲉⲫⲁⲛⲟⲥ ⲥⲁⲟⲩⲗ ⲥⲁⲩⲗⲟⲥ
ⲃⲁⲣⲛⲁⲃⲁⲥ ⲡⲁⲣⲁⲥⲕⲉⲩⲏ ⲥⲁⲃⲃⲁⲧⲟⲛ ⲡⲁⲥⲭⲁ ⲁⲙⲏⲛ ⲙⲁⲛⲛⲁ ⲙⲁⲙⲱⲛⲁ ⲣⲁⲃⲃⲓ ⲣⲁⲃⲃⲉⲓ ⲣⲁⲃⲃⲟⲩⲛⲓ ⲱⲥⲁⲛⲛⲁ ⲥⲁⲃⲁⲱⲑ ⲭⲉⲣⲟⲩⲃⲓⲙ ⲥⲉⲣⲁⲫⲓⲙ'''.split())
_CL = set('''ⲡⲉ ⲧⲉ ⲛⲉ ⲁⲛ ϫⲉ ϭⲉ ⲉⲧⲃⲉ ⲉⲑⲃⲉ ⲙⲛ ⲛⲉⲙ ϩⲛ ϩⲙ ϧⲉⲛ ϩⲓ ⲉϫⲛ ⲉϫⲉⲛ ϩⲓϫⲛ ϩⲓϫⲉⲛ ϣⲁ ⲛⲙ ⲟⲩⲃⲉ ⲁϫⲛ ϫⲓⲛ ⲛϭⲓ ⲛϫⲉ ⲉⲓⲥ ⲓⲥ ⲉⲓⲉ ⲓⲉ ⲉϣϫⲉ ⲓⲥϫⲉ ⲉ ⲛ ⲙ ⲁ ⲣⲱ ⲛⲧⲉ ϩⲁ ϧⲁ ⲛⲥⲁ
ⲙⲡⲉ ⲉⲣⲉ ⲉⲛⲉ ⲕⲁⲛ ⲉⲓⲧⲉ ⲓⲧⲉ ⲧⲉⲛ ⲧⲛ ⲧⲉⲧⲛ ⲧⲉⲧⲉⲛ ⲥⲉ ⲉⲛ ϣⲁⲛ ⲛⲧⲉⲣⲉ ⲙⲁⲣⲉ ϣⲁⲣⲉ ⲙⲉⲣⲉ ⲛⲉⲣⲉ ⲛⲁⲣⲉ ⲧⲁⲣⲉ ⲉⲣϣⲁⲛ ⲁⲣⲉϣⲁⲛ ⲧⲣⲉ ⲑⲣⲉ ⲙⲡⲁⲧⲉ ⲉⲧⲁ ⲙⲡⲣ ⲙⲡⲉⲣ ⲛⲛⲉ ⲉⲧⲉ ⲉⲧⲉⲣⲉ ⲡⲉϫⲉ ⲟⲩⲛⲧⲉ ⲟⲩⲟⲛⲧⲉ ⲙⲛⲧⲉ ⲙⲙⲟⲛⲧⲉ'''.split())
CLITIC = {'s': _CL, 'b': _CL}          # 強勢を持たない小辞と、単独で挙げた活用の基・前置詞
FINAL_E = {'ⲃⲉⲕⲉ', 'ⲁⲡⲉ', 'ⲣⲡⲉ', 'ⲃⲉⲭⲉ', 'ⲁⲫⲉ',
           'ⲃⲗⲗⲉ', 'ⲙⲛⲧⲣⲉ', 'ϩⲁⲉ', 'ⲕⲁⲙⲉ', 'ⲥⲁⲃⲉ', 'ⲉϩⲉ', 'ⲃⲉⲗⲗⲉ', 'ⲙⲉⲑⲣⲉ', 'ϧⲁⲉ', 'ⲭⲁⲙⲉ'}   # 2026-12-12：ボハイラ方言でも ⲉ のままの語（新約の本文と Peust §5.8.4・§6.1.6 で確かめた）
#          # 語末の ⲉ に強勢がある語（サイード ⲃⲉⲕⲉ・ⲁⲡⲉ、ボハイラ ⲃⲉⲭⲉ・ⲁⲫⲉ）

# ギリシア語の語と同じ綴りになる固有語（KELLIA の辞書で、ギリシア語由来の項目と固有語の項目の両方にある綴りから選んだもの）と、
# 冠詞などを除くとギリシア語の語と同じ綴りになる固有語。これらは固有語として扱う。
NATIVE = set('ⲙⲁⲥⲧ ⲥⲧⲟⲓ ϩⲟⲧⲉ ⲕⲏⲙⲉ ⲛⲁⲓ ⲟⲩⲁ ⲟⲩⲁⲓ ⲟⲩϣⲏ ⲧⲁⲙⲓⲟ ⲧⲏⲣ ⲡⲣⲱ ⲥⲱⲣ ⲧⲟⲡ ⲗⲟⲕ ϯϩⲟⲧⲉ ⲙⲟⲩⲧⲉ ⲛⲟⲩⲧⲉ ⲟⲩⲉⲓⲧⲉ'.split())
PRE = '''ⲡ ⲧ ⲛ ⲙ ⲉ ⲫ ⲑ ϯ ⲡⲉ ⲧⲉ ⲛⲉ ⲟⲩ ⲡⲓ ⲛⲓ ϩⲉⲛ ϩⲁⲛ ⲡⲁ ⲧⲁ ⲛⲁ ⲡⲉⲕ ⲧⲉⲕ ⲛⲉⲕ ⲡⲉϥ ⲧⲉϥ ⲛⲉϥ ⲡⲉⲥ ⲧⲉⲥ ⲛⲉⲥ ⲡⲉⲛ ⲧⲉⲛ ⲛⲉⲛ ⲡⲉⲩ ⲧⲉⲩ ⲛⲉⲩ ⲡⲟⲩ ⲧⲟⲩ ⲛⲟⲩ ⲡⲉⲓ ⲧⲉⲓ ⲛⲉⲓ ⲡⲁⲓ ⲧⲁⲓ ⲛⲁⲓ
ⲙⲡ ⲛⲧ ⲛⲛ ⲉⲡ ⲉⲧ ⲉⲛ ⲙⲡⲉ ⲛⲧⲉ ⲛⲛⲉ ⲙⲡⲓ ⲛϯ ⲛⲛⲓ ⲙⲫ ⲛⲑ ⲡⲉⲧⲛ ⲧⲉⲧⲛ ⲛⲉⲧⲛ ⲡⲉⲧⲉⲛ ⲧⲉⲧⲉⲛ ⲛⲉⲧⲉⲛ'''.split()

# 規則では決められない語、規則が誤る語。綴り（補助記号なし）→ 付けない（None）。見つけたらここに足す。
SKIP = set('ⲧⲙⲛⲧⲁⲧⲥⲃⲃⲉ ⲛⲁⲁⲁ ϩⲁⲗⲁⲥⲥⲁ ⲉⲩ ⲉⲧ ⲣⲉ ⲡⲉⲧⲁ ⲡⲉⲧⲉ ⲛⲉⲧⲉ ⲧⲉⲧⲉ ⲡⲉⲧ ⲛⲉⲧ'.split())
SUFFIX_STRESSED = set('ⲧⲏⲩⲧⲛ ⲑⲏⲛⲟⲩ ⲧⲏⲛⲟⲩ'.split())      # ⸗ の後に付いても、自分が強勢を担う語尾（前の語は連語形になる。Layton §85）
BASES = set('ⲁ ⲉ ⲛⲉ ϣⲁ ⲙⲉ ⲙⲡ ⲛⲛⲉ ⲛⲁⲣⲉ'.split())          # ⸗ の前の活用の基（ⲙⲉ⸗ϥ-、ϣⲁ⸗ϥ-）。後ろにハイフンが書かれていなくても、強勢を持たない

# 聖名の略記（ノミナ・サクラ）：略さない形に直してから位置を決める。カナは略さない形の読みで書いてあるので、対応もその形で取る。
# ギリシア語・ヘブライ語由来の聖名は、ギリシア語のアクセントの位置（Ἰησοῦς、Χριστός、πνεῦμα、σωτήρ、σταυρός、Ἰερουσαλήμ、Ἰσραήλ、Δαυίδ）。
ABBR = {'ⲓⲏⲥ': 'ⲓⲏⲥⲟⲩⲥ', 'ⲓⲥ': 'ⲓⲏⲥⲟⲩⲥ', 'ⲭⲥ': 'ⲭⲣⲓⲥⲧⲟⲥ', 'ⲭⲣⲥ': 'ⲭⲣⲓⲥⲧⲟⲥ', 'ⲡⲛⲁ': 'ⲡⲛⲉⲩⲙⲁ', 'ϫⲥ': 'ϫⲟⲉⲓⲥ', 'ϭⲥ': 'ϭⲟⲓⲥ', '⳪': 'ϭⲟⲓⲥ', 'ⲫϯ': 'ⲫⲛⲟⲩϯ',
        'ⲉⲑⲩ': 'ⲉⲑ-ⲟⲩⲁⲃ', 'ⲉⲧⲩ': 'ⲉⲧ-ⲟⲩⲁⲁⲃ',          # - の前は、前に付く形（強勢を持たない）
        'ⲥⲱⲣ': 'ⲥⲱⲧⲏⲣ', 'ⲥⲏⲣ': 'ⲥⲱⲧⲏⲣ', 'ⲓⲗⲏⲙ': 'ⲓⲉⲣⲟⲩⲥⲁⲗⲏⲙ', 'ⲑⲓⲗⲏⲙ': 'ⲑⲓⲉⲣⲟⲩⲥⲁⲗⲏⲙ', 'ⲓⲏⲗ': 'ⲓⲥⲣⲁⲏⲗ', 'ⲇⲁⲇ': 'ⲇⲁⲩⲓⲇ', 'ⲥ⳨ⲟⲥ': 'ⲥⲧⲁⲩⲣⲟⲥ'}
ABBR_B = {'ⲭⲥ': 'ⲭ̀ⲣⲓⲥⲧⲟⲥ', 'ⲭⲣⲥ': 'ⲭ̀ⲣⲓⲥⲧⲟⲥ', 'ⲡⲛⲁ': 'ⲡ̀ⲛⲉⲩⲙⲁ', 'ⲫϯ': 'ⲫ̀ⲛⲟⲩϯ'}          # ボハイラ版：読みにジンキムの音節（エふ、エプ、エフ）がある
SACRED = {'ⲓⲏⲥⲟⲩⲥ': 'ⲟⲩ', 'ⲭⲣⲓⲥⲧⲟⲥ': 'ⲟ', 'ⲡⲛⲉⲩⲙⲁ': 'ⲉ', 'ⲥⲱⲧⲏⲣ': 'ⲏ', 'ⲥⲧⲁⲩⲣⲟⲥ': 'ⲟ', 'ⲓⲉⲣⲟⲩⲥⲁⲗⲏⲙ': 'ⲏ', 'ⲑⲓⲉⲣⲟⲩⲥⲁⲗⲏⲙ': 'ⲏ', 'ⲓⲉⲣⲟⲥⲟⲗⲩⲙⲁ': 'ⲟ', 'ⲑⲓⲉⲣⲟⲥⲟⲗⲩⲙⲁ': 'ⲟ', 'ⲓⲥⲣⲁⲏⲗ': 'ⲏ', 'ⲇⲁⲩⲓⲇ': 'ⲓ'}
ABBR_MARK = re.compile('[\ufe24-\ufe26\u0305\u2ce6\u2ce8\u2cea]')

def expand(w0, d):
    """略記なら (前に付く形, 略さない形) を返す。略記でなければ None。前に付く形は、書いてある字と記号（ジンキム・上線）のまま"""
    if not ABBR_MARK.search(w0): return None
    nf = unicodedata.normalize('NFD', w0.replace('-', '').replace('⸗', '').replace('|', ''))
    for i, c in enumerate(nf):
        if unicodedata.combining(c): continue
        tail = nf[i:]; key = strip_marks(tail)
        if key in ABBR and ABBR_MARK.search(tail):
            pre = ''.join(x for x in nf[:i] if not ('\ufe24' <= x <= '\ufe26' or x == '\u0305'))
            full = ABBR_B[key] if d == 'b' and key in ABBR_B else ABBR[key]
            if '-' in full: a, full = full.rsplit('-', 1); pre += a.replace('-', '')
            return pre, full
    return None

def sacred(lex):
    """聖名（前に冠詞などが付いていてもよい）なら、強勢のある母音字の位置（NFD での番号）を返す"""
    nf = unicodedata.normalize('NFD', lex); plain = strip_marks(lex); pre = set(PRE)
    for base, v in SACRED.items():
        if plain.endswith(base):
            p = plain[:-len(base)]
            if p == '' or p in pre or (p[0] in 'ⲉⲛⲙ' and p[1:] in pre): return nf.rindex(v)
    return None

VOW = 'ⲁⲉⲏⲓⲟⲱ'
ROW = {'a': 'アカガサザタダナハバパマヤラワァャ', 'i': 'イキギシジチヂニヒビピミリィ', 'u': 'ウクグスズツヅヌフブプムユルヴゥュ',
       'e': 'エケゲセゼテデネヘベペメレェ', 'o': 'オコゴソゾトドノホボポモヨロヲォョ'}
KCLS = {c: k for k, cs in ROW.items() for c in cs}
SMALL = 'ァィゥェォャュョ'

def kata(c):
    return chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c

def strip_marks(w):
    return ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))

def nuclei(w, d='s', eta=None):
    """綴りを前から読み、音節の核（母音字、ⲟⲩ・ⲉⲓ、上線やジンキムの付いた字、ϯ の ⲓ）を並べる。
    (段, 字の位置, 種類) の並び。種類は ⲏ ⲟ ⲱ ⲁ ⲉ ⲓ u（ⲟⲩ）、g（母音の後の ⲩ・ⲓ、母音の前の ⲟⲩ・ⲉⲓ などのわたり音）、s（上線・ジンキム）"""
    w = unicodedata.normalize('NFD', w); out = []; i = 0; n = len(w)
    def comb(j): return j < n and unicodedata.combining(w[j])
    while i < n:
        c = w[i]; j = i + 1
        while comb(j): j += 1
        mark = j > i + 1
        if c == 'ⲟ' and j < n and w[j] == 'ⲩ' and not mark:
            k = j + 1
            while comb(k): k += 1
            out.append(('u', i, 'u')); i = k; continue
        if d == 's' and c == 'ⲉ' and j < n and w[j] == 'ⲓ' and not mark:
            k = j + 1
            while comb(k): k += 1
            out.append(('i', i, 'ⲓ')); i = k; continue
        if c in VOW:
            # ⲏ の段：教会ボハイラ方言のカナは ⲏ を「イー」と書く（2026-12-13）。eta で段を指定できる（'e' か 'i'。指定が無ければ方言で決める）
            ecls = eta or ('i' if d == 'b' else 'e')
            cls = {'ⲁ': 'a', 'ⲉ': 'e', 'ⲏ': ecls, 'ⲓ': 'i', 'ⲟ': 'o', 'ⲱ': 'o'}[c]
            prev = out[-1] if out else None
            glide = c == 'ⲓ' and prev is not None and prev[1] == i - 1 and prev[2] in 'ⲁⲉⲏⲟⲱ'      # ⲁⲓ・ⲟⲓ の ⲓ
            if ecls == 'i' and glide and prev[2] == 'ⲏ': i = j; continue                       # ⲏⲓ は「イー」一つ（ⲓ は拍を作らない）
            if ecls == 'i' and c == 'ⲏ' and prev is not None and prev[2] == 'ⲓ' and prev[1] == i - 1 and (len(out) < 2 or out[-2][1] != prev[1] - 1 or out[-2][2] == 's'):
                kc = [x for x in w[:prev[1]] if not unicodedata.combining(x)]
                if not kc or kc[-1] in VOW: out.pop()                                        # 語頭か母音の後の ⲓⲏ も「イー」一つ（ⲓⲏⲥⲟⲩⲥ イースース）
            out.append((cls, i, 'g' if glide else c))
        elif c == 'ⲩ':
            out.append(('u', i, 'g'))
        elif c == 'ϯ':
            out.append(('i', i, 'ⲓ'))
        elif mark and c not in 'ⲓⲩ' and ('\u2c80' <= c <= '\u2cff' or '\u03e2' <= c <= '\u03ef'):
            out.append(('e', i, 's'))
        i = j
    return out

def stressed(lex, d):
    """語（まとまりの最後の語）の綴りから、強勢のある核の番号を返す。決められなければ None と理由"""
    plain = strip_marks(lex)
    if not plain: return None, 'empty'
    at = sacred(lex)
    if at is not None:
        k = [i for i, x in enumerate(nuclei(lex, d)) if x[1] == at]
        if k: return k[0], 'sacred'
    if re.search('[\ufe24-\ufe26\u0305]|\u2ce6', lex): return None, 'abbr'          # 聖名の略記
    if plain in CLITIC[d] or plain in SKIP: return None, 'clitic'
    if plain not in NATIVE and (plain in GREEK or plain in NAMES or any(plain.startswith(p) and len(plain) - len(p) >= 4 and (plain[len(p):] in GREEK or plain[len(p):] in NAMES) for p in PRE)
                                or any(plain[k:] in GREEK for k in range(1, len(plain) - 5))):          # 長いギリシア語の語が後ろにある（ⲧⲛ̄ⲡⲓⲥⲧⲉⲩⲉ）
        return None, 'greek'
    if re.search('[ⲅⲇⲍⲝⲯ]', plain) or re.search('(?<![ⲁⲉⲏⲟ])ⲩ', plain): return None, 'foreign'
    ns = nuclei(lex, d)
    if not ns: return None, 'novowel'
    cues = []
    for k, (cls, pos, kind) in enumerate(ns):
        if kind in 'ⲏⲟⲱ':
            if cues and ns[k - 1][2] == kind and ns[k - 1][1] == pos - 1: continue      # 重ね書きは一か所と数える
            cues.append(k)
    if len(cues) == 1: return cues[0], 'cue'
    if len(cues) > 1: return None, 'multi'
    dbl = [k for k in range(len(ns) - 1) if ns[k][2] in 'ⲁⲉ' and ns[k + 1][2] == ns[k][2] and ns[k + 1][1] == ns[k][1] + 1]
    if len(dbl) == 1: return dbl[0], 'double'
    cand = [k for k, x in enumerate(ns) if x[2] in ('ⲁ', 'ⲉ', 'ⲓ', 'u')]
    if plain in FINAL_E: return cand[-1], 'final-e'
    last = ns[-1]; endv = last[1] >= len(unicodedata.normalize('NFD', lex).rstrip('̀̄̅')) - 1
    more = len(cand) > 1 or any(x[2] == 's' for x in ns[:-1])                          # 語末の母音のほかに、音節がある
    if more and endv and last[2] == 'ⲓ': cand = cand[:-1]                      # 語末の ⲓ・ϯ（ボハイラ方言の語）
    elif more and endv and last[2] == 'ⲉ':
        if d == 'b': return None, 'final-e?'                                           # ボハイラ版の中の -ⲉ の語は、どちらの方言の語か分からないので付けない
        cand = cand[:-1]
    if len(cand) > 2: return None, 'long'                                                # 切り方の分からない長いまとまり
    if cand: return cand[-1], 'rule'
    syl = [k for k, x in enumerate(ns) if x[2] == 's']
    if syl and len(plain) >= 3: return syl[-1], 'syllabic'
    return None, 'novowel'

def pick(parts, d):
    """まとまりを - と ⸗ で切った並び [(語形, 後ろの記号)] から、強勢を担う語の番号を返す"""
    best = None
    for k, (w, after) in enumerate(parts):
        before = parts[k - 1][1] if k else ''
        if before == '⸗' and after != '-' and strip_marks(w) in SUFFIX_STRESSED: best = k; continue
        if after == '-' or before == '⸗' or not w: continue
        if after == '⸗' and k + 1 < len(parts) and parts[k + 1][1] == '-': continue      # 活用の基（ⲁ⸗ϥ-）
        if after == '⸗' and strip_marks(w) in BASES: continue
        best = k
    return best

def tokens(rk):
    """カナの HTML を、小さい字（<i class="kc">…</i>）と一字ずつに分ける"""
    return re.findall(r'<i class="kc">.*?</i>|<[^>]+>|.', rk, flags=re.S)

def morae(tok):
    """強勢を担えるカナ（大きい字）の並び。(段, 始まり, 終わり)"""
    out = []; i = 0
    while i < len(tok):
        c = tok[i]
        if len(c) == 1 and kata(c) in KCLS and kata(c) not in SMALL:
            j = i + 1; cls = KCLS[kata(c)]
            while j < len(tok) and len(tok[j]) == 1 and kata(tok[j]) in SMALL: cls = KCLS[kata(tok[j])]; j += 1      # ひらがなの小さい字も（すぃ）
            out.append((cls, i, j)); i = j
        else: i += 1
    return out

def align(a, b):
    """段の並び a（綴り）と b（カナ）を対応づけ、a の各要素に当たる b の番号（無ければ None）を返す"""
    n, m = len(a), len(b); D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = i
    for j in range(1, m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 2))
    res = [None] * n; i, j = n, m
    while i > 0 and j > 0:
        if D[i][j] == D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 2):
            if a[i - 1] == b[j - 1]: res[i - 1] = j - 1
            i -= 1; j -= 1
        elif D[i][j] == D[i - 1][j] + 1: i -= 1
        else: j -= 1
    return res

import os
WHY = set(os.environ.get('AC_WHY', '').split(',')) - {''}
# 読みの一単位。中に別の単位（<span>）を含まない形に限る：もとの本文には、読みが二重に付いている箇所（単語欄や解答欄。表示のときに rs.js が一重に戻す）があり、
# ゆるい形（.*?）で取ると、外側の単位が内側の単位の頭まで呑みこんで、実際に表示される内側の単位に印が付かなかった（2026-12-11）。
_IN = r'(?:[^<]|<i class="kc">|</i>|<sup class="dg">|</sup>)*'
UNIT = re.compile(r'<span class="rt" aria-hidden="true"><span class="rl">([^<]*)</span><span class="rk">(' + _IN + r')</span></span><span class="rw">(?:<span class="w0">)?(' + _IN + r')</span>(?:<span class="w1">(' + _IN + r')</span>)?')
TAG = re.compile(r'<[^>]+>')

def mark(t, d, stats=None):
    """ページ全体の読みに印を付ける。語彙のデータ（<script id="data">）には触れない"""
    a = t.find('<script id="data"'); head, tail = (t[:a], t[a:]) if a >= 0 else (t, '')
    ms = list(UNIT.finditer(head)); st = stats if stats is not None else {}
    def joiner_after(m):
        x = head[m.end():m.end() + 40]; x = re.sub(r'^(?:</span>)+', '', x); return x[:1] if x[:1] in '-⸗' else ''
    def joiner_before(m):
        k = head.rfind('<span class="rb', 0, m.start()); W = '<span class="copt" lang="cop">'
        while k > 0 and head.endswith(W, 0, k): k -= len(W)      # ⸗ や - が、コプト語の外枠の前に書いてある（⸗ⲓ、-ϥ と一つだけ挙げる所）
        return head[k - 1:k] if k > 0 and head[k - 1:k] in '-⸗' else ''
    info = [(joiner_before(m), joiner_after(m)) for m in ms]
    out = []; pos = 0
    for n, m in enumerate(ms):
        rk, w0, w1 = m.group(2), TAG.sub('', m.group(3)).replace('†', ''), m.group(4)
        before, after = info[n]; why = None; lex = None; off = 0
        if 'class="ac"' in rk: continue
        raw = w0; w0 = w0.replace('-', '').replace('⸗', '').replace('|', '')
        seg = TAG.sub('', w1).replace('†', '').replace('|', '').strip() if w1 is not None else raw.replace('|', '')
        ex = expand(raw, d)
        if ex:                                                   # 聖名の略記：略さない形で位置を決める
            w0 = ex[0] + ex[1]
            if after == '-': why = 'bound'
            else: lex = ex[1]; off = len(unicodedata.normalize('NFD', ex[0]))
        elif ' ' in seg: why = 'phrase'
        else:
            parts = []; cur = ''
            for c in seg:
                if c in '-⸗': parts.append((cur, c)); cur = ''
                else: cur += c
            parts.append((cur, ''))
            single = len(parts) == 1
            if ''.join(p for p, _ in parts) != w0: why = 'segmismatch'
            elif single:
                nxt = info[n + 1] if n + 1 < len(ms) else ('', '')
                if before == '⸗' and after != '-' and strip_marks(w0) in SUFFIX_STRESSED: lex = w0
                elif after == '-' or before == '⸗': why = 'bound'
                elif after == '⸗' and nxt[0] == '⸗' and nxt[1] == '-': why = 'bound'
                else: lex = w0
            else:
                if parts[-1][0] == '' and len(parts) > 1 and parts[-2][1] == '⸗': parts = parts[:-1] + [('', '')]
                k = pick(parts, d) if after != '-' else None      # 後ろにハイフンが続く人称つきの形（ⲛ̄ⲧⲁ⸗ϥ-ⲉⲓ の ⲛ̄ⲧⲁ⸗ϥ）は、次の語に付く（2026-12-12）
                if k is None: why = 'bound'
                else: lex = parts[k][0]; off = len(unicodedata.normalize('NFD', ''.join(p for p, _ in parts[:k])))
            if lex and w1 is not None and sacred(lex) is None:
                gp = re.search(r'<span class="gp">(.*?)</span>', head[m.end():m.end() + 900], re.S)
                if gp and re.fullmatch(r'[ァ-ヶー・＝]{3,}', TAG.sub('', gp.group(1)).split('-')[-1].split('・')[-1] or 'x'): why = 'name'; lex = None
        k = None
        if lex is not None:
            k, why = stressed(lex, d)
        if k is not None:
            tok = tokens(rk); mo = morae(tok)
            for ecls in (None, 'e' if d == 'b' else 'i'):          # ⲏ の段：まずページの方言の読み方で。対応が取れなければ、もう一方の方言の語とみて、その読み方で
                ns = nuclei(w0, d, ecls); ln = nuclei(lex, d, ecls); target = ln[k][1] + off if k < len(ln) else -1
                idx = [i for i, x in enumerate(ns) if x[1] == target]
                al = align([x[0] for x in ns], [x[0] for x in mo]) if idx else None
                if al and al[idx[0]] is not None: break
                if 'ⲏ' not in w0: break
            if al and al[idx[0]] is not None:
                _, i0, i1 = mo[al[idx[0]]]
                rk2 = ''.join(tok[:i0]) + '<b class="ac">' + ''.join(tok[i0:i1]) + '</b>' + ''.join(tok[i1:])
                s0 = m.start(2); out.append(head[pos:s0] + rk2); pos = m.end(2)
                if stats is not None: st.setdefault('_log', []).append((why, lex, ''.join(tok[:i0]) + '[' + ''.join(tok[i0:i1]) + ']' + ''.join(tok[i1:])))
            else: why = 'noalign'
        st[why] = st.get(why, 0) + 1
        if WHY and strip_marks(raw) in WHY: print('WHY', raw, why, repr(before), repr(after), TAG.sub('', head[max(0, m.start() - 200):m.start()])[-40:].replace('\n', ' '))
        if why == 'noalign' and stats is not None: st.setdefault('_noalign', []).append((w0, TAG.sub('', rk)))
    out.append(head[pos:])
    return ''.join(out) + tail

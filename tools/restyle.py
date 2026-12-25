# -*- coding: utf-8 -*-
"""もとのページ（src/base/ の sahidic.html / bohairic.html）に、表示の改良と追加を重ねる。

    python3 tools/restyle.py BASE_DIR OUT_DIR        ふだんは tools/build.sh から呼ぶ（BASE_DIR は src/base）

src/base/ ははじめ、コミット 2003160 のページと同じものだった。本文の誤りは src/base/ を直接直す。
同じ入力からは同じ出力ができる。重ねる内容：
  - tools/rs.css   読みやすさの層（文字の大きさ、例文・講読本文・クイズの体裁）
  - tools/rs.js    課を開いたときの DOM の組み直し（例文ブロック、節ごとの訳、語の分析）
  - tools/kana_s.py サイード方言のカタカナ（重ね書きの母音、ⲃ、ⲟⲟⲩ）
"""
import re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kana_s, kana_b, rb, ang, add2
import unicodedata

UNIT = re.compile(r'(<span class="rt" aria-hidden="true"><span class="rl">.*?</span><span class="rk">)(.*?)(</span></span><span class="rw">)(.*?)(</span></span>)', re.S)

def one(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:70])
    return t.replace(a, b)

def word_of(rw):
    m = re.search(r'<span class="w0">(.*?)</span>', rw)
    return re.sub(r'<[^>]+>', '', m.group(1) if m else rw)

HEAD = re.compile(r'(<span class="rt" aria-hidden="true"><span class="rl">)([^<]*)(</span><span class="rk">)(.*?)(</span></span><span class="rw">)', re.S)
def word_at(t, e):
    """読みの頭（HEAD）のすぐ後ろ（位置 e）にある語。練習の解答では、読みの一単位の中に、もう一組の読み（語全体と、区切った形）が入れ子になっている
    （外側の読みが画面に出る）。UNIT はその形を一単位として取れないので、ⲏ の読み替えには HEAD と word_at を使う"""
    if t.startswith('<span class="w0">', e): e += 17
    if t.startswith('<span class="copt"', e):
        m = HEAD.search(t, e, e + 900)
        return word_at(t, m.end()) if m else ''
    return re.sub(r'<[^>]+>', '', t[e:t.find('</span>', e)])

RK = re.compile(r'(<span class="rk">)(.*?)(</span></span><span class="rw">)', re.S)
COPT = re.compile('[\u2c80-\u2cff\u03e2-\u03ef][\u2c80-\u2cff\u03e2-\u03ef\u0300-\u036f\ufe24-\ufe26⸗]*')

W1 = re.compile(r'<span class="w0">[^<]*</span><span class="w1">([^<]*)</span>')

def regloss(t, w0, old_w1, new_w1, gl, gp=None, nodot=False, after=None, count=None):
    """グロスの付いた語（w0）のうち、区切りが old_w1 のものの区切りとグロスを付け直す。after は直後に続く文字列の条件"""
    unit = re.compile(r'(<span class="rb g[^"]*"><span class="rbi"><span class="rt" aria-hidden="true"><span class="rl">[^<]*</span><span class="rk">)((?:[^<]|<i class="kc">[^<]*</i>)*)'
                      r'(</span></span><span class="rw"><span class="w0">' + re.escape(w0) + r'</span><span class="w1">)' + re.escape(old_w1) +
                      r'(</span></span></span>)<span class="gl">(?:[^<]|<i class="sc">[^<]*</i>)*</span>(?:<span class="gp">[^<]*</span>)?(</span>)' + (r'(?=' + after + ')' if after else ''))
    def f(m):
        k = m.group(2).replace('・', '') if nodot else m.group(2)   # 一語になるならカナの中黒も外す
        return m.group(1) + k + m.group(3) + new_w1 + m.group(4) + '<span class="gl">' + gl + '</span>' + ('<span class="gp">' + gp + '</span>' if gp else '') + m.group(5)
    t, k = unit.subn(f, t)
    assert count is None or k == count, (w0, k)
    return t
def kana_sahidic(t):
    stat = {'units': 0, 'changed': 0, 'problems': []}
    def f(m):
        w = COPT.search(t, m.end(), m.end() + 1500); stat['units'] += 1
        if not w: stat['problems'].append(('noword', m.group(2))); return m.group(0)
        w = w.group(0); sg = W1.match(t, m.end())
        k2, st = kana_s.patch(w, m.group(2), sg.group(1) if sg else None)
        if st[0] in ('ambiguous', 'nomatch') or st[1].startswith('count'): stat['problems'].append((w, m.group(2), st))
        if k2 != m.group(2): stat['changed'] += 1
        return m.group(1) + k2 + m.group(3)
    t = RK.sub(f, t)
    # 語彙データ（クイズ・フラッシュカード）
    m = re.search(r'(<script id="data" type="application/json">)(.*?)(</script>)', t, re.S)
    D = json.loads(m.group(2)); n = 0
    def fix(item):
        nonlocal n
        if '　' in item.get('m', ''):
            lat, kana = item['m'].split('　', 1); k2, st = kana_s.patch(item['h'], kana)
            if st[0] in ('ambiguous', 'nomatch') or st[1].startswith('count'): stat['problems'].append((item['h'], kana, st))
            if k2 != kana: item['m'] = lat + '　' + k2; n += 1
    for it in D['deck']: fix(it)
    for me in D['meta']:
        for it in me.get('quiz', []): fix(it)
    t = t[:m.start(2)] + json.dumps(D, ensure_ascii=False) + t[m.end(2):]
    stat['data'] = n
    # 説明文の中のカタカナ
    C = lambda s: '<span class="copt" lang="cop"><span class="rb"><span class="rw">%s</span></span></span>' % s
    t = one(t, 'サイード方言の特徴です。授業では長く伸ばして読みます：',
            'サイード方言の特徴です。音価には、長い母音を示すとする説と、母音の後の声門の閉鎖を示すとする説があります（文法1）。この教材のカタカナは、どちらの説でも読めるように、二つ目の母音字もそのまま書きます：')
    t = one(t, '「マーウ」、', '「マアウ」、')
    t = one(t, '「ショープ」、', '「ショオプ」、')
    t = one(t, '「ワーブ」。音価には、母音の後の声門の閉鎖を示すとする説と、長い母音を示すとする説があります（文法1）。',
            '「ワアヴ」、' + C('ⲟⲩⲏⲏⲃ') + '「ウェーエヴ」。長音説では母音を伸ばして読み、声門閉鎖音説では二つの母音字の間を切って読みます。')
    i = t.index('<strong>二重母音</strong>'); j = t.index('</li>', i)
    seg = t[i:j]; k = seg.index('ⲟⲟⲩ'); k2 = seg.index('「オーウ」', k)
    seg = seg[:k2] + '「オウ」' + seg[k2 + len('「オーウ」'):]
    seg += ' ' + C('ⲟⲟⲩ') + ' は ' + C('ⲟ') + ' と ' + C('ⲟⲩ') + '（w）の組み合わせなので、重ね書きの母音とは扱わず「オウ」と書きます（' + C('ⲙⲟⲟⲩ') + ' モウ「水」、' + C('ϩⲟⲟⲩ') + ' ホウ「日」）。'
    t = t[:i] + seg + t[j:]
    # 縮約した不定冠詞 ⲩ-（ⲉ-ⲩ-ⲣⲱⲙⲉ エ-ウ-ローメ）と、ⲉ の後で ⲩ と書く ⲟⲩ の読み（ウ）
    RB = lambda lat, kana, w: '<span class="rb"><span class="rt" aria-hidden="true"><span class="rl">%s</span><span class="rk">%s</span></span><span class="rw">%s</span></span>' % (lat, kana, w)
    t = one(t, RB('urôme', 'イローメ', 'ⲩⲣⲱⲙⲉ'), RB('u', 'ウ', 'ⲩ') + '-' + RB('rôme', 'ローメ', 'ⲣⲱⲙⲉ'))
    t = one(t, RB('unoute', 'イヌーテ', 'ⲩⲛⲟⲩⲧⲉ'), RB('u', 'ウ', 'ⲩ') + '-' + RB('noute', 'ヌーテ', 'ⲛⲟⲩⲧⲉ'))
    t = one(t, RB('ušê', 'イシェー', 'ⲩϣⲏ'), RB('ušê', 'ウシェー', 'ⲩϣⲏ'))
    t = one(t, RB('uən', 'イエン', 'ⲩⲛ̄'), RB('uən', 'ウエン', 'ⲩⲛ̄'), 16)
    # 解答の中の ϫⲟⲟⲩ（ϫⲟⲟ⸗ⲩ「それらを言う」）は語幹の重ね書き＋⸗ⲩ。ϫⲟⲟⲩ「送る」（ジョウ）と区別する
    # 一語の ⲟⲩⲇⲉ が ⲟⲩ-ⲇⲉ と区切られていた／ⲛ̄ϩⲏⲧ「私の中に」が「の-心」と分析されていた
    t = regloss(t, 'ⲟⲩⲇⲉ', 'ⲟⲩ-ⲇⲉ', 'ⲟⲩⲇⲉ', '〜もない', nodot=True, count=5)
    t = regloss(t, 'ⲛ̄ϩⲏⲧ', 'ⲛ̄-ϩⲏⲧ', 'ⲛ̄ϩⲏⲧ', '中に=1<i class="sc">sg</i>', '中に・私', nodot=True, after='</span>「私の中に」', count=1)
    # ⲛⲁⲩ「見る」が ⲛⲁ⸗ⲩ「彼らに」と分析されていた箇所（語彙の提示・練習・図・命令形の表・解答）を直す
    bad = ('<span class="rw"><span class="w0">ⲛⲁⲩ</span><span class="w1">ⲛⲁ⸗ⲩ</span></span></span>'
           '<span class="gl"><i class="sc">dat</i>=3<i class="sc">pl</i></span><span class="gp">に・彼ら</span></span>')
    good = '<span class="rw"><span class="w0">ⲛⲁⲩ</span><span class="w1">ⲛⲁⲩ</span></span></span><span class="gl">見る</span></span>'
    see = re.compile(re.escape(bad) + r'(?=</span>「見る」|</span></td>\n<td>nau</td>|</span> を完了形で全人称に活用せよ|</span></span><small>見る</small>'
                     r'|</span></span><span class="w1"><span class="copt"|</span></span></span></span><span class="gl">見る</span>'
                     r'|</span></td>\n<td>(?:(?!</tr>).){0,900}見なさい)', re.S)
    t, k = see.subn(good, t); assert k == 9, k
    pat = re.compile(r'((?:<span class="rl">čoou</span><span class="rk">ジョウ</span>.{0,160}?){1,2})(?=ϫⲟⲟⲩ</span>(?:</span>)+ の ⸗)', re.S)
    t, k = pat.subn(lambda m: m.group(1).replace('ジョウ', 'ジョオウ'), t); assert k == 2, k
    t = one(t, 'ジョイス、マーウ、ヘン', 'ジョイス、マアウ、ヘン', 2)
    t = one(t, 'カタカナは現在の教会発音（ギリシア式ボハイラ）です。カタカナでは、ⲏ・ⲱ・重ね書きの母音・強勢のある ⲟⲩ を長音符で、母音を伴わない子音を小さい字で、形態素の境界を中黒で示します。再建音・古式発音との違いは第1課の補説にまとめています。',
            'カタカナは大学の授業で使われる読み方です。カタカナでは、ⲏ・ⲱ・強勢のある ⲟⲩ を長音符で示します。重ね書きの母音は、長音説でも声門閉鎖音説でも読めるように、二つ目の母音字もそのまま書きます（ⲙⲁⲁⲩ マアウ）。母音を伴わない子音は小さい字で、形態素の境界は中黒で示します。')
    if kana_s.B2V:
        t = one(t, '授業では「ブ」。実際には摩擦音 [β] に近かったと考えられる', 'カタカナでは「ヴ」行で書く。摩擦音 [β] に近かったと考えられる。[b] と読む流儀もある')
    t = one(t, '後者を採ります。授業では長く伸ばして読みます。',
            '後者を採ります。この教材のカタカナは、どちらの説でも読めるように、二つ目の母音字もそのまま書きます（' + C('ⲙⲁⲁⲩ') + ' マアウ、' + C('ϣⲟⲟⲡ') + ' ショオプ）。')
    return t, stat

TAGS = re.compile(r'<[^>]+>')
BLOCK = re.compile(r'</?(?:li|p|td|th|tr|div|h[1-6]|blockquote|ul|ol|table)\b[^>]*>')
def plain_before(t, pos, n=46):
    """その位置の前にある地の文（読み・グロス・区切った形とタグを除く）の終わりの n 字。段落・箇条・表の欄の境は改行にする"""
    x = t[max(0, pos - 9000):pos]
    x = re.sub(r'<span class="rt" aria-hidden="true">.{0,300}?</span></span>', '', x, flags=re.S)
    x = re.sub(r'<span class="(?:gl|gp|w1)">.{0,300}?</span>', '', x, flags=re.S)
    x = BLOCK.sub('\n', x)
    return TAGS.sub('', x)[-n:]
def column_header(t, pos):
    """その位置が表の中なら、その欄の見出し"""
    a = t.rfind('<table', 0, pos); e = t.rfind('</table>', 0, pos)
    if a < 0 or e > a: return ''
    tr = t.rfind('<tr', a, pos); col = len(re.findall(r'<t[dh][ >]', t[tr:pos])) - 1
    he = t.find('</thead>', a)
    hs = re.findall(r'<th[^>]*>(.*?)</th>', t[a:he], flags=re.S) if he > 0 else []
    return TAGS.sub('', hs[col]) if 0 <= col < len(hs) else ''
def dialect_of(t, pos, w, home):
    """読みの一単位（位置 pos、語 w）が、どちらの方言の語か。home はページの方言。
    上線があればサイード方言、ジンキムか ϧ があればボハイラ方言。無ければ、表の欄の見出し、すぐ前の地の文の「サイード」「ボハイラ」で決める。
    どれも無ければ、ページの方言（2026-12-13。ⲏ のカナを方言で書き分けるために作った。見分けた語の一覧は、作り直しのときに ETA_SHOW=1 で出る）"""
    nf = unicodedata.normalize('NFD', w)
    if '\u0304' in nf: return 's'
    if '\u0300' in nf or 'ϧ' in w: return 'b'
    h = column_header(t, pos)
    if 'サイード' in h and 'ボハイラ' not in h: return 's'
    if 'ボハイラ' in h and 'サイード' not in h: return 'b'
    ctx = plain_before(t, pos, 150); ctx = ctx[max(ctx.rfind('。'), ctx.rfind('\n'), 0):]
    m = None
    for m in re.finditer(r'(サイード|ボハイラ)方言(?:の[^、。]{0,12})?を(?:サイード|ボハイラ)方言に', ctx): pass
    if m and not re.search('サイード|ボハイラ', ctx[m.end():]): return 's' if m.group(1) == 'サイード' else 'b'      # 「ボハイラ方言の語をサイード方言に直せ：…」
    i, j = ctx.rfind('サイード'), ctx.rfind('ボハイラ')
    if i > j: return 's'
    if j > i: return 'b'
    return home

def eta_audit(t, home):
    """ⲏ のある語のうち、方言の見分けに迷いうるもの（もう一方の方言の語と見たもの、前後にもう一方の方言の名があるもの）を並べる（ETA_SHOW=2）"""
    a = t.find('<script id="data"'); oth = 'サイード' if home == 'b' else 'ボハイラ'
    for m in HEAD.finditer(t):
        if m.start() > a: break
        w = word_at(t, m.end())
        if 'ⲏ' not in w: continue
        d = dialect_of(t, m.start(), w, home); h = column_header(t, m.start()); ctx = plain_before(t, m.start(), 150)
        ctx = ctx[max(ctx.rfind('。'), ctx.rfind('\n'), 0):]
        if d != home or oth in ctx or oth in h:
            k = t.rfind('<section class="view', 0, m.start()); sid = re.search(r'id="([^"]+)"', t[k:k + 90]).group(1)
            print('   %s %-5s %s %s ｜%s｜ %s' % (d, sid, w, TAGS.sub('', m.group(4)), h, ctx[-70:].strip()))

def eta_data(t, st):
    """語彙データ（単語カードとクイズ）の読み"""
    m = re.search(r'(<script id="data" type="application/json">)(.*?)(</script>)', t, re.S)
    D = json.loads(m.group(2))
    def fix(item):
        if 'ⲏ' in item.get('h', '') and '　' in item.get('m', ''):
            lat, kana = item['m'].split('　', 1); k2, s = kana_b.eta(item['h'], kana); st[s] = st.get(s, 0) + 1
            if k2 != kana: item['m'] = lat + '　' + k2; st['data'] = st.get('data', 0) + 1
    for it in D['deck']: fix(it)
    for me in D['meta']:
        for it in me.get('quiz', []): fix(it)
    return t[:m.start(2)] + json.dumps(D, ensure_ascii=False) + t[m.end(2):]

def eta_text(t):
    """ⲏ を「イー」と書くことにした（2026-12-13）のに合わせて、ボハイラ方言版の説明文を書き換える。読みの単位の中は、もう変えてある"""
    U = r'.{0,420}?</span></span></span>'                                # 読みの付いた一語
    C = add2.C
    def sub1(pat, rep, t):
        t, k = re.subn(pat, rep, t, flags=re.S); assert k == 1, (k, pat[:50]); return t
    # 第1課 A：字の表
    t = one(t, '<td>教会発音では「エー」。「イー」に近く発音されることもある</td>', '<td>教会の読み方では「イー」。古典サイード方言の授業では「エー」</td>')
    # 第1課 B：ⲏ の読み方
    t = sub1(r'( の読み方</strong>：' + U + r') は「エー」と読みます（(' + U + r') シェーリ、(' + U + r') ヘート）。ただし、教会では現代ギリシア語の η にならって「イー」に近く発音されることもあり（シーリ、ヒート）、朗唱者や地域によって揺れます。本書のカタカナは「エー」で統一します。</li>',
             lambda m: (m.group(1) + ' は「イー」と読みます（' + m.group(2) + ' シーリ、' + m.group(3) + ' ヒート）。1850年代の改革で、現代ギリシア語の η の読み方に合わせて定まった音です（Peust §5.5.6）。'
                        '古典サイード方言を大学の授業で読むときは、同じ字を「エー」と読みます（シェーリ、ヘート）。本書のカタカナは「イー」で統一します。転写（ラテン文字）は、文字に即して ê と書きます。'
                        + C('ⲏⲓ') + ' は、二つをまとめて「イー」と書きます（' + C('ⲛⲏⲓ') + ' ニー、' + C('ⲡⲓ-ⲏⲓ') + ' ピ・イー）。語頭や母音の後の ' + C('ⲓⲏ') + ' も同じです（' + C('ⲓⲏⲥⲟⲩⲥ') + ' イースース）。</li>'), t)
    # 第1課 B：カタカナの書き方
    t = sub1(r'(長音符を付けるのは、強勢のある ' + U + r')（エー）、(' + U + r'（オー）、' + U + r'（ウー）だけです（' + U + r') シェーリ、',
             lambda m: m.group(1) + '（イー）、' + m.group(2) + ' シーリ、', t)
    # 第1課 C：三つの発音の表
    t = one(t, '<td>ē（エー）。ī（イー）に近く発音されることもある</td>', '<td>ī（イー）</td>')
    t = one(t, '<td>shēri シェーリ（shīri シーリに近いことも）</td>', '<td>shīri シーリ</td>')
    # 文法22：ボハイラ方言の綴りは ⲇⲓⲕⲉⲟⲥⲩⲛⲏ、ϩⲓⲣⲏⲛⲏ（新約 5 節・83 節、典礼書 52 行・612 行。ⲇⲓⲕⲁⲓⲟⲥⲩⲛⲏ・ⲉⲓⲣⲏⲛⲏ は、どちらにも無い。2026-12-13）
    unit = lambda lat, kana, w: ('<span class="copt" lang="cop"><span class="rb"><span class="rt" aria-hidden="true"><span class="rl">%s</span><span class="rk">%s</span></span>'
                                 '<span class="rw">%s</span></span></span>' % (lat, kana, w))
    t = sub1(r'(抽象的な概念（)<span class="copt" lang="cop"><span class="rb"><span class="rt" aria-hidden="true"><span class="rl">dikaiosunê</span>' + U
             + r'、<span class="copt" lang="cop"><span class="rb"><span class="rt" aria-hidden="true"><span class="rl">eirênê</span>' + U + '、',
             lambda m: m.group(1) + unit('dikeosunê', 'ディケオスィニ', 'ⲇⲓⲕⲉⲟⲥⲩⲛⲏ') + '、' + unit('hirênê', 'ヒリーニ', 'ϩⲓⲣⲏⲛⲏ') + '、', t)
    return t

def kana_bohairic(t, spage=None):
    """1. ボハイラ方言版に引用されているサイード方言の語形を、サイード方言版の読みにそろえる。
    2. ⲏ を「イー」と書く（教会ボハイラ方言の読み。2026-12-13、宮川さんの指示。tools/kana_b.py）。引用されているサイード方言の語は「エー」のまま。"""
    fixes = {('ⲗⲁⲁⲩ', 'ラア<i class="kc">ヴ</i>'): 'ラアウ', ('ⲡⲏⲓ', 'ペーイ'): 'プ・エーイ', ('ⲧⲁⲁ⸗ⲩ', 'タア<i class="kc">ヴ</i>'): 'タアウ', ('ⲏⲏ', 'エエー'): 'エーエ'}
    n = [0]; st = {}; other = []
    def f(m):
        key = (word_of(m.group(4)), m.group(2))
        if key in fixes: n[0] += 1; return m.group(1) + fixes[key] + m.group(3) + m.group(4) + m.group(5)
        return m.group(0)
    t = UNIT.sub(f, t)
    a = t.find('<script id="data"')
    slex = {}                                                            # サイード方言版の読み（kana_sahidic を通した後のもの）
    if spage:
        ks = spage.find('<script id="data"')
        for m in HEAD.finditer(spage):
            if m.start() > ks: break
            w = word_at(spage, m.end())
            if 'ⲏ' in w and w not in slex and dialect_of(spage, m.start(), w, 's') == 's': slex[w] = (m.group(2), m.group(4))
    def g(m):
        if m.start() > a: return m.group(0)
        w = word_at(t, m.end())
        if 'ⲏ' not in w: return m.group(0)
        if dialect_of(t, m.start(), w, 'b') == 's':
            other.append(w); w = w if w in slex else (w + '†' if w + '†' in slex else w.replace('†', ''))
            if w in slex and slex[w] != (m.group(2), m.group(4)):          # 引用されているサイード方言の語は、サイード方言版の読みで
                st['sahidic-reading'] = st.get('sahidic-reading', 0) + 1
                return m.group(1) + slex[w][0] + m.group(3) + slex[w][1] + m.group(5)
            return m.group(0)
        k2, s = kana_b.eta(w, m.group(4)); st[s] = st.get(s, 0) + 1
        if s == 'nomatch': st.setdefault('_bad', []).append((w, TAGS.sub('', m.group(4))))
        return m.group(1) + m.group(2) + m.group(3) + k2 + m.group(5)
    if os.environ.get('ETA_SHOW') == '2': eta_audit(t, 'b')
    t = HEAD.sub(g, t)
    t = eta_data(t, st)
    t = eta_text(t)
    st['sahidic-words'] = len(other)
    if os.environ.get('ETA_SHOW'): print('  ボハイラ方言版の中のサイード方言の語（ⲏ はエーのまま）:', ' '.join(sorted(set(other))))
    return t, n[0], st

def eta_sahidic(t, bpage):
    """サイード方言版の中のボハイラ方言の語（ⲏ を含むもの）の読みを、教会の読み方にする（2026-12-13）。
    もとの本文では、こうした語にも大学の授業の読み方が付いていた（ⲫⲏ プヘー、ⲑⲏⲛⲟⲩ トヘーヌー）。add2.py 以降で足した語は、はじめから教会の読み方（b(…)）なので、
    それにそろえる：ボハイラ方言版に同じ語形があればその読み、無ければ規則（tools/rb.py）で作り、ⲏ を「イー」にする。カナは、サイード方言版ではカタカナだけで書く。"""
    lex = {}
    for m in HEAD.finditer(bpage):
        w = word_at(bpage, m.end())
        if w not in lex: lex[w] = (m.group(2), m.group(4))
    st = {}; done = []
    a = t.find('<script id="data"')
    def f(m):
        if m.start() > a: return m.group(0)
        w = word_at(t, m.end())
        if 'ⲏ' not in w or dialect_of(t, m.start(), w, 's') != 'b': return m.group(0)
        if w in lex: lat, k = lex[w]
        else: lat, k = rb.latin(w, 'b'), rb.kc(rb.kana(w, 'b'))
        k, s = kana_b.eta(w, k); k = k.translate(rb.KATA); st[s] = st.get(s, 0) + 1; done.append('%s=%s' % (w, TAGS.sub('', k)))
        return m.group(1) + lat + m.group(3) + k + m.group(5)
    if os.environ.get('ETA_SHOW') == '2': eta_audit(t, 's')
    t = HEAD.sub(f, t)
    if os.environ.get('ETA_SHOW'): print('  サイード方言版の中のボハイラ方言の語（教会の読み方にした）:', ' '.join(done))
    return t, st

GLOSS_OLD = '<select id="st-gloss"><option value="all">例文と講読本文</option><option value="text">講読本文のみ</option><option value="off">なし</option></select></div>'
GLOSS_NEW = ('<select id="st-gloss"><option value="all">例文と講読本文</option><option value="every">説明文や表の中にも</option><option value="text">講読本文のみ</option><option value="off">並べない</option></select></div>\n'
             '      <p class="sethint">グロスを並べていない語は、押すと分析（区切り・読み・グロス・略号の意味）が出ます。</p>')

def span_end(t, i):
    """t[i] から始まる <span ...> の閉じタグの直後の位置"""
    d = 0
    for m in re.finditer(r'<(/?)span\b[^>]*>', t[i:]):
        d += -1 if m.group(1) else 1
        if d == 0: return i + m.end()
    raise ValueError

LAB = ('<span class="rb g lab"><span class="rbi"><span class="rt" aria-hidden="true"><span class="rl">転写</span><span class="rk">カナ</span></span>'
       '<span class="rw"><span class="w0"><small>本文</small></span><span class="w1"><small>本文（区切り）</small></span></span></span>'
       '<span class="gl">略号グロス</span><span class="gp">やさしいグロス</span></span> ')
VBAR = ('<div class="vbar" role="group" aria-label="行の表示"><span class="vb-t">表示</span>'
        + ''.join('<button type="button" class="vb" data-k="%s">%s</button>' % kv for kv in
                  [('latin', '転写'), ('kana', 'カナ'), ('seg', '区切り'), ('gl', '略号グロス'), ('gp', 'やさしいグロス')])
        + '<button type="button" class="linkbtn vb-h" data-go="apxC">略号一覧</button></div>')

def guide(t):
    """ホームに「画面の見方」を置く。見本は第5課の最初の例文。"""
    i = t.index('id="l5"'); i = t.index('<h3>例文で確認</h3>', i); i = t.index('<li><span class="copt"', i) + 4
    j = span_end(t, i); copt = t[i:j]; k = t.index('」', j); tr = t[j:k + 1]
    assert tr.startswith('「') and 'class="rb g' in copt
    head = '<span class="copt" lang="cop">'; assert copt.startswith(head)
    sample = head + LAB + copt[len(head):]
    html = ('<h3 class="h-sec">画面の見方</h3>\n<div class="guide">' + VBAR
            + '<div class="guide-ex"><div class="igt-l">' + sample + '</div><div class="igt-t"><b>訳</b>' + tr + '</div></div>'
            '<ul><li>例文と講読本文では、語ごとに「読み・本文・グロス」を縦に並べ、その下に訳を置いています。</li>'
            '<li>上の「表示」のボタンで、行を一つずつ出したり消したりできます。同じボタンが各課の上にもあります。</li>'
            '<li>説明文の中のコプト語には、上にカナの読みだけを小さく添えています。点線の下線つきの語は、押すと分析（区切り・転写・グロス・略号の意味）が出ます。</li>'
            '<li>講読本文は節ごとに区切り、その節の訳をすぐ下に置いています。訳を隠して読む練習は「表示設定」でできます。</li>'
            '<li>クイズは 1〜4 の数字キーでも答えられます。</li></ul></div>\n      ')
    a = '<h3 class="h-sec">復習ツール</h3>'
    return one(t, a, html + a)

def layer(t):
    css = open(os.path.join(HERE, 'rs.css'), encoding='utf-8').read()
    js = open(os.path.join(HERE, 'rs.js'), encoding='utf-8').read()
    i = t.index('<header class="top">'); j = t.rindex('</style>', 0, i)
    t = t[:j] + css + t[j:]
    t = guide(t)
    t = one(t, GLOSS_OLD, GLOSS_NEW)
    t = one(t, '<label for="st-gloss">グロスを付ける範囲</label>', '<label for="st-gloss">グロスを並べる範囲</label>')
    # 説明文の中のルビ（既定はカナだけ）／文字の大きさの既定と上限
    a = '<div class="setrow"><label for="st-seg">'
    t = one(t, a, '<div class="setrow"><label for="st-prose">説明文の中のルビ</label><select id="st-prose"><option value="kana">カナだけ</option><option value="both">転写とカナ</option></select></div>\n      ' + a)
    t = one(t, '<input type="range" id="st-fs" min="14" max="22" step="1">', '<input type="range" id="st-fs" min="14" max="24" step="1">')
    t = one(t, "best:{},last:null,fs:17};", "best:{},last:null,fs:18};")
    t = one(t, "var DEF={skin:'parch',gl:true,gp:true,seg:true,kana:true,latin:true,gloss:'all',tr:'show',fs:17,cs:'1',rs:'1'};",
            "var DEF={skin:'papyrus',gl:true,gp:true,seg:true,kana:true,latin:true,gloss:'all',tr:'show',fs:18,cs:'1',rs:'1',prose:'kana'};")
    t = one(t, "if(S.fs===16) S.fs=17;", "if(S.fs===16) S.fs=17;\nif(S.rsv!==3){ if(S.fs===17) S.fs=18; S.rsv=3 }")
    # 本体スクリプトへの差し込み
    t = one(t, "function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}",
            "function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}\nwindow.__rs={S:S,apply:function(){applySet()}};")
    t = one(t, "if(byId[id]){dress($(id));", "if(byId[id]){dress($(id)); if(window.__rsEnh) window.__rsEnh($(id));")
    t = one(t, "R.setAttribute('data-gloss',S.gloss);", "R.setAttribute('data-gloss',S.gloss==='all'?'ex':S.gloss==='every'?'all':S.gloss);")
    t = one(t, "$('st-rs').value=S.rs; save();", "$('st-rs').value=S.rs; save(); if(window.__rsSync) window.__rsSync();")
    t = one(t, "het.textContent=q.h; fb.textContent='';", "het.textContent=q.h; fb.textContent=''; fb.className='q-fb';")
    t = one(t, "if(r===q.r){score++; fb.textContent=", "if(r===q.r){score++; fb.className='q-fb ok'; fb.textContent=")
    t = one(t, "else{b.classList.add('wrong'); fb.textContent=", "else{b.classList.add('wrong'); fb.className='q-fb ng'; fb.textContent=")
    # 上の帯の題：狭い画面で折り返す位置を決めておく
    for old, new in (('基礎コプト語古典サイード方言文法入門', '基礎コプト語<wbr>古典サイード方言<wbr>文法入門'), ('コプト語教会ボハイラ方言入門', 'コプト語教会<wbr>ボハイラ方言<wbr>入門')):
        b = 'id="home-btn" type="button">%s</button>' % old
        if b in t: t = one(t, b, 'id="home-btn" type="button">%s</button>' % new)
        h = '<h1>%s</h1>' % old                    # ホームの大見出しも、同じ切れ目で折り返す（2026-12-13。題名に「古典」が入って、語の途中で折れるようになったため）
        if h in t: t = one(t, h, '<h1>%s</h1>' % new)
    k = t.index('<script>\n(function(){\nvar D=JSON.parse')
    t = t[:k] + '<script>\n' + js + '</script>\n' + t[k:]
    return t

# 活用形の名前：ローマ数字（現在I・完了II・未来III）をやめ、第一現在・第二完了・第三未来と書く
NUM = {'I': '第一', 'II': '第二', 'III': '第三'}
TENSE = re.compile(r'(現在|未来|完了)(III|II|I)(?![A-Za-z])')
def terms(t):
    i = t.index('<header class="top"'); head, t = t[:i], t[i:]
    t = one(t, '「現在I」「完了I」の I は、転換詞の付かない基本の形を指します。II は第二時制（下の「転換」）を指します。未来III だけは別の活用で、I・II とは形の上のつながりがありません。',
            '「第一現在」「第一完了」の「第一」は、転換詞の付かない基本の形を指します。「第二」は第二時制（下の「転換」）を指します。第三未来だけは別の活用で、第一・第二とは形の上のつながりがありません。文法書によっては「現在I」「完了II」「未来III」のようにローマ数字で書きます。')
    t = one(t, 'I と II の番号を付けました。II の形の働きは長くわかりませんでした。ポロツキーが1944年の研究で、II の形は、',
            '第一・第二（I・II）の番号を付けました。第二の形の働きは長くわかりませんでした。ポロツキーが1944年の研究で、第二の形は、')
    keep = '「現在I」「完了II」「未来III」のようにローマ数字で書きます。'
    a, b = t.split(keep)
    n = len(TENSE.findall(a)) + len(TENSE.findall(b))
    f = lambda m: NUM[m.group(2)] + m.group(1)
    t = TENSE.sub(f, a) + keep + TENSE.sub(f, b)
    assert not re.search(r'(現在|未来|完了)\s?[ⅠⅡⅢ]', t)
    return head + t, n

def main(base, out):
    for name in ('sahidic', 'bohairic'):
        t = open(os.path.join(base, name + '.html'), encoding='utf-8').read()
        if name == 'sahidic':
            t, st = kana_sahidic(t); print(name, 'kana units', st['units'], 'changed', st['changed'], 'data', st['data'], 'problems', st['problems'])
            t, st = eta_sahidic(t, open(os.path.join(base, 'bohairic.html'), encoding='utf-8').read()); print(name, 'bohairic words with ⲏ', st)
        else:
            spage, _ = kana_sahidic(open(os.path.join(base, 'sahidic.html'), encoding='utf-8').read())
            t, n, st = kana_bohairic(t, spage); print(name, 'kana fixes', n, ' ⲏ → イー', {k: v for k, v in st.items() if k != '_bad'}, st.get('_bad', ''))
            # 一語の ⲟⲩⲇⲉ が ⲟⲩ-ⲇⲉ と区切られていた／名詞の ϯ-ⲥ̀ⲃⲱ「知恵」が「与える-教え」と分析されていた
            t = regloss(t, 'ⲟⲩⲇⲉ', 'ⲟⲩ-ⲇⲉ', 'ⲟⲩⲇⲉ', '〜もない', nodot=True, count=3)
            t = regloss(t, 'ϯⲥ̀ⲃⲱ', 'ϯ-ⲥ̀ⲃⲱ', 'ϯ-ⲥ̀ⲃⲱ', '<i class="sc">def</i>.<i class="sc">f</i>-教え', 'その-教え', after='</span>「知恵」', count=1)
        t, n = terms(t); print(name, 'tense names', n)
        # 「コースの構成」の表：文法編は28章ある（14章だったころの記述が残っていた）。付録の行も足す
        a = ('<td>文法1〜14</td>\n<td>項目別にまとめた参照用の文法（音と文字、名詞、冠詞、代名詞、数詞、前置詞、修飾、動詞の形、活用、'
             '文の型、否定と疑問、従属節、小辞、語形成）</td>\n</tr>')
        b = ('<td>文法1〜28</td>\n<td>項目別にまとめた参照用の文法。1〜14 は品詞と文の骨組み（音と文字、名詞、冠詞、代名詞、数詞、前置詞、修飾、'
             '動詞の形、活用、文の型、否定と疑問、従属節、小辞、語形成）、15〜28 は個別の主題（名詞文、分裂文と焦点、提示の文、引用、'
             '受け身と使役、比較、借用語、用語の解説、時・場所・数量の表現、呼びかけ、条件文、転移など）</td>\n</tr>\n'
             '<tr>\n<td>付録</td>\n<td>A〜F</td>\n<td>活用の早見表、練習問題解答、グロスの略号、例文の出典、統語論・意味論・語用論のまとめ、'
             '他の文法書との対応、参考文献</td>\n</tr>')
        assert t.count(a) == 1, (name, t.count(a)); t = t.replace(a, b)
        # 独立代名詞の短い形（ⲁⲛⲅ̄- の類）の説明を書き直す（tools/ang.py）
        t = ang.sahidic(t, regloss) if name == 'sahidic' else ang.bohairic(t)
        # Layton の文法書と照らして抜けていた項目を書き足す（tools/add2.py）
        t, ms, mb = add2.apply(t, 's' if name == 'sahidic' else 'b')
        if os.environ.get('RB_SHOW'):
            for lab, m in (('S', ms), ('B', mb)):
                print(name, lab, 'new readings', len(m)); print('  ' + ' / '.join('%s=%s=%s' % (k, v[0], v[1]) for k, v in m.items()))
        t = layer(t)
        import audio                                        # 2026-12-20　音声（語を押すと読む、例に ▶。tools/audio.py。本文は変えない。かならず最後）
        t = audio.apply(t, 's' if name == 'sahidic' else 'b')
        import l25                                          # 2026-12-22　ボハイラ方言版 第25課（出来上がりの HTML を差し込む。tools/l25.py。audio より後）
        t = l25.apply(t, 's' if name == 'sahidic' else 'b')
        import readings                                     # 2026-12-25　足した講読の課（tools/readings.py）の、課の数を言う所と付録B の解答。l25 より後
        t = readings.finish(t, 's' if name == 'sahidic' else 'b')
        open(os.path.join(out, name + '.html'), 'w', encoding='utf-8').write(t)
        print(name, len(t))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

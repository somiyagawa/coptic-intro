# -*- coding: utf-8 -*-
"""ⲣⲉⲙⲛ̀ⲭⲏⲙⲓ（https://remnqymi.com/ 。リポジトリ https://github.com/pishoyg/coptic ）のデータを引く。
2026-12-15、宮川さんの指示「こちらも参照してください」で足した。

    python3 tools/check/remn.py get                           取ってきて索引を作る（置き場所は ~/.cache/coptic-intro/pishoyg。約 60MB）
    python3 tools/check/remn.py verse B 'Genesis 1:3'          節を引く（方言：B ボハイラ、S サイード、F ファイユーム、A アクミーム、G ギリシア語、E 英語。並べて書ける：BSG）
    python3 tools/check/remn.py find B 'ⲕⲁⲧⲁⲣⲟ' [件数] [書名]   その綴りを含む節を数え、書ごとの数と、はじめの数件を出す（補助記号・大文字小文字・語の切れ目は区別しない。| で「どれか」）
    python3 tools/check/remn.py src Genesis [B]                その書の本文の出どころ（校訂本）と、どの章があるか
    python3 tools/check/remn.py crum 'ⲣⲱⲙⲓ' [B]                Crum『A Coptic Dictionary』の項目（方言の印つきの語形、意味、頁）。方言を書くと、その方言の語形だけを探す
    python3 tools/check/remn.py crum 'ϩⲏⲧ' B drv               その語根の派生語も並べる（Crum のデータでは、派生語の中の語根が `ⲣⲙⲛ..ϩ.` のように略して書いてあるので、
                                                               派生語そのものの綴り〔ⲣⲙⲛϩⲏⲧ〕では当たらない。語根から引いて、派生語の一覧を読む）
    python3 tools/check/remn.py andreas 'ϩⲏⲧ'                  ボハイラ方言・アラビア語の辞書（聖マカリオス修道院の Andreas）の見出し語。現代の教会の辞書なので、
                                                               ここにあることは「教会で使う語」の証拠にはなるが、古い本文に例があることの証拠にはならない

何が入っているか
- 聖書（bible/stshenouda_org）：St. Shenouda the Archimandrite Coptic Society の対訳聖書のデータ。書ごとに、ボハイラ方言・サイード方言・ギリシア語・英語などが節ごとに並ぶ。
  **ボハイラ方言の旧約聖書が、校訂本にもとづいて入っている**（創世記は Peters 1985、ヨブ記は Porcher 1924、詩編は Labib 1897、イザヤ書は Tattam 1852 など。`src` で確かめる）。
  Coptic SCRIPTORIUM にはボハイラ方言の旧約聖書がほとんど無いので、旧約の語形と引用はここで確かめる。
- 辞書（dictionary/marcion_sourceforge_net）：Crum の辞書を Marcion が電子化したもの。語形ごとに方言の印（S、B、A、L、F、O、NH など）が付く。
  「この語形はボハイラ方言の形か」を確かめるのに使う。KELLIA の辞書（tools/check の他の道具）と合わせて見る。

気を付けること
- 聖書の補助記号（ジンキム、上線）は、データの編者が「文法に合わせて」付け直している（各書の出どころの記述 "Diacritical signs modified by editor for grammatical accuracy"）。
  **ジンキムの有無・位置の根拠にはしない。** 語の切れ目も校訂者のもの（`ⲕⲁⲧⲁ ⲣⲟϥ` と `ⲕⲁⲧⲁⲣⲟϥ` は同じ語として探せる）。
- ボハイラ方言の欄があっても、章によっては本文が無い（ヨシュア記は 3・4・23 章だけ、など）。`src` の Availability を見る。
- 新約聖書のボハイラ方言は Horner 1898–1905。コーパス（bohairic.nt）と同じ系統なので、独立の証言にはならない。サイード方言の新約・旧約も、書ごとに出どころが違う（`src`）。
- `< >` は校訂者の補い、`[ ]` は欠損の補い。引用するときは外すか、注で断る。
- このデータは照合に使うだけで、教材のリポジトリには写さない（リポジトリのライセンスは GPL-3.0。本文の出どころは書ごとの校訂本）。
"""
import sys, os, re, json, csv, pickle, subprocess, unicodedata, collections
DIR = os.path.join(os.environ.get('COPTIC_CORPORA') or os.path.expanduser('~/.cache/coptic-intro'), 'pishoyg')
REPO = 'https://github.com/pishoyg/coptic'
PATHS = ['/LICENSE', '/bible/stshenouda_org/data/input/', '/dictionary/marcion_sourceforge_net/data/input/marcion/', '/dictionary/stmacariusmonastery_org/data/output/']
LANG = {'B': 'Bohairic', 'S': 'Sahidic', 'F': 'Fayyumic', 'A': 'Akhmimic', 'G': 'Greek', 'E': 'English', 'O': 'OldBohairic', 'M': 'Mesokemic', 'L': 'Lycopolitan', 'P': 'DialectP'}
NUM = re.compile(r'^\s*(?:\([^)]*\)\s*)+')                    # 節の頭の番号「(ⲅ︦) (3)」

def fold(s):
    """探すための形：補助記号・空白・ハイフン・括弧を外し、小文字にする"""
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c) and not ('︠' <= c <= '︯'))
    return re.sub(r'[\s\-⸗<>\[\](){}.,:;·⳾⁘*]+', '', s).lower()

def get():
    if not os.path.isdir(os.path.join(DIR, '.git')):
        os.makedirs(os.path.dirname(DIR), exist_ok=True)
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--sparse', REPO, DIR], check=True)
    subprocess.run(['git', '-C', DIR, 'sparse-checkout', 'set', '--no-cone'] + PATHS, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(['git', '-C', DIR, 'pull', '-q', '--depth', '1'], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = os.path.join(DIR, 'bible/stshenouda_org/data/input')
    verses = []; src = {}; names = {}
    for f in sorted(os.listdir(base)):
        if not f.endswith('.json'): continue
        book = f[:-5]
        for ch in json.load(open(os.path.join(base, f), encoding='utf-8')):
            for v in ch.get('data', []):
                ref = v.get('verseNumber', '')
                m = re.match(r'^(.*?)\s+(\d+)(?::(\d+))?$', ref)
                if not m: continue                                # 書名だけの行（題）
                names.setdefault(book, m.group(1))
                t = {k: NUM.sub('', v.get(n, '') or '').strip() for k, n in LANG.items()}
                t = {k: x for k, x in t.items() if x}
                if t: verses.append((book, m.group(1), int(m.group(2)), int(m.group(3) or 0), t))
        p = os.path.join(base, 'Sources', book + '_Sources.json')
        if os.path.exists(p):
            s = json.load(open(p, encoding='utf-8')); src[book] = {k: s.get(n, '') for k, n in LANG.items()}
    csv.field_size_limit(10 ** 9)
    crum = []
    mp = os.path.join(DIR, 'dictionary/marcion_sourceforge_net/data/input/marcion')
    for name in ('roots.tsv', 'derivations.tsv'):
        for r in csv.DictReader(open(os.path.join(mp, name), encoding='utf-8'), delimiter='\t'):
            crum.append({'kind': name[:-4], 'key': r.get('key', ''), 'word': r.get('word', ''), 'type': r.get('type', ''), 'en': r.get('en', ''), 'crum': r.get('crum', ''), 'root': r.get('key_word', '')})
    andreas = []
    ap = os.path.join(DIR, 'dictionary/stmacariusmonastery_org/data/output/andreas.json')
    if os.path.exists(ap):
        a = json.load(open(ap, encoding='utf-8'))
        for e in (a.get('data') if isinstance(a, dict) else a) or []:
            plain = lambda side: ' / '.join(x[1] for grp in e.get(side, []) for x in grp if isinstance(x, list) and len(x) > 1)
            andreas.append((plain('FRONT'), plain('BACK')))
    pickle.dump({'verses': verses, 'src': src, 'names': names, 'crum': crum, 'andreas': andreas}, open(os.path.join(DIR, 'remn.pkl'), 'wb'))
    n = collections.Counter(k for v in verses for k in v[4])
    print('remnqymi（pishoyg/coptic）: 節 %d（B %d、S %d、F %d、A %d）、Crum の項目 %d、Andreas の見出し %d' % (len(verses), n['B'], n['S'], n['F'], n['A'], len(crum), len(andreas)))

def load():
    p = os.path.join(DIR, 'remn.pkl')
    if not os.path.exists(p): sys.exit('データがありません。先に python3 tools/check/remn.py get（または bash tools/check/corpora.sh）')
    return pickle.load(open(p, 'rb'))

def books(d, q):
    """書名（ファイルの名、または節の番号に使う短い名）の一部から書を選ぶ"""
    q = q.lower().strip(); names = d['names']
    exact = [b for b, n in names.items() if q in (b.lower(), n.lower())]
    return exact or [b for b, n in names.items() if q in b.lower() or q in n.lower()]

def verse(langs, ref):
    d = load(); m = re.match(r'^(.*?)\s+(\d+)[:.](\d+)(?:\s*[-–]\s*(\d+))?$', ref.strip())
    if not m: sys.exit("節は 'Genesis 1:3' または 'Genesis 1:3-5' の形で")
    bs = books(d, m.group(1)); ch = int(m.group(2)); a = int(m.group(3)); b = int(m.group(4) or a)
    if len(bs) != 1: sys.exit('書名が決まりません：' + ('、'.join(bs) if bs else '該当なし（Genesis、Matthew、Psalm、1 Corinthians などの英語名で）'))
    hit = False
    for bk, short, c, v, t in d['verses']:
        if bk == bs[0] and c == ch and a <= v <= b:
            hit = True
            for k in langs:
                print('%s %d:%d %s  %s' % (short, c, v, k, t.get(k, '（本文なし）')))
    if not hit: print('その節はありません')
    for k in langs:
        if k in 'BSFA': print('  出どころ %s: %s' % (k, re.sub(r'\s+', ' ', d['src'].get(bs[0], {}).get(k, ''))[:300]))

def find(lang, pat, maxn=6, bookq=None):
    d = load(); alts = [fold(x) for x in pat.split('|') if fold(x)]
    only = set(books(d, bookq)) if bookq else None
    per = collections.Counter(); hits = []
    for bk, short, c, v, t in d['verses']:
        if only is not None and bk not in only: continue
        x = t.get(lang)
        if not x: continue
        f = fold(x)
        if any(a in f for a in alts):
            per[short] += 1; hits.append((short, c, v, x))
    print('%s「%s」: %d 節' % (LANG[lang], pat, len(hits)) + ('（' + '、'.join('%s %d' % kv for kv in per.most_common(14)) + ('…' if len(per) > 14 else '') + '）' if hits else ''))
    for short, c, v, x in hits[:maxn]:
        f = x
        if len(f) > 230:                                          # 長い節は、当たった所の前後だけ
            words = f.split(); idx = next((i for i in range(len(words)) if any(a in fold(' '.join(words[i:i + 4])) for a in alts)), 0)
            f = ('… ' if idx > 6 else '') + ' '.join(words[max(0, idx - 6):idx + 16]) + ' …'
        print('  %s %d:%d  %s' % (short, c, v, f))

def src(bookq, langs='BS'):
    d = load()
    for bk in books(d, bookq):
        for k in langs:
            print('%s %s: %s' % (bk, k, re.sub(r'\s+', ' ', d['src'].get(bk, {}).get(k, '（記述なし）'))))

def crum(form, dial=None, maxn=12, drv=False):
    d = load(); q = fold(form); n = 0; roots = []
    for e in d['crum']:
        lines = e['word'].split('\n'); got = []
        for ln in lines:
            m = re.match(r'^\(([^)]*)\)\s*(.*)$', ln); tags = m.group(1).split(',') if m else []; body = m.group(2) if m else ln
            body = re.sub(r'\[[^\]]*\]', '', body)                # 出典の注記を外す
            forms = [fold(x) for x in re.split(r'[,\s]+', body) if fold(x)]
            if q in forms and (dial is None or dial in tags): got.append(ln if len(ln) < 160 else ln[:160] + '…')
        if got:
            n += 1
            if e['kind'] == 'roots': roots.append(e['key'])
            if n <= maxn:
                alltags = ' / '.join(re.sub(r'\[[^\]]*\]', '', ln)[:70] for ln in lines[:8])
                print('Crum %s  [%s%s] %s' % (e['crum'], e['kind'], (' #' + e['key']), e['type']))
                print('   当たった形: ' + ' | '.join(got))
                print('   全ての形:   ' + alltags + (' …' if len(lines) > 8 else ''))
                print('   意味: ' + re.sub(r'\s+', ' ', e['en'])[:200])
    print('Crum「%s」%s: %d 項目' % (form, ('（%s）' % dial if dial else ''), n))
    if drv:
        for key in roots:
            ds = [e for e in d['crum'] if e['kind'] == 'derivations' and e['root'] == key]
            print('  語根 #%s の派生語 %d（方言の印が無い行は、上の行と同じ方言）' % (key, len(ds)))
            for e in ds[:80]:
                w = re.sub(r'\[[^\]]*\]', '', e['word']).replace('\n', ' / ')
                if dial and '(' in w and not re.search(r'\((?:[^)]*,)?' + re.escape(dial) + r'(?:,[^)]*)?\)', w): continue
                print('    %s  ―  %s  [%s]' % (w[:90], re.sub(r'\s+', ' ', e['en'])[:70], e['crum']))

def andreas(form, maxn=10):
    d = load(); q = fold(form); hits = [(f, b) for f, b in d['andreas'] if q in fold(f)]
    print('Andreas「%s」: %d 見出し' % (form, len(hits)))
    for f, b in hits[:maxn]: print('  %s  ―  %s' % (f[:90], b[:120]))

if __name__ == '__main__':
    import signal
    if hasattr(signal, 'SIGPIPE'): signal.signal(signal.SIGPIPE, signal.SIG_DFL)      # | head で切っても騒がない
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'get': get()
    elif a[0] == 'verse' and len(a) >= 3: verse(a[1].upper(), a[2])
    elif a[0] == 'find' and len(a) >= 3: find(a[1].upper(), a[2], int(a[3]) if len(a) > 3 and a[3].isdigit() else 6, a[4] if len(a) > 4 else (a[3] if len(a) > 3 and not a[3].isdigit() else None))
    elif a[0] == 'src' and len(a) >= 2: src(a[1], a[2].upper() if len(a) > 2 else 'BS')
    elif a[0] == 'crum' and len(a) >= 2: crum(a[1], next((x for x in a[2:] if x != 'drv'), None), drv='drv' in a[2:])
    elif a[0] == 'andreas' and len(a) >= 2: andreas(a[1])
    else: sys.exit(__doc__)

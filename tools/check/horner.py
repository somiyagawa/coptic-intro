# -*- coding: utf-8 -*-
"""サイード方言の新約聖書の、もう一つの本文（Horner 1911）を引く（2026-12-13 に作った）。

    python3 tools/check/horner.py get                     取ってきて開く（置き場所は ~/.cache/coptic-intro/horner）
    python3 tools/check/horner.py verse Matt 6 10         その節の本文
    python3 tools/check/horner.py find 'ⲥⲡⲥⲱⲡ' [件数]     正規表現に合う節を数えて、はじめの数件を出す（補助記号は外して探す）

本文は、CrossWire の SWORD モジュール CopSahHorner（G. W. Horner, The Coptic Version of the New Testament in the Southern Dialect, 1911。
パブリックドメイン。https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/CopSahHorner.zip）。書名は Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col
1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev。節の分け方は NRSV の数え方。

使い道：コーパス（sahidica.nt）の本文と違う語形を見つけたとき、もう一つの校訂本でも確かめる。
【注意】sahidica.nt は Horner の本文をもとに作り直した本文なので、二つは独立の証言ではない（節の 5〜8 割は一字も違わない。公同書簡は 1 割ほど）。
二つが一致しても「写本がみなそう読む」ことにはならない。三つ目の証言は、ほかの文書の中の引用（cq.py find allS …）で探す。
"""
import sys, os, re, struct, zlib, subprocess, unicodedata, pickle
DIR = os.path.join(os.environ.get('COPTIC_CORPORA') or os.path.expanduser('~/.cache/coptic-intro'), 'horner')
URL = 'https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/CopSahHorner.zip'
PKL = os.path.join(DIR, 'horner.pkl')
def get():
    os.makedirs(DIR, exist_ok=True); z = os.path.join(DIR, 'CopSahHorner.zip'); x = os.path.join(DIR, 'x')
    if not os.path.exists(z): subprocess.run(['curl', '-sS', '-m', '120', '-o', z, URL], check=True)
    subprocess.run(['unzip', '-o', '-q', z, '-d', x], check=True)
    d = os.path.join(x, 'modules', 'texts', 'ztext', 'copsahhorner')
    bzs = open(os.path.join(d, 'nt.bzs'), 'rb').read(); bzv = open(os.path.join(d, 'nt.bzv'), 'rb').read(); bzz = open(os.path.join(d, 'nt.bzz'), 'rb').read()
    blocks = {}
    def block(n):                                   # zText：.bzs は塊の位置（12 バイトずつ）、.bzv は節の位置（10 バイトずつ）、.bzz は zlib で圧縮した塊
        if n not in blocks:
            off, csize, usize = struct.unpack('<III', bzs[n * 12:n * 12 + 12]); blocks[n] = zlib.decompress(bzz[off:off + csize])
        return blocks[n]
    H = {}; cur = None; base = 0
    for i in range(len(bzv) // 10):
        b, off, ln = struct.unpack('<IIH', bzv[i * 10:i * 10 + 10]); t = block(b)[off:off + ln].decode('utf-8', 'replace') if ln else ''
        m = re.search(r'<chapter osisID="([^"]+)" sID', t)
        if m: cur = m.group(1); base = i; continue       # 章の頭の項目。その後ろに 1 節、2 節…と並ぶ
        t = re.sub(r'<[^>]+>', '', t).strip()
        if cur and t: bk, ch = cur.rsplit('.', 1); H[(bk, ch, str(i - base))] = t
    pickle.dump(H, open(PKL, 'wb')); print(len(H), '節')
def load():
    if not os.path.exists(PKL): sys.exit('まず python3 tools/check/horner.py get')
    return pickle.load(open(PKL, 'rb'))
def bare(x): return ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c)).replace('ʾ', '')
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == 'get': get()
    elif a[0] == 'verse': print(load().get((a[1], a[2], a[3]), '（その節は無い）'))
    elif a[0] == 'find':
        rx = re.compile(a[1]); n = int(a[2]) if len(a) > 2 else 5; hits = [(k, v) for k, v in load().items() if rx.search(bare(v))]
        for k, v in hits[:n]: print('   %s %s:%s  %s' % (k[0], k[1], k[2], v[:240]))
        print(' [Horner] /%s/ %d 節' % (a[1], len(hits)))

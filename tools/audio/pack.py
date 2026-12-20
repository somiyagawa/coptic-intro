# -*- coding: utf-8 -*-
"""作った音声（<置き場所>/<方言>/<鍵>.mp3）を、ページが読むファイルにまとめる。

    python3 tools/audio/pack.py <音声の置き場所> [<inv.json>]

  audio/<方言>/<番号>.mp3   語や例の MP3 を鍵の順に並べてつないだもの（それ自体が一本の MP3。番号は鍵で決まる。tools/audio.py の pack_of）
  audio/<方言>/index.json   {鍵: [そのファイルの中の位置, 長さ]}
  語や例を足しても、変わるのは、それが入る MP3 と index.json だけ。
  inv.json を渡すと、いまのページに在る語と例だけを入れる（ページから消えたものは入れない）。渡さなければ、在るものを全部入れる。
  既に audio/ に在って置き場所に無い音声は、そのまま残す（別の環境で作ったものを消さないため）。"""
import sys, os, json, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import audio
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def read_packs(d):
    ip = os.path.join(ROOT, 'audio', d, 'index.json'); out = {}
    if not os.path.exists(ip): return out
    idx = json.load(open(ip, encoding='utf-8')); cache = {}
    for k, (o, l) in idx.items():
        n = audio.pack_of(int(k, 16))
        if n not in cache:
            p = os.path.join(ROOT, 'audio', d, '%02d.mp3' % n); cache[n] = open(p, 'rb').read() if os.path.exists(p) else b''
        if l >= 500 and len(cache[n]) >= o + l: out[k] = cache[n][o:o + l]
    return out
def main():
    src = sys.argv[1]; keep = None
    if len(sys.argv) > 2:
        keep = {(x['d'], x['key']) for x in json.load(open(sys.argv[2], encoding='utf-8'))}
    tot = {}
    for d in ('s', 'b'):
        items = read_packs(d)
        for p in glob.glob(os.path.join(src, d, '*.mp3')):
            k = os.path.basename(p)[:-4]
            if len(k) == 14 and os.path.getsize(p) >= 500: items[k] = open(p, 'rb').read()      # 子音一字だけの形（ϥ、ⲥ）は、無音を切ると何も残らない。入れない
        if keep is not None: items = {k: v for k, v in items.items() if (d, k) in keep}
        os.makedirs(os.path.join(ROOT, 'audio', d), exist_ok=True)
        size = 0; index = {}
        for n in range(audio.NPACK):
            ks = sorted(k for k in items if audio.pack_of(int(k, 16)) == n); off = 0
            for k in ks: index[k] = [off, len(items[k])]; off += len(items[k])
            data = b''.join(items[k] for k in ks)
            p = os.path.join(ROOT, 'audio', d, '%02d.mp3' % n)
            if not os.path.exists(p) or open(p, 'rb').read() != data: open(p, 'wb').write(data)
            size += len(data)
        ib = json.dumps(dict(sorted(index.items())), separators=(',', ':')).encode('utf-8'); ip = os.path.join(ROOT, 'audio', d, 'index.json')
        if not os.path.exists(ip) or open(ip, 'rb').read() != ib: open(ip, 'wb').write(ib)
        tot[d] = (len(items), size)
        if keep is not None: print(d, '音声', len(items), '／ページに在る', sum(1 for x in keep if x[0] == d), '　%.1f MB' % (size / 1e6))
        else: print(d, '音声', len(items), '　%.1f MB' % (size / 1e6))
if __name__ == '__main__': main()

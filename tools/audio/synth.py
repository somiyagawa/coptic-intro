# -*- coding: utf-8 -*-
"""音声を作る。宮川さんの Colab ノートブック coptic_orthodox_tts_colab.ipynb のセル 2（G2P と音声合成のエンジン）を、そのまま読み込んで使う。
エンジンはリポジトリに置かない（ノートブックは宮川さんの Google Drive にある。セル 2 を取り出して engine.py として渡す。tools/audio/README.md）。

    python3 tools/audio/synth.py <engine.py> <inv.json> <音声の置き場所> [何番目/何分割]

  inv.json は node tools/audio/inv.js で作る（ページのスクリプトが数えた、語と例の一覧）。
  置き場所に <方言>/<鍵>.mp3 を作る（既に在るものは作らない）。ボハイラ方言はグレコ・ボハイラ式（教会の標準、church_allophones・glottal_onset・morpheme_split は既定のオン）、
  サイード方言は「学術的サイード方言」。どちらも声は im_nicola、読み方は読誦、速さは既定の -25%。
ボハイラ方言の本文は、講座の書き方（ⲡⲓ-ⲣⲱⲙⲓ、ⲁ⸗ϥ-ⲥⲱⲧⲉⲙ、ϧⲉⲛ-ⲡⲓ-ⲕⲟⲥⲙⲟⲥ）を、エンジンが確かめてある教会の本の書き方（ⲡⲓⲣⲱⲙⲓ、ⲁϥⲥⲱⲧⲉⲙ、ϧⲉⲛ ⲡⲓⲕⲟⲥⲙⲟⲥ）に直してから渡す（boh_text）。
サイード方言の本文は、講座の書き方のまま渡す（エンジンが - と ⸗ を読める）。"""
import sys, os, json, time, types, asyncio, subprocess, unicodedata, re
# 教会の本が離して書く語（後ろにハイフンが続くとき、空白にする）
SEP = set('''ϧⲉⲛ ⲛⲉⲙ ⲛⲧⲉ ⲉⲑⲃⲉ ⲉϫⲉⲛ ϩⲓϫⲉⲛ ϩⲓⲧⲉⲛ ⲙⲉⲛⲉⲛⲥⲁ ⲛⲥⲁ ϣⲁ ϧⲁ ϩⲁ ϩⲓ ⲕⲁⲧⲁ ⲡⲁⲣⲁ ⲟⲩⲃⲉ ⲓⲥϫⲉⲛ ϫⲉ ⲛϫⲉ ⲉⲧⲉ ⲟⲩⲟⲛ ⲙⲙⲟⲛ ⲭⲱⲣⲓⲥ ϩⲱⲥ ϩⲓⲛⲁ ⲟⲩⲧⲉ ⲁ ⲛϭⲓ ⲉϣⲱⲡ ⲓⲥϫⲉ ⲉⲛⲉ ϧⲁⲧⲉⲛ ϧⲁϫⲉⲛ ⲛⲁϩⲣⲉⲛ'''.split())
# 活用の基など：後ろが冠詞・所有冠詞・指示冠詞（名詞の主語）か、聖名の略記のときだけ離す（ⲉⲣⲉ ⲡⲓⲣⲱⲙⲓ。ⲁⲣⲉϣⲁⲛⲥⲱⲧⲉⲙ・ⲛⲁⲣⲉⲉⲣⲉⲧⲓⲛ はつなぐ）
CONJ = set('ⲉⲣⲉ ⲛⲁⲣⲉ ⲙⲁⲣⲉ ϣⲁⲣⲉ ⲙⲡⲉ ⲛⲛⲉ ϣⲁⲧⲉ ⲁⲣⲉ ⲙⲡⲁⲣⲉ ⲙⲡⲁⲧⲉ ⲉⲧⲁⲣⲉ ⲙⲉⲛⲣⲉ ⲉⲑⲣⲉ ϣⲁⲛⲧⲉ ⲛⲉ ⲑⲣⲉ'.split())
DET = set('''ⲡⲓ ϯ ⲛⲓ ⲡ ⲧ ⲫ ⲑ ⲛⲉⲛ ⲟⲩ ϩⲁⲛ ⲡⲁ ⲧⲁ ⲛⲁ ⲡⲉⲕ ⲧⲉⲕ ⲛⲉⲕ ⲡⲉϥ ⲧⲉϥ ⲛⲉϥ ⲡⲉⲥ ⲧⲉⲥ ⲛⲉⲥ ⲡⲉⲛ ⲧⲉⲛ ⲡⲉⲧⲉⲛ ⲧⲉⲧⲉⲛ ⲛⲉⲧⲉⲛ ⲡⲟⲩ ⲧⲟⲩ ⲛⲟⲩ ⲡⲁⲓ ⲧⲁⲓ ⲛⲁⲓ ⲛⲏ ⲫⲏ ⲑⲏ ⲕⲉ'''.split())
def bare(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))
def boh_text(t):
    out = []
    for tok in t.split(' '):
        m = re.match(r'^(.*?)([.,:;?!]*)$', tok); body, pun = m.group(1), m.group(2)
        ms = [x for x in body.replace('\u2e17', '').split('-') if x]; s = ''
        for i, x in enumerate(ms):
            s += x
            if i < len(ms) - 1:
                b = bare(x); nx = ms[i + 1]
                if b == 'ⲉⲧⲉ' and i > 0: sep = bare(nx) in DET or bare(nx) in ('ⲟⲩⲟⲛ', 'ⲙⲙⲟⲛ', 'ⲫⲁⲓ', 'ⲑⲁⲓ', 'ⲛⲁⲓ')      # ⲡⲉⲧⲉϩⲛⲁⲕ はつなぐ。ⲛ̀ⲛⲏⲉ̀ⲧⲉ ⲟⲩⲟⲛ は離す
                else: sep = b in SEP or (b in CONJ and (bare(nx) in DET or bool(re.search('[\ufe24-\ufe26]', nx))))
                if sep: s += ' '
        out.append(s + pun)
    return ' '.join(out)
VOW = set('ⲁⲉⲏⲓⲟⲩⲱ'); STROKE = set('\u0304\u0305\u0300\u0307')
def sah_text(t):
    """サイード方言：語の終わりの、母音も上線も無い語尾（ⲉⲣⲟ⸗ϥ、ⲙ̄ⲙⲟ⸗ⲥ）の前の ⸗・- は外す（エンジン v3.22 は、この形の区切りで止まる。読みは ⲉⲣⲟϥ と同じ）"""
    out = []
    for tok in t.split(' '):
        m = re.match(r'^(.*?)([.,:;?!]*)$', tok); body, pun = m.group(1), m.group(2)
        k = max(body.rfind('\u2e17'), body.rfind('-'))
        if k > 0:
            last = unicodedata.normalize('NFD', body[k + 1:])
            if last and not (set(last) & VOW) and not (set(last) & STROKE): body = body[:k] + body[k + 1:]
        out.append(body + pun)
    return ' '.join(out)

def main():
    eng_path, inv_path, out = sys.argv[1:4]; shard = sys.argv[4] if len(sys.argv) > 4 else '0/1'
    si, sn = map(int, shard.split('/'))
    import torch; torch.set_num_threads(1)
    eng = types.ModuleType('eng'); eng.__dict__['__name__'] = 'eng'
    exec(compile(open(eng_path, encoding='utf-8').read(), eng_path, 'exec'), eng.__dict__)
    label = [k for k in eng.VOICES if 'im_nicola' in k][0]
    inv = json.load(open(inv_path, encoding='utf-8'))
    inv.sort(key=lambda x: (x['k'] != 'w', -x['n'], x['key']))                 # 語を先に、よく出るものから
    todo = [x for i, x in enumerate(inv) if i % sn == si and not os.path.exists(os.path.join(out, x['d'], x['key'] + '.mp3'))]
    print('shard', shard, 'todo', len(todo), flush=True)
    log = open(os.path.join(out, 'log.%d.jsonl' % si), 'a', encoding='utf-8'); t0 = time.time(); dur = 0.0
    for n, x in enumerate(todo):
        d = x['d']; os.makedirs(os.path.join(out, d), exist_ok=True)
        text = boh_text(x['t']) if d == 'b' else sah_text(x['t'])
        eng.PRONUNCIATION = 'greco' if d == 'b' else 'sahidic'; eng.OLD_BOHAIRIC = False; eng.DELIVERY = 'read'
        eng.CHURCH_ALLOPHONES = True; eng.GLOTTAL_ONSET = True; eng.MORPHEME_SPLIT = True
        stem = os.path.join(out, d, 'tmp.%d' % si); mp3 = os.path.join(out, d, x['key'] + '.mp3')
        try:
            wav, tin = asyncio.run(eng.synthesize(label, text + ('' if x['k'] == 'w' else '.'), stem, rate='-25%'))
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav), '-af',
                            'silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.12,areverse',
                            '-ar', '24000', '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '24k', '-write_xing', '0', '-id3v2_version', '0', mp3 + '.part.mp3'], check=True)
            os.replace(mp3 + '.part.mp3', mp3)
            log.write(json.dumps({'key': x['key'], 'd': d, 't': x['t'], 'in': text, 'ipa': eng.to_ipa(text), 'bytes': os.path.getsize(mp3)}, ensure_ascii=False) + '\n'); log.flush()
        except Exception as e:
            log.write(json.dumps({'key': x['key'], 'd': d, 't': x['t'], 'error': repr(e)[:300]}, ensure_ascii=False) + '\n'); log.flush()
        if n % 100 == 0: print(n, len(todo), '%.0fs' % (time.time() - t0), flush=True)
    print('done', shard, '%.0fs' % (time.time() - t0), flush=True)
if __name__ == '__main__': main()

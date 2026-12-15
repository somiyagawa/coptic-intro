# -*- coding: utf-8 -*-
"""Claude のアーティファクトに載せる形のファイルを作る。

    python3 tools/artifact.py OUT_DIR

  OUT_DIR/index.html            方言を選ぶ入口。index.html の <body> の中身。
                                公開するときは sahidic.html と bohairic.html（リポジトリのものをそのまま）と、
                                入口の画面の写真 img/*.jpg（2026-12-15 から。リポジトリの img/ のものをそのまま、同じ名前 img/… で）を添える。
                                添えるファイルの一覧は、この道具が最後に出す。
  OUT_DIR/bohairic-nyumon.html  ボハイラ方言版だけのアーティファクト。bohairic.html の <body> の中身から
                                「方言選択」のボタン（入口が無いので使えない）を外したもの。
"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def body(name):
    h = open(os.path.join(ROOT, name), encoding='utf-8').read()
    return h[h.index('<body>') + 6:h.rindex('</body>')]
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(body('index.html').rstrip('\n'))
b = body('bohairic.html')
btn = '<a class="rb-btn" href="index.html" style="text-decoration:none;white-space:nowrap">方言選択</a>'
assert b.count(btn) == 1, b.count(btn)
open(os.path.join(out, 'bohairic-nyumon.html'), 'w', encoding='utf-8').write(b.replace(btn, ''))
print('書き出しました:', out)
# 入口のアーティファクトに添えるファイル（公開する名前 → リポジトリの中の場所）
import re, json
idx = body('index.html')
imgs = sorted(set(re.findall(r'(?:url\(|src=")(img/[A-Za-z0-9._-]+)', idx)))
missing = [i for i in imgs if not os.path.exists(os.path.join(ROOT, i))]
assert not missing, ('入口の画面が使う画像がありません', missing)
files = {'sahidic.html': os.path.join(ROOT, 'sahidic.html'), 'bohairic.html': os.path.join(ROOT, 'bohairic.html')}
files.update({i: os.path.join(ROOT, i) for i in imgs})
print('入口（index.html）に添えるファイル（files）:')
print(json.dumps(files, ensure_ascii=False))

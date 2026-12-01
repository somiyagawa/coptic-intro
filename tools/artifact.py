# -*- coding: utf-8 -*-
"""Claude のアーティファクトに載せる形のファイルを作る。

    python3 tools/artifact.py OUT_DIR

  OUT_DIR/index.html            方言を選ぶ入口。index.html の <body> の中身。
                                公開するときは sahidic.html と bohairic.html（リポジトリのものをそのまま）を添える。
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

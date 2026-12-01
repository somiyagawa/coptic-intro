#!/bin/bash
# 作り直したページの検査をまとめて行う（リポジトリの直下の sahidic.html / bohairic.html を見る）。
#   使い方: tools/check/check.sh
#   audit.js  すべての章を開き、例文・語釈・訳の組み直しに異常がないかを見る      → 二冊とも flags 0 になること
#   func.js   課の中の切り替え、語のカード、クイズ、検索などの働きを見る            → errs [] になること
#   geom.js   読み・語・グロスの行がそろっているか、表の欄がそろっているかを見る    → figBad 1 は既知（図の中の一か所）。ほかは 0
#   verify.py tools/add2.py などの例文を、コーパスの本文の中で探す（corpora.sh で索引を作ってあるとき）
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd)
node "$HERE/audit.js" "$ROOT" 2>&1 | grep -E "flags|ERR|Error" 
node "$HERE/func.js" "$ROOT" 2>&1 | grep -E "errs|ERR|Error"
node "$HERE/geom.js" "$ROOT" 2>&1 | grep -E "^(sahidic|bohairic)|ERR|Error"
D=${COPTIC_CORPORA:-$HOME/.cache/coptic-intro}
[ -f "$D/snt.pkl" ] && python3 "$HERE/verify.py" | tail -12 || echo "verify.py は飛ばしました（先に tools/check/corpora.sh を実行する）"

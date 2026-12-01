#!/bin/bash
# ウェブ版のページを作り直す。
#   src/base/（もとのページ）に tools/ の改良と追加を重ねて、sahidic.html / bohairic.html を書き出す。
#   使い方: tools/build.sh          RB_SHOW=1 を付けると、新しく作った読み（転写とカタカナ）を一覧する。
#   同じ入力からは同じ出力ができる。本文を直すときは src/base/ か tools/*.py を直してからこれを実行する。
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); TMP=$(mktemp -d)
python3 "$ROOT/tools/restyle.py" "$ROOT/src/base" "$TMP"
rm -rf "$ROOT/tools/__pycache__"
cp "$TMP/sahidic.html" "$TMP/bohairic.html" "$ROOT/"
rm -rf "$TMP"

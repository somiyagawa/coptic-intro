#!/bin/bash
# 照合に使う資料を取ってきて、節ごとの索引を作る。
#   使い方: tools/check/corpora.sh [置き場所]      既定は ~/.cache/coptic-intro（COPTIC_CORPORA でも指定できる）
#   取ってくるもの:
#     Coptic SCRIPTORIUM corpora  https://github.com/CopticScriptorium/corpora
#     KELLIA Comprehensive Coptic Lexicon  https://github.com/KELLIA/dictionary
#     教会の典礼書（聖ビショイ教会の対訳 PDF 六冊。tools/check/lit.py の冒頭を見る）
#     ⲣⲉⲙⲛ̀ⲭⲏⲙⲓ のデータ  https://github.com/pishoyg/coptic （聖書と Crum の辞書だけを取る。tools/check/remn.py の冒頭を見る）
#   できるもの（置き場所の下）:
#     snt.pkl   サイード方言 新約（sahidica.nt）      bnt.pkl  ボハイラ方言 新約（bohairic.nt）   どちらも、原綴りの本文と正規化した本文の両方を持つ
#     sot.pkl   サイード方言 旧約（sahidic.ot）       allS.pkl 上の三つ以外の文書（文ごと。ボハイラ方言の文書は除く）
#     dictionary/xml/Comprehensive_Coptic_Lexicon-*.xml   辞書
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
D=${1:-${COPTIC_CORPORA:-$HOME/.cache/coptic-intro}}; mkdir -p "$D"; D=$(cd "$D" && pwd)
[ -d "$D/corpora" ]    || git clone -q --depth 1 https://github.com/CopticScriptorium/corpora "$D/corpora"
[ -d "$D/dictionary" ] || git clone -q --depth 1 https://github.com/KELLIA/dictionary "$D/dictionary"
C="$D/corpora"
for pair in "snt:sahidica.nt" "bnt:bohairic.nt" "sot:sahidic.ot"; do
  n=${pair%%:*}; c=${pair##*:}
  rm -rf "$D/$n"; mkdir -p "$D/$n"; unzip -q -j -o "$C/$c/${c}_TT.zip" '*.tt' -d "$D/$n"
  if [ "$n" = sot ]; then python3 "$HERE/tt_sent_index.py" "$D/$n.pkl" "$D/$n/*.tt"      # 旧約は節の書き方が違う（書名は「Genesis 8」の形、章は空）
  else python3 "$HERE/tt_index.py" "$D/$n" "$D/$n.pkl"; fi
done
# そのほかの文書：<文書群>__<文書>.tt の名で一か所に集める
rm -rf "$D/allS" "$D/_x"; mkdir -p "$D/allS"
for c in "$C"/*/; do
  name=$(basename "$c")
  case "$name" in bohairic*|sahidica.*|sahidic.ot|*treebank*|.git) continue;; esac
  for z in "$c"*_TT.zip; do [ -f "$z" ] && { mkdir -p "$D/_x/$name"; unzip -q -o "$z" -d "$D/_x/$name"; }; done
  find "$c" "$D/_x/$name" -name '*.tt' 2>/dev/null | while read -r f; do cp "$f" "$D/allS/${name}__$(basename "$f")"; done
done
rm -rf "$D/_x"
python3 "$HERE/tt_sent_index.py" "$D/allS.pkl" "$D/allS/*.tt"
# 教会の典礼書（ボハイラ方言の「教会の形」を確かめるのに使う。取れなくても先へ進む）
COPTIC_CORPORA="$D" python3 "$HERE/lit.py" get || echo "典礼書は取れませんでした（lit.py は使えません。pdftotext が無いときは apt-get install poppler-utils）"
# サイード方言の新約聖書のもう一つの本文（Horner 1911。コーパスの本文と違う語形を見つけたときに照らす。取れなくても先へ進む）
COPTIC_CORPORA="$D" python3 "$HERE/horner.py" get || echo "Horner の本文は取れませんでした（horner.py は使えません）"
# ⲣⲉⲙⲛ̀ⲭⲏⲙⲓ（pishoyg/coptic）の聖書（ボハイラ方言の旧約聖書を含む）と Crum の辞書（2026-12-15、宮川さんの指示。取れなくても先へ進む）
COPTIC_CORPORA="$D" python3 "$HERE/remn.py" get || echo "pishoyg/coptic のデータは取れませんでした（remn.py は使えません）"
echo "資料の置き場所: $D"

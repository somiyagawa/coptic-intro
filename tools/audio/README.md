# 音声（ウェブサイト版）

2026-12-20、宮川さんの依頼「ウェブサイト版に、別スレッドで訓練しているボハイラ教会式発音 TTS と、サイード方言 TTS の音をつけてください」で付けた。

## 画面での動き

- 読みの付いた語を押すと、その語（空白で区切った一まとまり。`ⲁ-ⲡ-ⲣⲱⲙⲉ` なら全体）を読む。
- 二語以上の例（`<span class="copt">`）には、終わりに ▶ のボタンが付く。押すと例の全体を読み、もう一度押すと止まる。例の全体の音声が無いときは、語ごとの音声を順に鳴らす。
- 音声のファイル（`audio/<方言>/index.json`）が取れない所では、▶ を出さず、語を押しても何もしない（ファイルを直接開いたとき、音声を載せていないアーティファクト）。
- 序「表記の約束」に、音声の説明を一項目入れる（合成音声であること、どの読み方か）。
- 本（PDF）には、▶ も序の「音声」の項目も入らない（`tools/book/dump.js` が外す）。

## 音声の出どころ

宮川さんの Colab ノートブック `coptic_orthodox_tts_colab.ipynb`（Google Drive。2026-12-20 に使ったのは v3.22）のセル 2「G2P・音声合成エンジン」を、そのまま読み込んで作る。
音声合成モデルは Kokoro-82M（Hugging Face の `hexgrad/Kokoro-82M`）で、エンジンが作った発音記号を直接入れる。声は `im_nicola`、読み方は「読誦」、速さは既定の −25%。

| 方言 | エンジンの設定 |
|---|---|
| ボハイラ方言（`b`） | グレコ・ボハイラ式（教会の標準）。`church_allophones`・`glottal_onset`・`morpheme_split` は既定のオン |
| サイード方言（`s`） | 学術的サイード方言（大学の読み方。講座のカタカナの読みと同じ規則） |

ボハイラ方言の本文は、講座の書き方（`ⲡⲓ-ⲣⲱⲙⲓ`、`ⲁ⸗ϥ-ⲥⲱⲧⲉⲙ`、`ϧⲉⲛ-ⲡⲓ-ⲕⲟⲥⲙⲟⲥ`）を、エンジンが確かめてある教会の本の書き方（`ⲡⲓⲣⲱⲙⲓ`、`ⲁϥⲥⲱⲧⲉⲙ`、`ϧⲉⲛ ⲡⲓⲕⲟⲥⲙⲟⲥ`）に直してから渡す（`synth.py` の `boh_text`。離して書く語は `SEP`）。
サイード方言の本文は、講座の書き方のまま渡す（エンジンが `-` と `⸗` を読める）。ただし、語の終わりの母音の無い語尾の前の `⸗`（`ⲉⲣⲟ⸗ϥ`）は外す（v3.22 は、この形で止まる。読みは同じ）。
エンジンそのものは、このリポジトリに置いていない。

## 作り直し方

ページの本文を変えると、新しい語・例には音声が無くなる（押しても鳴らない。例は語ごとの音声で読む）。足すには：

```
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install --no-deps --ignore-requires-python kokoro==0.9.4
pip install loguru soundfile praat-parselmouth huggingface_hub transformers numpy scipy      # ffmpeg（libmp3lame）も要る
# ノートブックのセル 2 を engine.py として取り出す（.ipynb は JSON。cells[2].source をつなぐ）
bash tools/build.sh
node tools/audio/inv.js /tmp/inv.json                       # ページのスクリプトが、音声の要る語と例を数える
python3 tools/audio/synth.py engine.py /tmp/inv.json /tmp/audio 0/2 &    # 二つに分けて並べて走らせる（CPU で、語は 1 秒に 1〜2 個）
python3 tools/audio/synth.py engine.py /tmp/inv.json /tmp/audio 1/2
python3 tools/audio/pack.py /tmp/audio /tmp/inv.json        # audio/<方言>/<番号>.mp3 と index.json を作り直す（変わったファイルだけ書く）
```

`pack.py` は、`audio/` に既に在る音声を読み込んでから足すので、足りない分だけを作ればよい（`synth.py` は置き場所に在るものを作らないので、前の置き場所が無い環境では、
`inv.json` から、`audio/<方言>/index.json` に鍵の在るものを除いて渡す）。

## 鍵とファイル

- 鍵：`方言 + '|' + 本文（NFC）` の cyrb53（53 ビット、16 進 14 桁）。`tools/audio.py` の `key` と、ページの中のスクリプトの `K` が同じ結果になること（`inv.js` の一覧に両方の鍵が出るので、突き合わせられる）。
- 本文：例の中の、画面に出るコプト語（読み・グロス・切らない形は除く）を空白で区切り、コプト文字・補助記号・`-`・`⸗` だけを残したもの。例の全体は、語を空白でつなぎ、句読点（`. , : ;`。`·` は `:`）を前の語に付けたもの。
- `audio/<方言>/<番号>.mp3`：鍵を 48 で割った余りが番号。語や例の MP3（24 kHz、モノラル、24 kbps、前後の無音を切ったもの）を鍵の順につないだもの。
- `audio/<方言>/index.json`：`{鍵: [位置, 長さ]}`。

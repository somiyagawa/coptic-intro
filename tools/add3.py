# -*- coding: utf-8 -*-
"""定期の添削で書き足す項目（REVIEW.md の手引きに従う）。

add2.py と同じ道具を使う。足した項目ごとに、日付・出典・確かめ方を注釈に残す。
  s('…') / b('…')   サイード方言／ボハイラ方言の例にルビ（転写とカタカナ）を付ける。語は空白で、形態素は - で切る。
                     | は、冠詞と名詞のように、ハイフンを入れずにカナだけ中黒で区切る切れ目。
                     読みは tools/rb.py が規則から作る。既にページにある語形は、ページの読みをそのまま使う。
  card(見出し, 本文)                  項目を一つ（<li>）
  after(x, 見出しの先頭, 新しい項目)   その見出しの項目のすぐ後ろに入れる
  rows(x, 目印の文字列, 行)            目印の後ろにある最初の表に行を足す。行は tr(欄, 欄, …)
  table(見出しの並び, 行の並び)        新しい表
  edit(t, 章の id, 関数)               その章（l1…l24、gr1…gr28、apxA… など）だけを書き換える

例（文法13 の「理由を表す接続詞」の後ろに項目を足す）:

    def sahidic(t, s, b):
        def gr13(x):
            c = card('見出し', s('ⲁ⸗ϥ-ⲥⲱⲧⲙ̄') + '「彼は聞いた」（マタイ 2:22）。…')
            return after(x, '理由を表す接続詞', c)
        t = edit(t, 'gr13', gr13)
        return t

置き換えの目印が見つからないときは、その場で止まる（KeyError / ValueError / AssertionError）。黙って何もしない書き方はしない。
"""
from add2 import plain, section, edit, li_span, after, rows, td, tr, card, table, C

def shared(t, d, s, b):
    """両方の版に同じ形で入るもの。d は 's' か 'b'"""
    return t

def sahidic(t, s, b):
    return t

def bohairic(t, s, b):
    return t

def apply(t, d, s, b):
    t = shared(t, d, s, b)
    return sahidic(t, s, b) if d == 's' else bohairic(t, s, b)

# -*- coding: utf-8 -*-
"""ボハイラ方言版 第25課「講読 VII：マリアの賛歌（ルカ 1:46–50）」を入れる（2026-12-22、宮川さんの決定：決めることフォーム coptic-intro-20261222-01「正式に取り込む」）。

この課は、12月22日 7:58 に定期の回がボハイラ方言版だけのアーティファクトに載せたもので、その回の作り直しの道具（add3.py に書いた分）は
リポジトリに届かなかった。残っていたのは、作り直しの済んだページの HTML だけなので、それをそのまま取っておき（tools/l25/section.html、
付録B の解答は tools/l25/answers.html）、作り直しのいちばん最後（restyle.main の audio の後）に差し込む。
  ・この二つのファイルは「出来上がりの形」で、読み（転写・カナ・強勢の印）も入っている。rb.py・kana_b.py・translit_b.py・accent.py・hyph.py は通らない。
    直すときは、ファイルを直接直す（読みも手で直す。ⲃ = v、ⲟⲩ = u、ⲏ = イー、強勢のカナは <b class="ac">）。
  ・本文は bohairic.nt の原綴り（ルカ 1:46–50）のとおり。tools/check/reading.py が節ごとに照らす。
  ・課の数を言う所（ホームの「0 / 24 課」、序、目次、付録D・F、語彙のデータの meta）も、ここで 25 に直す。目印が合わなくなったら止まる。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
def one(t, old, new):
    assert t.count(old) == 1, (old[:50], t.count(old)); return t.replace(old, new)
def apply(t, d):
    if d != 'b': return t
    sec = open(os.path.join(HERE, 'l25', 'section.html'), encoding='utf-8').read().rstrip('\n')
    ans = open(os.path.join(HERE, 'l25', 'answers.html'), encoding='utf-8').read().rstrip('\n')
    assert 'id="l25"' not in t
    t = one(t, '<span id="ptxt">0 / 24 課</span>', '<span id="ptxt">0 / 25 課</span>')
    t = one(t, '講読まで全24課で学びます', '講読まで全25課で学びます')
    t = one(t, '<span class="track-range">第19〜24課</span><span class="bar"><i></i></span><span class="track-count">0 / 6 課</span>',
               '<span class="track-range">第19〜25課</span><span class="bar"><i></i></span><span class="track-count">0 / 7 課</span>')
    t = one(t, '信条、山上の説教、典礼文。</p>', '信条、山上の説教、典礼文、マリアの賛歌。</p>')
    t = one(t, '講読 VI：典礼の言葉</span><span class="ls"></span></button>', '講読 VI：典礼の言葉</span><span class="ls"></span></button>'
               '<button type="button" class="lcard" data-go="l25"><span class="ln">25</span><span class="lt">講読 VII：マリアの賛歌（ルカ 1:46–50）</span><span class="ls"></span></button>')
    t = one(t, 'ボハイラ方言を24課で学びます', 'ボハイラ方言を25課で学びます')
    t = one(t, '<td>第19〜24課</td>', '<td>第19〜25課</td>')
    t = one(t, '<td>主の祈り、ヨハネ福音書、創世記、信条、山上の説教、典礼文</td>', '<td>主の祈り、ヨハネ福音書、創世記、信条、山上の説教、典礼文、マリアの賛歌</td>')
    t = one(t, '新約聖書の講読本文（第19・20・23課）は', '新約聖書の講読本文（第19・20・23・25課）は')
    t = one(t, '新約聖書の課（第19・20・23課）の本文は', '新約聖書の課（第19・20・23・25課）の本文は')
    t = one(t, '講読の課（第19〜24課）は、ほかの本', '講読の課（第19〜25課）は、ほかの本')
    i = t.index('<section class="view lesson" id="l24"'); j = t.index('</section>', i) + len('</section>')
    t = t[:j] + '\n' + sec + t[j:]
    # 付録B の解答（第24課の後ろ）。12月22日 7:58 の版では、付録C の初めに入っていた
    a = '</p></div></section>\n<section class="view lesson" id="apxC"'; t = one(t, a, '</p>\n' + ans + a[4:])
    t = one(t, '"title": "講読 VI：典礼の言葉", "track": "reading", "ex": 2, "quiz": []}',
               '"title": "講読 VI：典礼の言葉", "track": "reading", "ex": 2, "quiz": []}, {"id": "l25", "n": 25, "eb": "第25課", "title": "講読 VII：マリアの賛歌（ルカ 1:46–50）", "track": "reading", "ex": 3, "quiz": []}')
    return t

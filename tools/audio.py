# -*- coding: utf-8 -*-
"""音声（2026-12-20、宮川さんの依頼「ウェブサイト版に、別スレッドで訓練しているボハイラ教会式発音 TTS と、サイード方言 TTS の音をつけてください」）。
作り直しのいちばん最後（restyle.main の layer の後）に働く。本文は変えない。
  (1) もう一方の方言の例（<span class="copt" lang="cop"> で、ページの方言と違うもの）に data-d="s"／"b" を付ける（方言の見分けは restyle.dialect_of）。
  (2) 音声を鳴らすスクリプトと、その体裁を </body> の前に入れる。
  (3) 序「表記の約束」に、音声の説明を一項目入れる（<li class="au-note">。画面だけのことなので、本（PDF）には入れない。tools/book/dump.js が外す）。
画面での動き：読みの付いた語を押すと、その語（空白で区切った一まとまり。ⲁ-ⲡ-ⲣⲱⲙⲉ なら全体）を読む。二語以上の例には ▶ のボタンが付き、押すと例の全体を読む。
音声は、宮川さんの Colab ノートブック coptic_orthodox_tts_colab.ipynb（Kokoro-82M に IPA を直接入れる合成音声）で作ったもの。
  ボハイラ方言＝グレコ・ボハイラ式（教会の標準）・読誦、サイード方言＝学術的サイード方言（大学の読み方）。声は im_nicola。
音声のファイルは audio/<方言>/<番号>.mp3（語や例の MP3 を、鍵の順に並べてつないだもの。それ自体が一本の MP3）と、audio/<方言>/index.json（{鍵: [位置, 長さ]}）。
index.json が取れない所（音声を載せていないアーティファクトなど）では、▶ を出さず、語を押しても何もしない。
鍵は、方言と本文から作る（下の key。スクリプトの中の同じ関数と、かならず同じ結果になること）。作り方は tools/audio/README.md。
ページに在って音声の無い語・例は、押しても鳴らない（例は、語ごとの音声があれば、それを順に鳴らす）。"""
import re, unicodedata
NPACK = 48
def key(d, text):
    """cyrb53（53 ビット）。JavaScript 側（下の K）と同じ。UTF-16 の単位で数える"""
    s = d + '|' + unicodedata.normalize('NFC', text)
    b = s.encode('utf-16-le'); cu = [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]
    M = 0xffffffff
    imul = lambda a, c: ((a & M) * (c & M)) & M
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    for ch in cu:
        h1 = imul(h1 ^ ch, 2654435761); h2 = imul(h2 ^ ch, 1597334677)
    h1 = imul(h1 ^ (h1 >> 16), 2246822507) ^ imul(h2 ^ (h2 >> 13), 3266489909)
    h2 = imul(h2 ^ (h2 >> 16), 2246822507) ^ imul(h1 ^ (h1 >> 13), 3266489909)
    return 4294967296 * (h2 & 2097151) + (h1 & M)
def pack_of(k): return k % NPACK
def name(k): return '%014x' % k

CSS = '''<style id="au-css">
.copt .rb{cursor:pointer}
.au{display:inline-block;vertical-align:baseline;position:relative;box-sizing:border-box;width:1.7em;height:1.7em;margin:0 .1em 0 .35em;padding:0;border:1px solid var(--accent,#7a2a16);border-radius:50%;background:transparent;color:var(--accent,#7a2a16);font-size:.8rem;line-height:1;cursor:pointer;top:.2em;-webkit-tap-highlight-color:transparent}
.au::before{content:"";position:absolute;left:50%;top:50%;transform:translate(-38%,-50%);border-style:solid;border-width:.36em 0 .36em .6em;border-color:transparent transparent transparent currentColor}
.au[aria-pressed="true"]::before{border:0;width:.5em;height:.5em;background:currentColor;transform:translate(-50%,-50%)}
.au:hover,.au:focus-visible,.au[aria-pressed="true"]{background:var(--accent,#7a2a16);color:#fff}
.au-on{outline:2px solid var(--accent,#7a2a16);outline-offset:2px;border-radius:4px}
:root[data-au="off"] .au{display:none}
:root[data-au="off"] .copt .rb{cursor:auto}
@media print{.au{display:none}}
</style>'''

JS = r'''<script id="au-js">
/* 音声：語を押すとその語を、▶ を押すと例の全体を読む（tools/audio.py）。音声は audio/<方言>/<番号>.bin */
(function(){
  var HOME=document.documentElement.getAttribute('data-dialect')||'%HOME%', NP=%NP%, BASE='audio/';
  var COP=/[\u2c80-\u2cff\u03e2-\u03ef]/, SKIP='.rt,.w0,.gl,.gp,.au,small,rt';
  function K(str){ var h1=0xdeadbeef,h2=0x41c6ce57; for(var i=0;i<str.length;i++){var ch=str.charCodeAt(i); h1=Math.imul(h1^ch,2654435761); h2=Math.imul(h2^ch,1597334677)}
    h1=Math.imul(h1^(h1>>>16),2246822507)^Math.imul(h2^(h2>>>13),3266489909); h2=Math.imul(h2^(h2>>>16),2246822507)^Math.imul(h1^(h1>>>13),3266489909);
    return 4294967296*(2097151&h2)+(h1>>>0) }
  function hex(k){ var s=k.toString(16); while(s.length<14) s='0'+s; return s }
  /* 例（.copt）の中の、画面に出る本文を、空白で区切った語の並びにする。読み・グロス・切らない形（.w0）は除く。
     語は、コプト文字・補助記号・ハイフン・⸗ だけを残す。句読点（. , : ; · ? !）は、前の語の後ろに付けておく（例の全体を読むときの息つぎ） */
  function parse(span){
    var parts=[], owner=[], glue=false;
    (function walk(n,rb){
      for(var c=n.firstChild;c;c=c.nextSibling){
        if(c.nodeType===3){ var s=c.nodeValue; if(glue && /^\s+$/.test(s)){glue=false; continue} if(s){parts.push(s); owner.push(rb); if(/\S/.test(s)) glue=false} }
        else if(c.nodeType===1){ if(c.matches(SKIP)) continue; if(c.tagName==='BR'||c.classList.contains('lb')){ parts.push(' '); owner.push(null); glue=false; continue }   /* 講読本文の行の切れ目（組み直しが入れる。前後に空白が無い） */
          var r=c.classList.contains('rb')?c:rb; walk(c,r); if(c.classList.contains('bnd')) glue=true }
      }
    })(span,null);
    var toks=[], cur='', rbs=[], pun='';
    function flush(){ var t=cur.normalize('NFC').replace(/[^\u2c80-\u2cff\u03e2-\u03ef\u0300-\u036f\ufe20-\ufe2f\u2e17\-]/g,'').replace(/^[-\u2e17]+|[-\u2e17]+$/g,'');
      if(COP.test(t)) toks.push({t:t,rbs:rbs,p:pun}); else if(toks.length && pun) toks[toks.length-1].p+=pun; cur=''; rbs=[]; pun='' }
    for(var i=0;i<parts.length;i++){ var s=parts[i].replace(/\u200b|\u2060|\ufeff/g,'');
      for(var j=0;j<s.length;j++){ var ch=s[j];
        if(/\s|\u00a0|\u3000|\/|\u3001|\uff0f|\u2192|\u2026/.test(ch)){ flush(); continue }
        if(/[.,:;\u00b7\u0387?!]/.test(ch)){ pun+=(ch==='\u00b7'||ch==='\u0387')?':':ch; continue }
        cur+=ch; if(owner[i] && rbs.indexOf(owner[i])<0) rbs.push(owner[i]) } }
    flush(); return toks }
  /* 方言：語に上線があればサイード方言、ジンキムか ϧ があればボハイラ方言（一つの例に二つの方言が並ぶ所があるので、語ごとに見る）。どちらも無ければ、例に付けた印（data-d）、それも無ければページの方言 */
  function dial(span,text){ var s=/\u0304|\u0305/.test(text), b=/\u0300|\u03e7/.test(text); if(s&&!b) return 's'; if(b&&!s) return 'b'; return span.getAttribute('data-d')||HOME }
  function sentence(toks){ return toks.map(function(x){return x.t+(x.p?x.p.charAt(0):'')}).join(' ').replace(/[.,:;?!]$/,'') }
  var packs={}, idx={}, playing=null, A=null, SIL='data:audio/mpeg;base64,%SIL%';
  function index(d){ if(!idx[d]) idx[d]=fetch(BASE+d+'/index.json').then(function(r){ if(!r.ok) throw new Error(r.status); return r.json() }).catch(function(){ return null }); return idx[d] }
  function pack(d,n){ var id=d+'/'+n; if(!packs[id]) packs[id]=fetch(BASE+d+'/'+(n<10?'0':'')+n+'.mp3').then(function(r){ if(!r.ok) throw new Error(r.status); return r.arrayBuffer() }).catch(function(){ return null }); return packs[id] }
  function find(d,text){ var k=K(d+'|'+text.normalize('NFC')); return index(d).then(function(ix){ var e=ix&&ix[hex(k)]; if(!e) return null;
      return pack(d,k%NP).then(function(buf){ return buf?new Blob([new Uint8Array(buf,e[0],e[1])],{type:'audio/mpeg'}):null }) }) }
  /* 一つの <audio> を使い回す。押したその場で（音声を取りに行く前に）無音を一度鳴らしておくと、取れた後の再生が、利用者の操作によるものとして通る（iOS） */
  function unlock(){ if(!A){ A=new Audio(); A.preload='auto'; try{ A.src=SIL; var p=A.play(); if(p&&p.catch) p.catch(function(){}) }catch(e){} } }
  function stop(){ if(playing){ playing.stop=true; if(A){ try{A.pause()}catch(e){} A.onended=A.onerror=null } if(playing.url) URL.revokeObjectURL(playing.url); if(playing.el) playing.el.classList.remove('au-on'); if(playing.btn) playing.btn.setAttribute('aria-pressed','false'); playing=null } }
  function playBlobs(blobs,el,btn){ stop(); unlock(); var st={stop:false,el:el,btn:btn,url:null}; playing=st; if(el) el.classList.add('au-on'); if(btn) btn.setAttribute('aria-pressed','true');
    var i=0; (function next(){ if(st.stop) return; if(st.url){ URL.revokeObjectURL(st.url); st.url=null } if(i>=blobs.length){ if(playing===st) stop(); return }
      st.url=URL.createObjectURL(blobs[i++]); A.onended=A.onerror=next; A.src=st.url; var pr=A.play(); if(pr&&pr.catch) pr.catch(function(){ if(playing===st) stop() }) })() }
  function sayToken(span,tok){ find(dial(span,tok.t),tok.t).then(function(b){ if(b) playBlobs([b],tok.rbs.length===1?tok.rbs[0]:span,null) }) }
  function saySpan(span,btn){ var toks=parse(span); if(!toks.length) return; var st=sentence(toks);
    find(dial(span,st),st).then(function(b){ if(b){ playBlobs([b],span,btn); return }
      Promise.all(toks.map(function(x){return find(dial(span,x.t),x.t)})).then(function(bs){ bs=bs.filter(Boolean); if(bs.length) playBlobs(bs,span,btn) }) }) }
  /* ▶ は、例（.copt）の中の最後に入れる（例のすぐ後ろの訳「…」を、ページの組み直しが見つけられるように、例の外には何も足さない）。字は入れず、三角は CSS で描く */
  var seen=new WeakSet();
  function buttons(root){ (root||document).querySelectorAll('span.copt').forEach(function(span){ if(seen.has(span)) return; seen.add(span);
      if(!span.querySelector('.rb') || span.closest('button,a,[data-go],#card,.fig,.frow,svg,.au-no')) return;
      if(span.parentNode.closest && span.parentNode.closest('span.copt')) return;
      var old=span.querySelectorAll('.au'); for(var i=0;i<old.length;i++) old[i].remove();
      var toks=parse(span); if(toks.length<2) return;
      var b=document.createElement('button'); b.type='button'; b.className='au'; b.setAttribute('aria-label','この例を読み上げる'); b.setAttribute('aria-pressed','false'); b.title='読み上げ';
      span.appendChild(b) }) }
  document.addEventListener('click',function(e){
    if(document.documentElement.getAttribute('data-au')==='off') return;
    var t=e.target; if(!(t instanceof Element)) return;
    var b=t.closest('.au'); if(b){ e.preventDefault(); e.stopPropagation(); unlock(); if(playing&&playing.btn===b){stop();return} var sp=b.closest('span.copt'); if(sp) saySpan(sp,b); return }
    var rb=t.closest('.rb'); if(!rb) return; if(rb.closest('button,a,[data-go],#card,.fig,.frow,svg,.au-no')) return;
    var span=rb.closest('span.copt'); if(!span) return; unlock(); while(span.parentNode.closest && span.parentNode.closest('span.copt')) span=span.parentNode.closest('span.copt');
    var toks=parse(span); for(var i=0;i<toks.length;i++){ var hit=false; for(var j=0;j<toks[i].rbs.length;j++){ var r=toks[i].rbs[j]; if(r===rb||r.contains(rb)||rb.contains(r)){hit=true;break} } if(hit){ sayToken(span,toks[i]); return } }
  });
  function init(){ index(HOME).then(function(ix){ if(!ix){ document.documentElement.setAttribute('data-au','off'); return } start() }) }
  function start(){ buttons(document); var R=window.__rs; if(R&&R.apply&&!R.__au){ var f=R.apply; R.apply=function(){ var r=f.apply(this,arguments); setTimeout(buttons,0); return r }; R.__au=1 }
    document.addEventListener('click',function(){ setTimeout(buttons,60) },true) }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
  /* 音声の一覧を作る道具（tools/audio/inv.js）と検査が使う */
  window.__au={parse:parse,dial:dial,sentence:sentence,K:K,hex:hex,buttons:buttons,
    inventory:function(){ var out=[]; document.querySelectorAll('span.copt').forEach(function(span){ if(!span.querySelector('.rb')) return; if(span.parentNode.closest && span.parentNode.closest('span.copt')) return;
        if(span.closest('button,a,[data-go],#card,.fig,.frow,svg,.au-no')) return;
        var toks=parse(span), sec=span.closest('section'); toks.forEach(function(x){ out.push({d:dial(span,x.t),t:x.t,k:'w',s:sec?sec.id:''}) }); if(toks.length>1){ var st=sentence(toks); out.push({d:dial(span,st),t:st,k:'s',s:sec?sec.id:''}) } }); return out }};
})();
</script>'''

SIL = '//MUxAAAAANIAAAAAExBTUUzLjEwMFVV//MUxAsAAANIAAAAAFVVVVVVVVVVVVVV//MUxBYAAANIAAAAAFVVVVVVVVVVVVVV//MUxCEAAANIAAAAAFVVVVVVVVVVVVVV//MUxCwAAANIAAAAAFVVVVVVVVVVVVVV'    # 0.06 秒の無音（MP3）
NOTE = {
 's': '<li class="au-note"><strong>音声</strong>：読みの付いた語を押すと、その語を読み上げます。二語以上の例には、後ろに ▶ が付きます。押すと例の全体を読み、もう一度押すと止まります。'
      '音声は人の声の録音ではなく、合成音声です（編者の読み上げエンジン。発音記号を音声合成モデル Kokoro-82M に直接入れて作ります）。'
      'サイード方言は、この教材のカタカナと同じ、大学の授業で使う読み方で読みます。引用するボハイラ方言の語は、コプト正教会の典礼の読み方（グレコ・ボハイラ式）です。'
      '合成音声なので、強勢や息つぎが不自然な所があります。音声のまだ無い語は、押しても鳴りません。</li>',
 'b': '<li class="au-note"><strong>音声</strong>：読みの付いた語を押すと、その語を読み上げます。二語以上の例には、後ろに ▶ が付きます。押すと例の全体を読み、もう一度押すと止まります。'
      '音声は人の声の録音ではなく、合成音声です（編者の読み上げエンジン。発音記号を音声合成モデル Kokoro-82M に直接入れて作ります）。'
      'ボハイラ方言は、コプト正教会の典礼の読み方（グレコ・ボハイラ式）で、教会の録音で確かめた実際の発音に寄せてあります。'
      'そのため、カタカナの読みと少し違って聞こえる所があります（有声音の前の <span class="copt" lang="cop">ⲡ</span> が [b] に、<span class="copt" lang="cop">ⲟⲩ</span> が [o] に近い、など）。'
      '引用するサイード方言の語は、大学の授業で使う読み方です。合成音声なので、強勢や息つぎが不自然な所があります。音声のまだ無い語は、押しても鳴りません。</li>'}

def apply(t, d):
    import restyle
    a = t.find('<script id="data"'); head, rest = (t[:a], t[a:]) if a >= 0 else (t, '')
    oth = 'b' if d == 's' else 's'; n = [0, 0]
    OPEN = '<span class="copt" lang="cop">'
    def mark(m):
        n[0] += 1
        h = restyle.HEAD.search(head, m.end(), m.end() + 1500)
        if not h: return m.group(0)
        nxt = head.find(OPEN, m.end())
        if 0 <= nxt < h.start(): return m.group(0)                 # 読みの付いた語が、この例の中に無い
        w = restyle.word_at(head, h.end())
        if not w or restyle.dialect_of(head, h.start(), w, d) != oth: return m.group(0)
        n[1] += 1
        return '<span class="copt" lang="cop" data-d="%s">' % oth
    head = re.sub(re.escape(OPEN), mark, head)
    # 序「表記の約束」に、音声の説明を一項目（合成音声であること、どの読み方か）
    mk = '（文法23「語のまとまりと書き方」）。</li>' if d == 's' else '（文法23「語のまとまりと書き方」、付録C）。</li>'; assert head.count(mk) == 1, (d, head.count(mk))
    head = head.replace(mk, mk + '\n' + NOTE[d])
    t = head + rest
    assert t.count('</body>') == 1
    js = JS.replace('%HOME%', d).replace('%NP%', str(NPACK)).replace('%SIL%', SIL)
    t = t.replace('</body>', CSS + '\n' + js + '\n</body>')
    print(d, 'audio: copt spans', n[0], 'other dialect', n[1])
    return t

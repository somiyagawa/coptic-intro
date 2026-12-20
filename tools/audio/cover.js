/* 音声の行き渡りを調べる：ページを（音声を取れるように）http で開き、章を一つずつ表示して、画面に出ている語と例のうち、音声の無いものを数える。
   使い方: リポジトリの直下で python3 -m http.server 8765 を立ててから  node tools/audio/cover.js [http://127.0.0.1:8765] */
const {chromium}=require('playwright');
(async()=>{ const base=process.argv[2]||'http://127.0.0.1:8765'; const b=await chromium.launch();
  for(const f of ['sahidic.html','bohairic.html']){ const p=await b.newPage({viewport:{width:1100,height:900}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
    await p.goto(base+'/'+f); await p.waitForTimeout(1200);
    const r=await p.evaluate(async()=>{ const A=window.__au, ix={b:await (await fetch('audio/b/index.json')).json(), s:await (await fetch('audio/s/index.json')).json()};
      const ids=[...document.querySelectorAll('section.view')].map(s=>s.id).filter(id=>document.querySelector('[data-go="'+id+'"]')); const out={w:0,wm:0,s:0,sm:0,btn:0,miss:{},off:document.documentElement.getAttribute('data-au')};
      for(const id of ids){ document.querySelector('[data-go="'+id+'"]').click(); await new Promise(z=>setTimeout(z,90)); const sec=document.getElementById(id);
        sec.querySelectorAll('.step').forEach(s=>s.hidden=false); A.buttons(sec); out.btn+=sec.querySelectorAll('.au').length;
        sec.querySelectorAll('span.copt').forEach(sp=>{ if(!sp.querySelector('.rb')||sp.parentNode.closest('span.copt')||sp.closest('button,a,[data-go],#card,.fig,.frow,svg,.au-no')) return; const toks=A.parse(sp);
          toks.forEach(x=>{ out.w++; const d=A.dial(sp,x.t); if(!ix[d][A.hex(A.K(d+'|'+x.t.normalize('NFC')))]){ out.wm++; out.miss[d+':'+x.t]=(out.miss[d+':'+x.t]||0)+1 } });
          if(toks.length>1){ out.s++; const st=A.sentence(toks), d=A.dial(sp,st); if(!ix[d][A.hex(A.K(d+'|'+st.normalize('NFC')))]){ out.sm++; if(out.sm<=6) out.miss['例 '+id+' '+d+':'+st.slice(0,60)]=1 } } }) }
      return out });
    const m=Object.entries(r.miss).sort((a,b)=>b[1]-a[1]);
    console.log(f,'語',r.w,'うち音声なし',r.wm,'／例',r.s,'うち音声なし',r.sm,'／▶',r.btn,'／ページのエラー',errs.length,r.off||''); console.log('  ',m.slice(0,40).map(x=>x[0]+'×'+x[1]).join('  '));
    await p.close() }
  await b.close() })();

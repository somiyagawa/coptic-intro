/* 音声を作る語と例の一覧を、ページ自身のスクリプト（window.__au.inventory）で作る。
   使い方: node tools/audio/inv.js <出力.json>   （sahidic.html と bohairic.html の両方を読む。重なりは一つにまとめる） */
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
  const root=path.resolve(__dirname,'..','..'); const b=await chromium.launch(); const all=new Map(); const errs=[];
  for(const f of ['sahidic.html','bohairic.html']){
    const p=await b.newPage(); p.on('pageerror',e=>errs.push(f+': '+e.message));
    await p.goto('file://'+path.join(root,f)); await p.waitForTimeout(800);
    // 開いた直後の形と、章を表示した後の形（ページの組み直しで、講読本文の行や練習の解答の区切りが少し変わる）の両方を数える
    const items=await p.evaluate(async()=>{ const A=window.__au, key=x=>Object.assign(x,{key:A.hex(A.K(x.d+'|'+x.t.normalize('NFC')))}); let out=A.inventory().map(key);
      const ids=[...document.querySelectorAll('section.view')].map(s=>s.id).filter(id=>document.querySelector('[data-go="'+id+'"]'));
      for(const id of ids){ document.querySelector('[data-go="'+id+'"]').click(); await new Promise(z=>setTimeout(z,90)) }
      return out.concat(A.inventory().map(key)) });
    for(const x of items){ const id=x.d+'|'+x.t; if(!all.has(id)) all.set(id,{d:x.d,t:x.t,k:x.k,key:x.key,n:0,where:f[0]+':'+x.s}); const o=all.get(id); o.n++; if(x.k==='s') o.k='s' }
    console.log(f,'items',items.length); await p.close();
  }
  const out=[...all.values()]; fs.writeFileSync(process.argv[2],JSON.stringify(out));
  const c=(d,k)=>out.filter(x=>x.d===d&&x.k===k).length;
  console.log('distinct',out.length,'S words',c('s','w'),'S sentences',c('s','s'),'B words',c('b','w'),'B sentences',c('b','s'),'page errors',errs.length,errs.slice(0,3));
  await b.close();
})();

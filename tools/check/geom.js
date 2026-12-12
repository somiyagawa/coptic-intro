// geometry checks: rows of readings / words / glosses line up; table columns share a left edge; readings do not overlap
const {chromium}=require('playwright');
const base=process.argv[2], mode=process.argv[3]||'', width=+(process.argv[4]||1280);
(async()=>{const b=await chromium.launch();
for(const file of ['sahidic.html','bohairic.html']){
 const p=await b.newPage({viewport:{width:width,height:900}}); p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+base+'/'+file); await p.waitForTimeout(600);
 if(mode) await p.evaluate((mode)=>{const R=window.__rs; mode.split(',').forEach(kv=>{const [k,v]=kv.split('='); R.S[k]=(v==='true'?true:v==='false'?false:v)}); R.apply()},mode);
 const ids=await p.evaluate(()=>[...document.querySelectorAll('section.view')].map(s=>s.id).filter(id=>document.querySelector('[data-go="'+id+'"]')));
 const tot={lineRow:0,lineBad:0,cols:0,colBad:0,rows:0,rowBad:0,ov:0,figs:0,figBad:0}; const ex={lineBad:[],colBad:[],rowBad:[],ov:[],figBad:[]};
 for(const id of ids){
  await p.evaluate((id)=>document.querySelector('[data-go="'+id+'"]').click(),id);
  const r=await p.evaluate((id)=>{
   const sec=document.getElementById(id); const steps=[...sec.querySelectorAll('.step')]; const was=steps.map(s=>s.hidden); steps.forEach(s=>s.hidden=false);
   const hid=[...sec.querySelectorAll('.ans[hidden]')]; hid.forEach(a=>a.hidden=false);
   const out={lineRow:0,lineBad:0,cols:0,colBad:0,rows:0,rowBad:0,ov:0,figs:0,figBad:0,ex:{lineBad:[],colBad:[],rowBad:[],ov:[],figBad:[]}};
   const R=e=>e.getBoundingClientRect(); const vis=e=>{const r=R(e);return r.width>0&&r.height>0};
   const txt=e=>e.textContent.replace(/\s+/g,' ').slice(0,36);
   function textRect(e){const rg=document.createRange(); rg.selectNodeContents(e); return rg.getBoundingClientRect()}
   // (a) display lines
   sec.querySelectorAll('.igt-l,.igx-l,.vl,blockquote').forEach(line=>{
     if(line.tagName==='BLOCKQUOTE'&&line.querySelector('.vl')) return;
     const ws=[...line.querySelectorAll('.rb')].filter(vis); const rows=new Map();
     ws.forEach(w=>{const rw=w.querySelector('.rw'); if(!rw) return; const y=Math.round(R(w).top/8); const k=[...rows.keys()].find(k=>Math.abs(k-y)<=3); const kk=k===undefined?y:k; if(!rows.has(kk)) rows.set(kk,[]); rows.get(kk).push(w)});
     rows.forEach(list=>{ if(list.length<2) return; out.lineRow++;
       const tops=list.map(w=>R(w.querySelector('.rw')).top), rts=list.map(w=>{const t=w.querySelector('.rt'); return t&&vis(t)?R(t).top:null}).filter(x=>x!==null), gls=list.map(w=>{const g=w.querySelector('.gl'); return g&&vis(g)?R(g).top:null}).filter(x=>x!==null);
       const sp=a=>a.length?Math.max(...a)-Math.min(...a):0;
       if(sp(tops)>1.5||sp(rts)>1.5||sp(gls)>1.5){ out.lineBad++; if(out.ex.lineBad.length<3) out.ex.lineBad.push(id+': '+txt(line)+' Δrw='+sp(tops).toFixed(1)+' Δrt='+sp(rts).toFixed(1)+' Δgl='+sp(gls).toFixed(1)) } });
   });
   // (b) tables: per column left edge of the first content; per row baseline of the Coptic words
   sec.querySelectorAll('table').forEach(tb=>{
     const trs=[...tb.querySelectorAll('tbody tr')]; const ncol=Math.max(0,...trs.map(tr=>tr.children.length));
     for(let c=0;c<ncol;c++){ const xs=[];
       trs.forEach(tr=>{const td=tr.children[c]; if(!td||td.colSpan>1||!vis(td)||(td.classList.contains('lh')||td.classList.contains('pr'))) return; const tw=document.createTreeWalker(td,NodeFilter.SHOW_TEXT,{acceptNode:n=>(n.data.trim()&&!n.parentElement.closest('.rt,.gl,.gp,.w0'))?1:2}); const n=tw.nextNode(); if(!n) return; const rg=document.createRange(); rg.setStart(n,n.data.search(/\S/)); rg.setEnd(n,n.data.search(/\S/)+1); const x=rg.getClientRects()[0]; if(x) xs.push([x.left-R(td).left,td]) });
       if(xs.length<2) continue; out.cols++; const v=xs.map(a=>a[0]); const d=Math.max(...v)-Math.min(...v);
       if(d>2.5){ out.colBad++; if(out.ex.colBad.length<4){ const mx=xs.find(a=>a[0]===Math.max(...v)); out.ex.colBad.push(id+' col'+c+' Δ='+d.toFixed(1)+' e.g. '+txt(mx[1])) } } }
     trs.forEach(tr=>{ const ys=[]; [...tr.children].forEach(td=>{ if((td.classList.contains('lh')||td.classList.contains('pr'))) return; const w=td.querySelector('.copt'); if(!w||!vis(td)) return; const tw=document.createTreeWalker(td,NodeFilter.SHOW_TEXT,{acceptNode:n=>(n.data.trim()&&n.parentElement.closest('.copt')&&!n.parentElement.closest('.rt,.gl,.gp,.w0,sup'))?1:2}); const n=tw.nextNode(); if(!n) return; const rg=document.createRange(); rg.selectNodeContents(n); const x=rg.getClientRects()[0]; if(x) ys.push(x.bottom) });
       if(ys.length<2) return; out.rows++; const d=Math.max(...ys)-Math.min(...ys); if(d>2.5){ out.rowBad++; if(out.ex.rowBad.length<4) out.ex.rowBad.push(id+' Δ='+d.toFixed(1)+' '+txt(tr)) } });
   });
   // (c) overlapping readings
   const rts=[...sec.querySelectorAll('.rt')].filter(vis); let prev=null;
   rts.forEach(rt=>{ const spans=[...rt.children].filter(vis); if(!spans.length) return; const rc=spans.map(textRect); const box={l:Math.min(...rc.map(r=>r.left)),r:Math.max(...rc.map(r=>r.right)),t:Math.min(...rc.map(r=>r.top)),b:Math.max(...rc.map(r=>r.bottom))};
     if(prev&&Math.abs(prev.t-box.t)<4&&box.l<prev.r-1.5&&box.r>prev.l+1.5&&prev.el.closest('td,th,p,li,.frow,.fcap,div')===rt.closest('td,th,p,li,.frow,.fcap,div')){ out.ov++; if(out.ex.ov.length<5) out.ex.ov.push(id+': '+prev.el.textContent+' ∩ '+rt.textContent+' ('+(prev.r-box.l).toFixed(1)+'px) in '+(rt.closest('td,th')?'cell':rt.closest('.fig')?'fig':rt.closest('.igt-l,.igx-l,blockquote')?'line':'prose')) }
     prev=Object.assign(box,{el:rt}) });
   // (d) figures: word baselines across the cards of one row
   sec.querySelectorAll('.fblks').forEach(f=>{ const ys=[...f.querySelectorAll('.blk .bc')].filter(vis).map(bc=>{const tw=document.createTreeWalker(bc,NodeFilter.SHOW_TEXT,{acceptNode:n=>(n.data.trim()&&!n.parentElement.closest('.rt,.gl,.gp,.w0'))?1:2}); const n=tw.nextNode(); if(!n) return null; const rg=document.createRange(); rg.selectNodeContents(n); const x=rg.getClientRects()[0]; return x?x.bottom:null}).filter(x=>x!==null);
     if(ys.length<2) return; const rowsY=new Map(); ys.forEach(y=>{const k=[...rowsY.keys()].find(k=>Math.abs(k-y)<30); rowsY.set(k===undefined?y:k,(rowsY.get(k===undefined?y:k)||[]).concat(y))});
     rowsY.forEach(a=>{ if(a.length<2) return; out.figs++; const d=Math.max(...a)-Math.min(...a); if(d>2){ out.figBad++; if(out.ex.figBad.length<3) out.ex.figBad.push(id+' Δ='+d.toFixed(1)+' '+txt(f)) } }) });
   steps.forEach((s,i)=>s.hidden=was[i]); hid.forEach(a=>a.hidden=true); return out},id);
  for(const k in tot){ tot[k]+=r[k] } for(const k in ex){ ex[k]=ex[k].concat(r.ex[k]).slice(0,8) }
 }
 console.log(file,mode,width,JSON.stringify(tot)); for(const k in ex) if(ex[k].length) console.log('  '+k+':\n    '+ex[k].join('\n    '));
 await p.close();}
await b.close()})()

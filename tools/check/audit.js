const {chromium}=require('playwright');
const base=process.argv[2];
(async()=>{const b=await chromium.launch();
for(const f of ['sahidic.html','bohairic.html']){
 const p=await b.newPage({viewport:{width:1100,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('file://'+base+'/'+f);await p.waitForTimeout(1200);
 const res=await p.evaluate(async()=>{
   const ids=[...document.querySelectorAll('section.view')].map(s=>s.id).filter(i=>/^(l\d+|gr\d+|apx|intro|bib)/.test(i));
   const out={igx:0,igt:0,pt:0,vs:0,vt:0,trp:0,flags:[],prev:{},next:{},t0:performance.now(),slow:[]};
   for(const id of ids){
     const t=performance.now(); location.hash='#'+id; document.querySelector('[data-go="'+id+'"]').click(); const dt=performance.now()-t; if(dt>150) out.slow.push(id+':'+Math.round(dt));
     const sec=document.getElementById(id);
     out.igx+=sec.querySelectorAll('.igx').length; out.igt+=sec.querySelectorAll('li.igt').length; out.pt+=sec.querySelectorAll('li.pt').length; out.vs+=sec.querySelectorAll('.vs').length; out.vt+=sec.querySelectorAll('.vt').length; out.trp+=sec.querySelectorAll('.trp').length;
     sec.querySelectorAll('.igx').forEach(g=>{
       let pv=g.previousSibling, nx=g.nextSibling;
       const ptxt=pv?(pv.nodeType===3?pv.data:(pv.classList&&pv.classList.contains('igx')?'[IGX]':'<'+pv.tagName+'>')):'[START]';
       const ntxt=nx?(nx.nodeType===3?nx.data:(nx.classList&&nx.classList.contains('igx')?'[IGX]':'<'+nx.tagName+'>')):'[END]';
       const pe=ptxt.trim().slice(-1)||'[ws]', ns=ntxt.trim().slice(0,1)||'[ws]';
       out.prev[pe]=(out.prev[pe]||0)+1; out.next[ns]=(out.next[ns]||0)+1;
       if(/^[、。）」，．]/.test(ntxt.trim())||/[（「]$/.test(ptxt.trim())) out.flags.push(id+' :: '+ptxt.slice(-30)+' ⟦'+g.querySelector('.igx-t').textContent.slice(0,20)+'⟧ '+ntxt.slice(0,30));
     });
     // empty pt-b or pt-b ending with colon and nothing after
     sec.querySelectorAll('.pt-b').forEach(b=>{ if(!b.textContent.trim()) out.flags.push(id+' EMPTY pt-b '+b.previousSibling.textContent) });
     sec.querySelectorAll('.igt-t,.igx-t').forEach(t=>{ if(!/^「[\s\S]*」$/.test(t.textContent)) out.flags.push(id+' BADTR '+t.textContent.slice(0,40)) });
     sec.querySelectorAll('.igx-s').forEach(t=>{ if(t.textContent.length>70) out.flags.push(id+' LONGREF '+t.textContent.slice(0,90)) });
   }
   out.total=Math.round(performance.now()-out.t0); return out;
 });
 console.log(f,JSON.stringify({igx:res.igx,igt:res.igt,pt:res.pt,vs:res.vs,vt:res.vt,trp:res.trp,total:res.total,slow:res.slow}),'\nprev',JSON.stringify(res.prev),'\nnext',JSON.stringify(res.next));
 console.log('flags',res.flags.length); res.flags.slice(0,40).forEach(x=>console.log('  ',x)); if(errs.length) console.log('ERRS',errs.slice(0,5));
 await p.close();}
await b.close()})()

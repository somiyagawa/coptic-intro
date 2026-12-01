const {chromium}=require('playwright');
const base=process.argv[2];
(async()=>{const b=await chromium.launch();
for(const f of ['sahidic.html','bohairic.html']){
 const ctx=await b.newContext({viewport:{width:1100,height:1000}});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('file://'+base+'/'+f+'#l5');await p.waitForTimeout(1200);
 const tab=async t=>{await p.evaluate((tab)=>{const s=[...document.querySelectorAll('.view:not([hidden]) button.stab')].filter(e=>e.textContent.includes(tab));s[0]&&s[0].click()},t);await p.waitForTimeout(300)};
 await tab('例文');
 const vis=()=>p.evaluate(()=>{const w=document.querySelector('.view:not([hidden]) .step:not([hidden]) .igt-l .rb.g');const d=s=>{const e=w.querySelector(s);return e?getComputedStyle(e).display:'-'};return {attr:document.documentElement.getAttribute('data-gloss'),gl:d('.gl'),gp:d('.gp'),rl:d('.rl'),rk:d('.rk'),w0:d('.w0'),w1:d('.w1')}});
 console.log(f,'init',JSON.stringify(await vis()));
 for(const k of ['gp','gl','latin','kana','seg']){await p.click('.view:not([hidden]) .vbar .vb[data-k="'+k+'"]');}
 console.log(' all off',JSON.stringify(await vis()), await p.evaluate(()=>[...document.querySelectorAll('.view:not([hidden]) .vbar .vb')].map(b=>b.getAttribute('aria-pressed')).join(',')));
 for(const k of ['gp','gl','latin','kana','seg']){await p.click('.view:not([hidden]) .vbar .vb[data-k="'+k+'"]');}
 console.log(' back on',JSON.stringify(await vis()), 'setpanel gl checked', await p.evaluate(()=>document.getElementById('st-gl').checked));
 // gloss scope
 await tab('詳説');
 const proseGl=()=>p.evaluate(()=>{const w=[...document.querySelectorAll('.view:not([hidden]) .step:not([hidden]) .pt-b .rb.g')].find(x=>!x.closest('.igx'));return w?getComputedStyle(w.querySelector('.gl')).display:'none-found'});
 console.log(' prose gl (ex)',await proseGl());
 await p.evaluate(()=>{const s=document.getElementById('st-gloss');s.value='every';s.dispatchEvent(new Event('change'))});
 console.log(' prose gl (every)',await proseGl(), await p.evaluate(()=>document.documentElement.getAttribute('data-gloss')));
 await p.evaluate(()=>{const s=document.getElementById('st-gloss');s.value='off';s.dispatchEvent(new Event('change'))});
 console.log(' off:',JSON.stringify(await p.evaluate(()=>{const w=document.querySelector('.view:not([hidden]) .igx .rb.g');return w?getComputedStyle(w.querySelector('.gl')).display:'?'})));
 await p.evaluate(()=>{const s=document.getElementById('st-gloss');s.value='all';s.dispatchEvent(new Event('change'))});
 // reload: persistence
 await p.reload();await p.waitForTimeout(1000);console.log(' after reload attr',await p.evaluate(()=>document.documentElement.getAttribute('data-gloss')), 'vbar pressed', await p.evaluate(()=>{const v=document.querySelector('.view:not([hidden]) .vbar');return v?[...v.querySelectorAll('.vb')].map(b=>b.getAttribute('aria-pressed')).join(','):'novbar'}));
 // translation hide
 await p.evaluate(()=>{location.hash='#l20'});await p.evaluate(()=>document.querySelector('[data-go="l20"]').click());await p.waitForTimeout(400);await tab('本文');
 await p.evaluate(()=>{const s=document.getElementById('st-tr');s.value='hide';s.dispatchEvent(new Event('change'))});
 const blur=()=>p.evaluate(()=>{const v=document.querySelector('.view:not([hidden]) .vt');return getComputedStyle(v).filter});
 console.log(' tr hide filter',await blur()); await p.click('.view:not([hidden]) .vt'); console.log(' after click',await blur());
 await p.evaluate(()=>{const s=document.getElementById('st-tr');s.value='show';s.dispatchEvent(new Event('change'))});
 // quiz keys
 await p.evaluate(()=>document.querySelector('[data-go="l5"]').click());await p.waitForTimeout(300);await tab('クイズ');
 await p.keyboard.press('2');await p.waitForTimeout(200);
 console.log(' quiz after key 2:',await p.evaluate(()=>{const v=document.querySelector('.view:not([hidden]) .step:not([hidden])');return [v.querySelector('.q-fb').className, v.querySelector('.q-fb').textContent, [...v.querySelectorAll('.opt')].map(o=>o.className).join('|')]}));
 // search
 await p.fill('#q','関係節');await p.waitForTimeout(500);console.log(' search:',await p.evaluate(()=>document.getElementById('search-title').textContent));
 // general quiz & cards
 await p.fill('#q','');await p.evaluate(()=>document.querySelector('[data-go="quiz"]').click());await p.waitForTimeout(300);await p.screenshot({path:(process.env.SHOTS||require('os').tmpdir())+'/n_quiz_'+f[0]+'.png'});
 await p.evaluate(()=>document.querySelector('[data-go="cards"]').click());await p.waitForTimeout(300);await p.click('#card');await p.screenshot({path:(process.env.SHOTS||require('os').tmpdir())+'/n_cards_'+f[0]+'.png'});
 console.log(' errs',errs);
 await ctx.close();}
await b.close()})()

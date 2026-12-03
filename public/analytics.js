'use strict';
(()=>{
const footer=document.querySelector('footer');if(!footer)return;
const settings=document.createElement('button');settings.type='button';settings.textContent='Visitor analytics preferences';footer.append(document.createTextNode(' · '),settings);
const prompt=document.createElement('section');prompt.className='analytics-consent';prompt.hidden=true;
const p=document.createElement('p');p.textContent='Allow optional visitor analytics? We use first-party session statistics to understand visits, time and product clicks. No advertising trackers, form contents or account identities.';
const accept=document.createElement('button'),decline=document.createElement('button');accept.type=decline.type='button';accept.textContent='Allow analytics';decline.textContent='No thanks';prompt.append(p,accept,decline);footer.before(prompt);
let enabled=false,sid='',last=performance.now(),lastActivity=performance.now(),interval=null;
const get=k=>{try{return localStorage.getItem(k)}catch{return null}};
const store=(k,v)=>{try{localStorage.setItem(k,v)}catch{}};
let source='direct';try{const host=new URL(document.referrer).hostname.toLowerCase();if(host!==location.hostname)source=/(^|\.)google\./.test(host)?'google':/(^|\.)facebook\.com$/.test(host)?'facebook':/(^|\.)instagram\.com$/.test(host)?'instagram':/(^|\.)bing\.com$/.test(host)?'bing':'other'}catch{}
const device=matchMedia('(max-width: 767px)').matches?'mobile':'desktop';
const blocked=navigator.globalPrivacyControl===true||navigator.doNotTrack==='1';
const page=location.pathname;
function send(event,target='general',seconds=0){if(!enabled||!sid)return;const body=JSON.stringify({id:crypto.randomUUID(),session:sid,event,target,seconds,source,device});fetch('/api/visitor-event',{method:'POST',headers:{'Content-Type':'application/json'},body,keepalive:true}).catch(()=>{})}
function tick(){const now=performance.now(),seconds=Math.min(30,Math.floor((now-last)/1000));last=now;if(!document.hidden&&now-lastActivity<60000&&seconds>0)send('heartbeat',page,seconds)}
function start(){if(enabled||blocked||!crypto.randomUUID)return;enabled=true;try{sid=sessionStorage.getItem('tdot-analytics-session')||crypto.randomUUID();sessionStorage.setItem('tdot-analytics-session',sid);const previous=sessionStorage.getItem('tdot-analytics-source');if(previous)source=previous;else sessionStorage.setItem('tdot-analytics-source',source)}catch{sid=crypto.randomUUID()}last=lastActivity=performance.now();send('page_view',page);interval=setInterval(tick,15000)}
function stop(){enabled=false;clearInterval(interval);sid='';try{sessionStorage.removeItem('tdot-analytics-session');sessionStorage.removeItem('tdot-analytics-source')}catch{}}
accept.onclick=()=>{store('tdot-analytics-consent','yes');prompt.hidden=true;start()};
decline.onclick=()=>{store('tdot-analytics-consent','no');prompt.hidden=true;stop()};
settings.onclick=()=>{prompt.hidden=!prompt.hidden;if(!prompt.hidden)prompt.scrollIntoView({block:'nearest'})};
if(blocked){settings.hidden=true;return}
const choice=get('tdot-analytics-consent');if(choice==='yes')start();else if(choice!=='no')prompt.hidden=false;
document.addEventListener('pointerdown',()=>{lastActivity=performance.now()},{passive:true});
document.addEventListener('keydown',()=>{lastActivity=performance.now()});
document.addEventListener('scroll',()=>{lastActivity=performance.now()},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden){const seconds=Math.min(30,Math.floor((performance.now()-last)/1000));if(seconds>0&&performance.now()-lastActivity<60000)send('heartbeat',page,seconds)}last=performance.now()});
document.addEventListener('click',e=>{const b=e.target.closest('button,a,summary');if(!b||!enabled)return;const product=b.closest('[data-product-ids]')?.dataset.productIds?.split(',')[0]||'general';
if(b.dataset.quoteIds){try{for(const id of JSON.parse(b.dataset.quoteIds).slice(0,20))send('add_quote',id)}catch{}}
else if(b.dataset.colourCode||b.classList.contains('colour-choice'))send('colour',b.closest('[data-product-colour]')?.dataset.productColour||product);
else if(b.matches('summary')&&b.closest('.size-disclosure'))send('sizes',product);
else if(b.id==='submit')send('estimate');
else if(b.id==='request-button')send('order_request');
else if(b.matches('a[href^="/gallery/"],a[href="#gallery"],.gallery-link'))send('gallery');
else if(b.matches('a[href="#cart"],a[href="/#cart"]'))send('quote_cart');
else if(b.matches('a[href="/account"]'))send('account');
else if(b.matches('a[href="/policies"]'))send('policies');
else if(b.matches('a[href^="mailto:"]'))send('contact');
},true);
document.addEventListener('change',e=>{if(['category','mode','fulfilment'].includes(e.target.id))send(e.target.id)});
})();

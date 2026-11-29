'use strict';
const el=id=>document.getElementById(id), money=n=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(n/100);let products=[],cart=new Map();
function node(tag,text,cls){const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n;}
function render(){el('products').replaceChildren();for(const p of products.filter(p=>!el('category').value||p.category===el('category').value)){const c=node('article','','product'),a=node('a','View concept gallery','gallery-link');a.href='#gallery';const b=node('button','Add to quote');b.onclick=()=>{cart.set(p.id,Math.min(20,(cart.get(p.id)||0)+1));renderCart()};c.append(a,node('h3',p.name),node('p',p.size),node('p',money(p.sale)+' purchase · '+money(p.rental)+'/day'),b);el('products').append(c)}}
function renderCart(){const mode=el('mode').value;el('dateWrap').hidden=mode!=='rental';el('items').replaceChildren();let total=0,count=0;for(const [id,q] of cart){const p=products.find(p=>p.id===id);if(!p)continue;total+=p[mode]*q;count+=q;const l=node('div','','line'),qty=node('input');qty.type='number';qty.min=1;qty.max=20;qty.value=q;qty.setAttribute('aria-label','Quantity for '+p.name);qty.onchange=()=>{cart.set(id,Math.max(1,Math.min(20,Math.trunc(Number(qty.value)||1))));renderCart()};const rm=node('button','Remove');rm.onclick=()=>{cart.delete(id);renderCart()};l.append(node('span',p.name+' — '+money(p[mode])),qty,rm);el('items').append(l)}el('count').textContent=count;el('total').textContent='Estimated subtotal: '+money(total);el('submit').disabled=!cart.size;}
el('category').onchange=render;el('mode').onchange=renderCart;el('submit').onclick=async()=>{el('submit').disabled=true;el('status').textContent='Saving test quote…';try{const r=await fetch('/api/test-quotes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:el('mode').value,event_date:el('date').value||null,items:Array.from(cart,([id,qty])=>({id,qty}))})});const d=await r.json();if(!r.ok)throw Error(d.error);el('status').textContent='Test quote saved: '+d.reference+' · '+money(d.subtotal)+'. No payment or booking made.'}catch(e){el('status').textContent=e.message}finally{el('submit').disabled=!cart.size}};
fetch('/api/catalogue').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{products=d.products;for(const cat of new Set(products.map(p=>p.category))){const o=node('option',cat);o.value=cat;el('category').append(o)}render();renderCart()}).catch(()=>{el('products').textContent='Catalogue unavailable. Refresh to retry.'});

/* Gallery detail sheet: concept-to-product associations remain unverified. */
const detail=document.createElement('dialog');
detail.className='product-detail';
detail.setAttribute('aria-labelledby','detail-title');
const close=node('button','Close'); close.type='button'; close.onclick=()=>detail.close();
const heading=node('h2'); heading.id='detail-title';
const picture=node('img'); picture.alt='';
const info=node('div'); const full=node('a','View full-size picture'); full.target='_blank'; full.rel='noopener';
detail.append(close,heading,picture,full,info); document.body.append(detail);
detail.addEventListener('click',e=>{if(e.target===detail)detail.close()});
function showDetails(title,img,link,items,concept){
 heading.textContent=title; picture.hidden=!img; if(img)picture.src=img;
 full.hidden=!link; if(link)full.href=link;
 info.replaceChildren();
 if(concept && !items.length){info.append(node('p','Unit name: Pending confirmation'),node('p','Size: Pending confirmation'),node('p','Purchase price: Pending confirmation'),node('p','Rental price: Pending confirmation'));}
 if(!concept && !items.length){info.append(node('p','Catalogue is loading or unavailable. Close and retry.'));}
 for(const p of items){
  const unit=node('article','','detail-unit');
  unit.append(node('h3',p.name),node('p','Size: '+p.size),node('p','Purchase: '+money(p.sale)),node('p','Rental: '+money(p.rental)+' / day'));
  info.append(unit);
 }
 if(!detail.open)detail.showModal();
}
document.querySelectorAll('.gallery figure').forEach((figure,i)=>{
 const link=figure.querySelector('a'), img=link.querySelector('img');
 const title='Design set '+(i+1);
 const caption=node('figcaption',title+' · View details');figure.append(caption);
 link.setAttribute('aria-label','View details for '+title);
 link.addEventListener('click',e=>{e.preventDefault();showDetails(title,img.src,link.href,[],true)});
 caption.addEventListener('click',()=>link.click());
});
document.getElementById('products').addEventListener('click',e=>{
 const card=e.target.closest('.product');if(!card||e.target.closest('button,a,input,select'))return;
 const p=products.find(p=>p.name===card.querySelector('h3')?.textContent);if(p)showDetails(p.name,'','',[p],false);
});

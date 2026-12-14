'use strict';
const el=id=>document.getElementById(id), money=n=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(n/100);let products=[],cart=new Map(),colours=[],chosenColours=new Map();
const colourExtra=(code,mode)=>code==='001'?0:(mode==='rental'?1999:5999);
const extraLabel=(code,mode)=>code==='001'?'Included':'+'+money(colourExtra(code,mode));
function node(tag,text,cls){const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n;}
function sizePicker(items){const d=node('details','','size-disclosure');d.append(node('summary','View all sizes / dimensions'));for(const p of items)d.append(node('p',p.name+' — '+p.size));return d;}

function quoteButton(ids,label='Add to quote'){
 const b=node('button',label,'quote-add');b.type='button';
 b.dataset.quoteIds=JSON.stringify(ids);b.dataset.quoteLabel=label;
 b.onclick=()=>{for(const id of ids){if(!cart.has(id))cart.set(id,1)}renderCart()};
 refreshQuoteButton(b);return b;
}
function refreshQuoteButton(b){
 const ids=JSON.parse(b.dataset.quoteIds),added=ids.every(id=>cart.has(id));
 b.disabled=added;b.classList.toggle('quote-added',added);
 b.textContent=added?(ids.length===1?'✓ Added to quote ('+cart.get(ids[0])+')':'✓ Package added'):b.dataset.quoteLabel;
}
function syncQuoteButtons(){document.querySelectorAll('button[data-quote-ids]').forEach(refreshQuoteButton)}


function productColourControls(p){
 const root=node('details','','product-colour-controls');root.dataset.productColour=p.id;
 const label=node('summary','Choose your colour');
 const selected=node('p','','product-colour-selected');selected.setAttribute('role','status');
 const price=node('p','','product-colour-price');
 const grid=node('div','','quick-colour-grid');
 const more=node('details','','extra-colours');more.append(node('summary','More purchase colours'));
 const extra=node('div','','quick-colour-grid');more.append(extra);
 const make=(code,name,hex)=>{
  const b=node('button','','quick-colour');b.type='button';b.dataset.colourCode=code;
  const sw=node('span','','quick-swatch swatch-'+code);sw.setAttribute('aria-hidden','true');
  b.append(sw,node('span',name),node('small',code+' · '+extraLabel(code,el('mode').value)));
  b.title=name+' '+hex;b.setAttribute('aria-label',name+', code '+code+', '+extraLabel(code,el('mode').value));
  b.onclick=()=>{chosenColours.set(p.id,code);if(Number(code)>6){el('mode').value='sale'}renderCart()};
  return b;
 };
 for(const [code,name,hex] of colours.slice(0,6))grid.append(make(code,name,hex));
 for(const [code,name,hex] of colours.slice(6))extra.append(make(code,name,hex));
 root.append(label,selected,grid,more,price);
 return root;
}
function syncProductColours(){
 const mode=el('mode').value;
 // Apply the same rental palette restrictions to selections made before adding to the cart.
 if(mode==='rental')for(const [id,code] of chosenColours){if(Number(code)>6)chosenColours.set(id,'001')}
 document.querySelectorAll('[data-product-colour]').forEach(root=>{
  const p=products.find(x=>x.id===root.dataset.productColour);if(!p)return;
  const code=chosenColours.get(p.id)||'001',colour=colours.find(x=>x[0]===code)||colours[0];if(!colour)return;
  root.querySelector('.product-colour-selected').textContent='Selected: '+colour[1]+' ('+colour[0]+')';
  root.querySelector('.product-colour-price').textContent=money(p.sale+colourExtra(code,'sale'))+' purchase · '+(Number(code)>6?'Purchase only':money(p.rental+colourExtra(code,'rental'))+'/day');
  root.querySelectorAll('button[data-colour-code]').forEach(b=>{const k=b.dataset.colourCode;b.setAttribute('aria-pressed',String(k===code));b.querySelector('small').textContent=k+' · '+(k==='001'?'Included':Number(k)>6?'+$59.99 sale':'+$59.99 sale / +$19.99 rental');b.setAttribute('aria-label',b.title+', '+b.querySelector('small').textContent)});
  root.querySelector('.extra-colours').hidden=mode==='rental';
 });
}

const collections=[["Classic Arch Backdrop Package",["BP02-S","BP02-M","BP02-L"],"/gallery/33CD7158-0B0F-4C1C-B7DE-E708CF328CC2.png?preview=1"],["Rectangle Backdrop Package",["BP01-S","BP01-M","BP01-L"],null],["Cake Stand Package",["CS-S","CS-M","CS-L"],null],["Classic Portable Bar",["PB01"],"/gallery/85DC525A-45C7-45DE-A253-A066D2C526DF.png?preview=1"],["Champagne Wall",["CW01"],"/gallery/528D8990-FAEF-483C-ACE4-82E18A08D4B8.png?preview=1"],["Candy Cart",["CC01"],"/gallery/C94CD805-E765-46D7-9CFF-A86E89584CC1.png?preview=1"],["Welcome Stand",["WS01"],"/gallery/109D5548-9C16-4623-9228-8D6282545E4E.png?preview=1"]];
function collectionUnits(def){return def[1].map(id=>products.find(p=>p.id===id)).filter(Boolean)}
function render(){const root=el('products');root.replaceChildren();const mode=el('mode').value;
 for(const def of collections){const [name,ids,img]=def,units=collectionUnits(def);if(units.length!==ids.length||el('category').value&&units[0].category!==el('category').value)continue;
 const card=node('article','','lux-product');if(img){const photo=node('img');photo.src=img;photo.alt=name+' — illustrative design';photo.loading='lazy';card.append(photo)}else{const art=node('div','','lux-placeholder');art.setAttribute('aria-hidden','true');for(let i=0;i<3;i++){const shape=node('span','',name.startsWith('Cake')?'pedestal':'panel');shape.style.setProperty('--i',i);art.append(shape)}card.append(art)}
 const body=node('div','','lux-product-body');body.append(node('p',ids.length>1?ids.length+'-PIECE COLLECTION':'SIGNATURE PIECE','lux-kicker'),node('h3',name));const list=node('ul','','lux-contents');for(const p of units)list.append(node('li','1 × '+p.size));body.append(list);if(ids.includes('BP02-L'))body.append(node('p','Larger 48 × 96 in concept arrangement available by custom quote.','lux-muted'));body.append(node('p','Standard white','lux-muted'),node('p',money(units.reduce((s,p)=>s+p[mode],0))+(mode==='rental'?' / day':' purchase'),'lux-price'));const b=node('button','Add '+(ids.length>1?'package':'to cart'),'lux-action');b.type='button';b.onclick=()=>{const n=Math.min(20,Math.max(...ids.map(id=>cart.get(id)||0))+1);for(const id of ids){cart.set(id,n);chosenColours.set(id,'001')}renderCart();b.textContent='Added ✓';};body.append(b);card.append(body);root.append(card)}
}
function colourPicker(id,mode){const wrap=node('div','','colour-picker');const selected=chosenColours.get(id)||'001';const choices=mode==='rental'?colours.slice(0,6):colours;const current=choices.find(c=>c[0]===selected)||choices[0];if(!current)return wrap;chosenColours.set(id,current[0]);const disclosure=node('details','','colour-disclosure');disclosure.append(node('summary','Change colour — '+current.join(' · ')+(current[0]!=='001'?' ('+extraLabel(current[0],mode)+'/unit)':'')));const grid=node('div','','colour-grid');for(const [code,name,hex] of choices){const b=node('button',code+' · '+name+' · '+hex+(code!=='001'?' ('+extraLabel(code,mode)+'/unit)':''),'colour-choice');b.type='button';b.setAttribute('aria-pressed',String(code===current[0]));const sw=node('span','','swatch swatch-'+code);b.prepend(sw);b.onclick=()=>{chosenColours.set(id,code);renderCart()};grid.append(b)}disclosure.append(grid);wrap.append(disclosure);return wrap;}
function renderCart(){const mode=el('mode').value;el('dateWrap').hidden=mode!=='rental';el('items').replaceChildren();let total=0,count=0;
for(const def of collections){const [name,ids]=def,units=collectionUnits(def);if(units.length!==ids.length)continue;const q=Math.min(...ids.map(id=>cart.get(id)||0));if(!q)continue;const unit=units.reduce((s,p)=>s+p[mode],0);total+=unit*q;count+=q;const l=node('div','','line'),qty=node('input');qty.type='number';qty.min=1;qty.max=20;qty.value=q;qty.setAttribute('aria-label','Quantity for '+name);qty.onchange=()=>{const n=Math.max(1,Math.min(20,Math.trunc(Number(qty.value)||1)));for(const id of ids)cart.set(id,n);renderCart()};const rm=node('button','Remove');rm.type='button';rm.onclick=()=>{for(const id of ids)cart.delete(id);renderCart()};l.append(node('span',name+' — '+money(unit)),qty,rm);el('items').append(l)}
el('count').textContent=count;el('total').textContent='Estimated equipment subtotal: '+money(total);const deposits=el('rentalDepositEstimate');deposits.hidden=mode!=='rental'||!count;deposits.textContent='Rental deposit: '+money(Math.ceil(total/2))+' · Refundable damage deposit from $100, separate from rental price.';el('submit').disabled=!count;el('request-button').disabled=!count;try{sessionStorage.setItem('tdot-lux-cart',JSON.stringify({mode,items:[...cart]}))}catch{}}
el('category').onchange=render;el('mode').onchange=()=>{renderCart();render();};el('submit').onclick=async()=>{el('submit').disabled=true;el('status').textContent='Calculating estimate…';try{const r=await fetch('/api/test-quotes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:el('mode').value,event_date:el('date').value||null,fulfilment:el('fulfilment').value,postal_code:el('deliveryPostal').value,items:Array.from(cart,([id,qty])=>({id,qty,colour:chosenColours.get(id)||'001'}))})});const d=await r.json();if(!r.ok)throw Error(d.error);el('status').textContent='Estimate reference: '+d.reference+' · '+money(d.subtotal)+' equipment subtotal. '+(Number.isInteger(d.fulfilment?.delivery_fee)?'Estimated fulfilment: '+money(d.fulfilment.delivery_fee)+' · Combined before tax: '+money(d.subtotal+d.fulfilment.delivery_fee)+'. ':'Fulfilment fee to be confirmed. ')+'No payment or booking made. '+({accepted:'Confirmation email accepted by Brevo. Check your inbox.',failed:'Quotation saved, but email could not be requested. View it in My account; do not submit again.',rate_limited:'Quotation saved. Email limit reached; view it in My account.',sign_in_required:'Sign in before creating an estimate to save it to your account and receive a test email.',not_enabled:'Quotation saved; email is not enabled for this account.'}[d.email_status]||'')}catch(e){el('status').textContent=e.message}finally{el('submit').disabled=!cart.size}};
fetch('/api/catalogue').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{products=d.products;colours=d.colours||[];for(const cat of new Set(products.filter(p=>collections.some(d=>d[1].includes(p.id))).map(p=>p.category))){const o=node('option',cat);o.value=cat;el('category').append(o)}restoreCollections();render();renderCart();syncShopMode()}).catch(()=>{el('products').textContent='Catalogue unavailable. Refresh to retry.'});

function restoreCollections(){try{const raw=sessionStorage.getItem('tdot-lux-cart');if(!raw)return;const d=JSON.parse(raw);if(['sale','rental'].includes(d.mode))el('mode').value=d.mode;const saved=new Map(d.items);for(const def of collections){const q=Math.min(...def[1].map(id=>Number(saved.get(id))||0));if(Number.isInteger(q)&&q>=1&&q<=20)for(const id of def[1]){cart.set(id,q);chosenColours.set(id,'001')}}}catch{}}
let deliveryVersion=0;
async function syncFulfilment(){
 const v=++deliveryVersion,method=el('fulfilment').value,postal=el('deliveryPostal').value,mode=el('mode').value;
 el('postalWrap').hidden=method!=='delivery';el('pickupPrefs').hidden=method!=='pickup';
 const out=el('fulfilmentNote');out.textContent=method==='pickup'?'Grab & Go selected — free. Location and time require confirmation.':method==='delivery'?'Enter your postal code for an estimated delivery fee.':'Delivery charges are not included.';
 if(method!=='delivery'||postal.replace(/\s/g,'').length!==6)return;
 try{const r=await fetch('/api/delivery-estimate?mode='+encodeURIComponent(mode)+'&postal='+encodeURIComponent(postal));const d=await r.json();if(v!==deliveryVersion)return;out.textContent=!r.ok?d.error:d.delivery_fee===null?(d.distance_km!=null?d.distance_km+' km — custom delivery quotation required.':'Delivery fee will be quoted separately.'):'Estimated delivery fee: '+money(d.delivery_fee)+' · '+(d.distance_km!=null?d.distance_km+' km driving, about '+d.estimated_minutes+' min (postal-code estimate)':d.zone)+'. Before tax; arrangements require confirmation.'}catch{if(v===deliveryVersion)out.textContent='Delivery fee will be confirmed separately.'}
}
el('fulfilment').addEventListener('change',syncFulfilment);el('deliveryPostal').addEventListener('input',syncFulfilment);el('mode').addEventListener('change',syncFulfilment);syncFulfilment();

let commercialKey=null,commercialSignature=null;
el('commercial-form').onsubmit=async e=>{
 e.preventDefault();const f=e.currentTarget,b=el('request-button'),out=el('request-status');if(b.disabled)return;
 if(!cart.size){out.textContent='Add equipment to your quote first.';return}
 const quotation={mode:el('mode').value,event_date:el('date').value||null,fulfilment:el('fulfilment').value,postal_code:el('deliveryPostal').value,items:Array.from(cart,([id,qty])=>({id,qty,colour:chosenColours.get(id)||'001'}))};
 const data={name:f.elements.name.value,email:f.elements.email.value,payment_preference:f.elements.payment_preference.value,consent:f.elements.consent.checked,quotation,...(quotation.fulfilment==='pickup'?{pickup_date:el('pickupDate').value,pickup_window:el('pickupWindow').value}:{})};
 const signature=JSON.stringify(data);if(signature!==commercialSignature){commercialKey=crypto.randomUUID();commercialSignature=signature}data.request_key=commercialKey;
 b.disabled=true;out.textContent='Sending your quotation request…';
 try{const r=await fetch('/api/quote-request',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const d=await r.json();if(!r.ok)throw Error(d.error);out.textContent=d.status==='already_received'?'This request was already received. Please do not submit it again.':'Request received — '+d.reference+' · '+money(d.subtotal)+' equipment subtotal. '+(Number.isInteger(d.delivery_fee)?'Estimated delivery fee '+money(d.delivery_fee)+'. ':'Delivery fee not included. ')+'We will contact you to confirm details. No payment or reservation has been made.';b.textContent='✓ Request received';b.classList.add('quote-added');}
 catch(err){out.textContent=err.message||'Unable to send. Please try again.';b.disabled=false}
};
el('commercial-form').addEventListener('input',()=>{const b=el('request-button');b.disabled=false;b.textContent='Submit order request';b.classList.remove('quote-added')});

function updateCheckoutReview(){
 const root=el('checkout-review');root.replaceChildren();
 if(!cart.size){root.append(node('p','Choose equipment above to begin your order.'));return}
 const mode=el('mode').value;root.append(node('p',mode==='rental'?'One-day rental · '+(el('date').value||'Choose event date'):'Purchase'));
 for(const [name,ids] of collections){const qty=Math.min(...ids.map(id=>cart.get(id)||0));if(qty)root.append(node('p',name+' × '+qty))}
 root.append(node('p','Final total including applicable tax and delivery will be confirmed before payment.'));
}
new MutationObserver(updateCheckoutReview).observe(el('items'),{childList:true,subtree:true});
for(const id of ['mode','date','fulfilment'])el(id).addEventListener('change',updateCheckoutReview);
updateCheckoutReview();

function syncShopMode(){const mode=el('mode').value;document.querySelectorAll('.shop-mode [data-shop-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.shopMode===mode)))}
document.querySelectorAll('[data-shop-mode]').forEach(b=>b.addEventListener('click',()=>{el('mode').value=b.dataset.shopMode;renderCart();render();syncFulfilment();syncShopMode()}));el('mode').addEventListener('change',syncShopMode);syncShopMode();

const checkoutPage=location.pathname==='/checkout';el('showroom').hidden=checkoutPage;el('checkout-page').hidden=!checkoutPage;if(checkoutPage)document.title='Checkout | T Dot Backdrops';

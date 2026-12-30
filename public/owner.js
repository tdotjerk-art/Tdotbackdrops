'use strict';
const el=id=>document.getElementById(id);let token='',generation=0;
function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n}
async function api(path,data){const r=await fetch(path,{method:data?'POST':'GET',headers:{Authorization:'Bearer '+token,...(data?{'Content-Type':'application/json'}:{})},...(data?{body:JSON.stringify(data)}:{})});const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d}
function logout(){privateCalcForm.replaceChildren();privateResult.replaceChildren();privateCalc.open=false;materialStatus.textContent='';generation++;token='';el('token').value='';el('panel').hidden=true;el('login').hidden=false;for(const id of ['stock','allocations','estimates','pilot-records','commercial-records','delivery-zone-records','order-records','analytics-results','material-price-records','custom-quote-records','exact-design-records','finance-records','extras-records'])el(id).replaceChildren();}
async function load(){const g=generation;const d=await api('/api/owner/overview');if(g!==generation)return;el('panel').hidden=false;el('login').hidden=true;el('stock').replaceChildren();renderSaleStock(d.inventory);setupPilot(d.inventory,g);loadCommercial(g);loadZones(g);loadOrders(g);loadAnalytics(g);loadMaterialPrices(g);loadCustomQuoteHistory(g,0);loadExactDesigns(g,0);loadFinances(g);loadExtras(g);for(const p of d.inventory){const card=node('article');card.className='product';const field=node('input');field.type='number';field.min='0';field.max='10000';field.step='1';field.value=p.quantity??'';field.setAttribute('aria-label',p.name+' quantity');const b=node('button','Save quantity');b.onclick=async()=>{if(!field.value||!field.checkValidity()){el('message').textContent='Enter a valid whole quantity.';return}b.disabled=true;try{await api('/api/owner/inventory',{id:p.id,quantity:Number(field.value)});if(g!==generation)return;el('message').textContent='Inventory saved.';await load()}catch(e){if(g===generation)el('message').textContent=e.message}finally{b.disabled=false}};card.append(node('h3',p.name),node('p',p.id),field,b);if(Number.isInteger(p.sale)&&Number.isInteger(p.rental)){const prices=node('details');prices.className='size-disclosure';prices.append(node('summary','Edit selling and rental prices'));const fields={};for(const [key,title] of [['sale','Selling price (CAD)'],['rental','Daily rental price (CAD)']]){const label=node('label',title);const input=node('input');input.type='number';input.min='0.01';input.max='1000000';input.step='0.01';input.value=(p[key]/100).toFixed(2);input.required=true;label.append(input);prices.append(label);fields[key]=input}const save=node('button','Save prices');save.type='button';save.onclick=async()=>{if(Object.values(fields).some(f=>!f.checkValidity())){el('message').textContent='Enter valid positive prices.';return}save.disabled=true;try{await api('/api/owner/prices',{id:p.id,sale:Math.round(Number(fields.sale.value)*100),rental:Math.round(Number(fields.rental.value)*100)});if(g!==generation)return;el('message').textContent='Prices saved. Refresh the storefront to see updated prices.';await load()}catch(e){if(g===generation)el('message').textContent=e.message}finally{save.disabled=false}};prices.append(save);card.append(prices)}el('stock').append(card)}for(const [id,rows] of [['allocations',d.allocations],['estimates',d.estimates]]){el(id).replaceChildren();if(!rows.length)el(id).append(node('p','No records.'));for(const row of rows)el(id).append(node('p',id==='estimates'?row[0]+' · '+row[1]+' · CAD $'+(row[2]/100).toFixed(2)+' · '+(row[3]||'No date')+' · '+row[4]+(row[5]?' · '+row[5]:''):row.map(v=>v??'—').join(' · ')))}}
el('login').onsubmit=async e=>{e.preventDefault();generation++;token=el('token').value;el('token').value='';try{await load();el('message').textContent='Signed in.'}catch(err){logout();el('message').textContent=err.message}};
el('logout').onclick=()=>{logout();el('message').textContent='Signed out.'};
const emailTest=node('button','Send email connection test');emailTest.type='button';el('panel').insertBefore(emailTest,el('panel').children[1]);emailTest.onclick=async()=>{emailTest.disabled=true;try{const d=await api('/api/owner/email-test',{});el('message').textContent=d.message}catch(e){el('message').textContent=e.message}finally{emailTest.disabled=false}};

const pilot=node('section');pilot.id='pilot-section';
pilot.append(node('h2','Private rental reservation test'),node('p','TEST ONLY — no customer booking, payment or public inventory change. Confirmation emails go only to the configured business sender. Test reservations compete with each other for configured stock.'));
const pilotForm=node('form'),pilotProduct=node('select'),pilotDate=node('input'),pilotQty=node('input'),pilotColour=node('select'),pilotButton=node('button','Create test reservation'),pilotStatus=node('p'),pilotRecords=node('div');
pilotDate.type='date';pilotDate.required=true;pilotQty.type='number';pilotQty.min='1';pilotQty.max='20';pilotQty.value='1';pilotQty.required=true;pilotButton.type='submit';pilotStatus.setAttribute('role','status');pilotRecords.id='pilot-records';
for(const [code,name] of [['001','White — included'],['002','Black +$19.99'],['003','Ivory +$19.99'],['004','Champagne +$19.99'],['005','Blush +$19.99'],['006','Sage +$19.99']]){const o=node('option',name);o.value=code;pilotColour.append(o)}
for(const [title,field] of [['Product',pilotProduct],['Event date',pilotDate],['Quantity',pilotQty],['Colour',pilotColour]]){const label=node('label',title);label.append(field);pilotForm.append(label)}
const linkLabel=node('label','Link to verified business test customer account');const linkCheck=node('input');linkCheck.type='checkbox';linkCheck.checked=true;linkLabel.prepend(linkCheck);pilotForm.append(linkLabel,pilotButton,pilotStatus);pilot.append(pilotForm,pilotRecords);el('panel').prepend(pilot);
async function loadPilot(g){
 try{const d=await api('/api/owner/pilot');if(g!==generation)return;pilotRecords.replaceChildren();
 if(!d.reservations.length)pilotRecords.append(node('p','No test reservations yet.'));
 for(const r of d.reservations){const card=node('article');card.className='product';card.append(node('h3',r.reference+' · '+r.status),node('p',r.event_date+' · CAD $'+(r.subtotal/100).toFixed(2)),node('p',r.items.map(i=>i.name+' × '+i.qty+' · '+i.colour_name).join(' · ')));
 if(r.status==='active'){if(r.cancellation_requested)card.append(node('p','Customer requested cancellation.'));const b=node('button','Cancel test reservation');b.type='button';b.onclick=async()=>{b.disabled=true;try{const d=await api('/api/owner/pilot/cancel',{reference:r.reference});if(g!==generation)return;pilotStatus.textContent='Test reservation cancelled; test stock released. '+pilotEmailStatus(d);await loadPilot(g)}catch(e){if(g===generation)pilotStatus.textContent=e.message}finally{b.disabled=false}};card.append(b)}pilotRecords.append(card)}
 }catch(e){if(g===generation)pilotStatus.textContent=e.message}
}
function setupPilot(inventory,g){const prior=pilotProduct.value;pilotProduct.replaceChildren();for(const p of inventory){const o=node('option',p.name+' — '+(p.quantity??'not configured'));o.value=p.id;pilotProduct.append(o)}if([...pilotProduct.options].some(o=>o.value===prior))pilotProduct.value=prior;loadPilot(g)}
pilotForm.onsubmit=async e=>{e.preventDefault();const g=generation;pilotButton.disabled=true;pilotStatus.textContent='Checking test stock…';try{const d=await api('/api/owner/pilot/reserve',{mode:'rental',link_test_account:linkCheck.checked,event_date:pilotDate.value,items:[{id:pilotProduct.value,qty:Number(pilotQty.value),colour:pilotColour.value}]});if(g!==generation)return;pilotStatus.textContent='Created '+d.reference+' — test only. '+pilotEmailStatus(d);await loadPilot(g)}catch(err){if(g===generation)pilotStatus.textContent=err.message}finally{pilotButton.disabled=false}};

function pilotEmailStatus(d){return d.email_status==='accepted'?'Test email accepted by Brevo; check your inbox.':'Reservation saved, but test email delivery could not be requested. Do not recreate the reservation.'}

const commercialSection=node('section');commercialSection.append(node('h2','Customer quotation requests'),node('p','Real customer inquiries — not confirmed orders or bookings.'));
const commercialRecords=node('div');commercialRecords.id='commercial-records';commercialSection.append(commercialRecords);el('panel').prepend(commercialSection);
async function loadCommercial(g){
 try{const d=await api('/api/owner/requests');if(g!==generation)return;commercialRecords.replaceChildren();if(!d.requests.length)commercialRecords.append(node('p','No customer inquiries yet.'));
 for(const r of d.requests){const q=r.quotation,card=node('article');card.className='product';card.append(node('h3',r.reference+' · '+r.status),node('p',r.name+' · '+r.email),node('p',q.mode+' · '+(q.event_date||'No event date')+' · CAD $'+(q.subtotal/100).toFixed(2)),node('p',q.items.map(i=>i.name+' × '+i.qty+' · '+i.colour_name).join(' | ')),node('p','Fulfilment: '+q.fulfilment.method+(q.fulfilment.postal_code?' · '+q.fulfilment.postal_code:'')),node('p','Estimated delivery: '+(Number.isInteger(q.fulfilment.delivery_fee)?'CAD $'+(q.fulfilment.delivery_fee/100).toFixed(2):'To be quoted')),node('p',q.pickup_preference?'Requested pickup: '+q.pickup_preference.date+' · '+q.pickup_preference.window:'Pickup not scheduled'),node('p','Preferred payment: '+(q.payment_preference||'undecided')),node('p','Business email notification: '+r.notice_status));
 const reply=node('a','Reply by email');reply.href='mailto:'+encodeURIComponent(r.email)+'?subject='+encodeURIComponent('T Dot Backdrops quotation '+r.reference);card.append(reply);
 const select=node('select');for(const s of ['new','contacted','closed']){const o=node('option',s);o.value=s;select.append(o)}select.value=r.status;select.setAttribute('aria-label','Inquiry status');const save=node('button','Update status');save.type='button';save.onclick=async()=>{save.disabled=true;try{await api('/api/owner/request-status',{reference:r.reference,status:select.value});if(g===generation)await loadCommercial(g)}catch(e){if(g===generation)el('message').textContent=e.message}finally{save.disabled=false}};card.append(select,save);if(r.status!=='closed')addOrderConfirm(card,r,g);commercialRecords.append(card)}
 }catch(e){if(g===generation)commercialRecords.textContent=e.message}
}

const zoneSection=node('section');zoneSection.append(node('h2','Delivery zone pricing'),node('p','Create postal-prefix rates. New zones are inactive until you explicitly enable them. Rental rate should cover the delivery service you intend to offer; confirm arrangements separately.'));
const zoneRecords=node('div');zoneRecords.id='delivery-zone-records';zoneSection.append(zoneRecords);
const zoneForm=node('form'),zoneInputs={};
for(const [key,label,type] of [['prefix','Postal prefix (e.g. M6R)','text'],['label','Zone name','text'],['sale_fee','Purchase delivery fee (CAD)','number'],['rental_fee','Rental delivery fee (CAD)','number']]){const l=node('label',label),i=node('input');i.type=type;i.required=true;if(type==='number'){i.min=0;i.max=1000;i.step=.01}else{i.maxLength=key==='prefix'?3:80}l.append(i);zoneForm.append(l);zoneInputs[key]=i}
const enabled=node('input');enabled.type='checkbox';const enabledLabel=node('label','Enable this rate for customers');enabledLabel.prepend(enabled);zoneForm.append(enabledLabel);const zoneSave=node('button','Save delivery zone');zoneSave.type='submit';zoneForm.append(zoneSave);zoneSection.append(zoneForm);el('panel').prepend(zoneSection);
async function loadZones(g){try{const d=await api('/api/owner/delivery-zones');if(g!==generation)return;zoneRecords.replaceChildren();if(!d.zones.length)zoneRecords.append(node('p','No delivery rates configured. Delivery requests require manual quotations.'));for(const z of d.zones){const b=node('button',z.prefix+' · '+z.label+' · '+(z.enabled?'Active':'Inactive')+' · Edit');b.type='button';b.onclick=()=>{zoneInputs.prefix.value=z.prefix;zoneInputs.label.value=z.label;zoneInputs.sale_fee.value=(z.sale_fee/100).toFixed(2);zoneInputs.rental_fee.value=(z.rental_fee/100).toFixed(2);enabled.checked=z.enabled};zoneRecords.append(b)}}catch(e){if(g===generation)zoneRecords.textContent=e.message}}
zoneForm.onsubmit=async e=>{e.preventDefault();const g=generation;zoneSave.disabled=true;try{await api('/api/owner/delivery-zones',{prefix:zoneInputs.prefix.value.trim().toUpperCase(),label:zoneInputs.label.value,sale_fee:Math.round(Number(zoneInputs.sale_fee.value)*100),rental_fee:Math.round(Number(zoneInputs.rental_fee.value)*100),enabled:enabled.checked});if(g===generation){el('message').textContent='Delivery zone saved.';zoneForm.reset();await loadZones(g)}}catch(e){if(g===generation)el('message').textContent=e.message}finally{zoneSave.disabled=false}};

const ordersSection=node('section');ordersSection.append(node('h2','Confirmed orders and invoices'),node('p','Track confirmed online and manually recorded orders. Rental stock is allocated before automatic payment or on manual confirmation.'));
const ordersRecords=node('div');ordersRecords.id='order-records';ordersSection.append(ordersRecords);el('panel').prepend(ordersSection);
function moneyCAD(cents){return 'CAD $'+(cents/100).toFixed(2)}
function amountField(labelText,parent,initial){const l=node('label',labelText),i=node('input');i.type='number';i.min='0';i.max='1000000';i.step='.01';i.required=true;i.value=initial;l.append(i);parent.append(l);return i}
function addOrderConfirm(card,r,g){
 const form=node('form');form.append(node('h4','Confirm agreed order'));const delivery=amountField('Agreed delivery charge (CAD)',form,Number.isInteger(r.quotation.fulfilment.delivery_fee)?(r.quotation.fulfilment.delivery_fee/100).toFixed(2):''),tax=amountField('Applicable tax amount (CAD; enter 0 only if appropriate)',form,'');
 const agreement=node('input');agreement.type='checkbox';agreement.required=true;const l=node('label','Customer has agreed to final price, stock, delivery and rental/refund terms.');l.prepend(agreement);form.append(l);
 const b=node('button','Confirm order and allocate rental stock');b.type='submit';form.append(b);form.onsubmit=async e=>{e.preventDefault();b.disabled=true;try{const result=await api('/api/owner/order-confirm',{reference:r.reference,delivery:Math.round(Number(delivery.value)*100),tax:Math.round(Number(tax.value)*100),agreed:agreement.checked});if(g===generation){el('message').textContent='Order confirmed. '+(result.email_status==='accepted'?'Invoice email accepted.':'Invoice email not verified; check order and retry email.');await load()}}catch(err){if(g===generation)el('message').textContent=err.message}finally{b.disabled=false}};card.append(form)
}
async function loadOrders(g){try{const d=await api('/api/owner/orders');if(g!==generation)return;ordersRecords.replaceChildren();if(!d.orders.length)ordersRecords.append(node('p','No confirmed orders yet.'));
 for(const r of d.orders){const card=node('article');card.className='product';card.append(node('h3',r.reference+' · '+r.status),node('p',r.name+' · '+r.email),node('p',r.quotation.mode+' · '+(r.quotation.event_date||'No event date')),node('p','Total '+moneyCAD(r.total)+' · Paid '+moneyCAD(r.paid)+' · Balance '+moneyCAD(r.balance)));
 if(r.status==='confirmed'){const stage=node('select');for(const v of ['awaiting_payment','scheduled','in_production','finishing','ready','out_for_delivery','collected','returned']){const o=node('option',v.replaceAll('_',' '));o.value=v;stage.append(o)}stage.value=r.production?.stage||(r.balance>0?'awaiting_payment':'scheduled');stage.setAttribute('aria-label','Production progress');const b=node('button','Save customer progress');b.type='button';b.onclick=async()=>{try{await api('/api/owner/production',{reference:r.reference,stage:stage.value});if(g===generation)await loadOrders(g)}catch(e){el('message').textContent=e.message}};card.append(node('p','Current production: '+(r.production?.stage||'not updated').replaceAll('_',' ')),stage,b)}
 if(r.quotation.damage_deposit)card.append(node('p','Refundable damage deposit included in payment: '+moneyCAD(r.quotation.damage_deposit)+' (not rental revenue). Refund/reconcile through Stripe after return inspection.'));if(r.quotation.fulfilment?.address)card.append(node('p','Delivery: '+r.quotation.fulfilment.address+' '+r.quotation.fulfilment.postal_code));
 const pdf=node('button','Download invoice PDF');pdf.type='button';pdf.onclick=async()=>{try{const response=await fetch('/api/owner/invoice?reference='+encodeURIComponent(r.reference),{headers:{Authorization:'Bearer '+token}});if(!response.ok)throw Error('Invoice unavailable');if(g!==generation)return;const u=URL.createObjectURL(await response.blob()),a=node('a');a.href=u;a.download=r.reference+'.pdf';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}catch(e){if(g===generation)el('message').textContent=e.message}};card.append(node('p','Preferred payment: '+(r.quotation.payment_preference||'undecided')),node('p','Latest invoice email: '+(r.notice_status||'not_sent')),pdf);
 const mail=node('button','Email invoice to customer');mail.type='button';mail.onclick=async()=>{if(!confirm('Send this invoice to '+r.email+'?'))return;mail.disabled=true;try{const result=await api('/api/owner/order-email',{reference:r.reference});if(g===generation)el('message').textContent=result.email_status==='accepted'?'Invoice email accepted by Brevo.':'Invoice email failed; use PDF download.'}catch(e){if(g===generation)el('message').textContent=e.message}finally{mail.disabled=false}};card.append(mail);
 const link=node('button','Link matching verified customer account');link.type='button';link.onclick=async()=>{try{await api('/api/owner/order-link',{reference:r.reference});if(g===generation)el('message').textContent='Order linked.'}catch(e){if(g===generation)el('message').textContent=e.message}};card.append(link);
 if(r.refunded)card.append(node('p','Refunds recorded: '+moneyCAD(r.refunded)));
 if(r.card_refund_pending)card.append(node('p','Stripe refunds pending: '+moneyCAD(r.card_refund_pending)+' (not yet deducted).'));
 for(const refund of r.refunds||[])card.append(node('p','Refund '+moneyCAD(refund.amount)+' · '+refund.method+' · '+refund.reason));
 if(r.has_card_payment){
  card.append(node('p','Issue any card refund in Stripe. Refresh here to update the website record without moving money.'));
  const sync=node('button','Refresh Stripe refunds');sync.type='button';sync.onclick=async()=>{sync.disabled=true;try{await api('/api/owner/order-refund-sync',{reference:r.reference});if(g===generation){await loadOrders(g);await loadFinances(g);el('message').textContent='Stripe refund status checked. Only completed refunds are included in totals.'}}catch(e){if(g===generation)el('message').textContent=e.message}finally{sync.disabled=false}};card.append(sync);
 } else if(r.status==='confirmed'&&r.paid>0)addRefundForm(card,r,g);
 for(const p of r.payments)card.append(node('p','Payment: '+moneyCAD(p.amount)+' · '+p.method));
 for(const p of r.stripe_tests||[])card.append(node('p','Stripe SANDBOX ONLY: '+moneyCAD(p.amount)+' · '+p.status+' — excluded from real balance'));
 if(r.status==='confirmed'&&r.balance>0){const f=node('form'),amount=amountField('Payment actually received (CAD)',f,''),method=node('select');amount.min='.01';amount.max=(r.balance/100).toFixed(2);for(const m of ['cash','etransfer','other']){const o=node('option',m);o.value=m;method.append(o)}const b=node('button','Record received payment');b.type='submit';f.append(method,b);let key=null,signature=null;f.onsubmit=async e=>{e.preventDefault();b.disabled=true;const cents=Math.round(Number(amount.value)*100),sig=cents+'|'+method.value;if(sig!==signature){key=crypto.randomUUID();signature=sig}try{await api('/api/owner/order-payment',{reference:r.reference,amount:cents,method:method.value,payment_key:key});if(g===generation)await loadOrders(g)}catch(err){if(g===generation)el('message').textContent=err.message}finally{b.disabled=false}};card.append(f)}
 if(r.status==='confirmed'){for(const status of ['completed','cancelled']){const b=node('button',status==='completed'?'Mark completed':'Cancel unpaid order');b.type='button';b.disabled=status==='completed'?r.balance!==0:r.paid!==0;b.onclick=async()=>{if(!confirm('Confirm '+status+' status?'))return;b.disabled=true;try{await api('/api/owner/order-status',{reference:r.reference,status});if(g===generation)await load()}catch(e){if(g===generation)el('message').textContent=e.message}finally{b.disabled=false}};card.append(b)}}ordersRecords.append(card)}
 }catch(e){if(g===generation)ordersRecords.textContent=e.message}}

function addRefundForm(card,r,g){
 const f=node('form'),amount=amountField('Refund already sent (CAD)',f,''),reason=node('input'),method=node('select');amount.min='.01';amount.max=(r.paid/100).toFixed(2);reason.required=true;reason.maxLength=250;reason.placeholder='Refund reason';for(const m of ['cash','etransfer','other']){const o=node('option',m);o.value=m;method.append(o)}const b=node('button','Record refund already issued');b.type='submit';f.append(reason,method,b);let key=null,signature=null;f.onsubmit=async e=>{e.preventDefault();if(!confirm('Record a refund that has already been paid to this customer?'))return;b.disabled=true;const cents=Math.round(Number(amount.value)*100),sig=cents+'|'+method.value+'|'+reason.value;if(sig!==signature){key=crypto.randomUUID();signature=sig}try{await api('/api/owner/order-refund',{reference:r.reference,amount:cents,method:method.value,reason:reason.value,refund_key:key});if(g===generation)await loadOrders(g)}catch(err){if(g===generation)el('message').textContent=err.message}finally{b.disabled=false}};card.append(f)
}

const analyticsSection=node('section');analyticsSection.className='analytics-dashboard';analyticsSection.append(node('h2','Visitor analytics'),node('p','Opt-in visits only. Sessions are not unique people. Active time is estimated; click counts include attempts, not completed orders. Reports use Toronto dates.'));
const period=node('select'),refresh=node('button','Refresh analytics'),analyticsResults=node('div');analyticsResults.id='analytics-results';period.setAttribute('aria-label','Analytics period');for(const [v,label] of [[1,'Today'],[7,'Last 7 days'],[30,'Last 30 days'],[90,'Last 90 days']]){const o=node('option',label);o.value=v;period.append(o)}period.value='30';refresh.type='button';analyticsSection.append(period,refresh,analyticsResults);el('panel').prepend(analyticsSection);period.onchange=refresh.onclick=()=>loadAnalytics(generation);
async function loadAnalytics(g){if(!token)return;try{const d=await api('/api/owner/analytics?days='+period.value);if(g!==generation)return;analyticsResults.replaceChildren();const cards=node('div');cards.className='analytics-metrics';for(const [label,value] of [['Visits',d.visits],['Page views',d.page_views],['Average active time',Math.floor(d.average_seconds/60)+'m '+d.average_seconds%60+'s']]){const box=node('article');box.append(node('p',label),node('h3',String(value)));cards.append(box)}analyticsResults.append(cards);const chart=node('div');chart.className='analytics-bars';const peak=Math.max(1,...d.daily.map(r=>r[1]));for(const [day,count] of d.daily){const row=node('div');const bar=node('progress');bar.max=peak;bar.value=count;bar.setAttribute('aria-label',day+' visits');row.append(node('span',day.slice(5)),bar,node('span',String(count)));chart.append(row)}analyticsResults.append(node('h3','Daily visits'),chart);for(const [title,rows] of [['Traffic sources',d.sources],['Devices',d.devices],['Pages',d.pages],['Quote funnel (sessions)',d.funnel],['Most clicked actions / products',d.clicks]]){analyticsResults.append(node('h3',title));if(!rows.length)analyticsResults.append(node('p','No data yet'));for(const r of rows)analyticsResults.append(node('p',r.join(' · ')))} }catch(e){if(g===generation)analyticsResults.textContent=e.message}}

function renderSaleStock(inventory){
 let box=el('sale-stock');
 if(!box){box=node('section');box.id='sale-stock';el('stock').before(box);}
 box.replaceChildren(node('h2','Automatic purchase checkout'),node('p','Shared physical stock is counted in rental inventory and can also be sold if not booked. Only enter additional, separate finished white sale stock here. Mark products you can manufacture on demand. Unconfigured products cannot be paid for automatically.'));
 for(const p of inventory){
  const form=node('form'), label=node('label',p.name+' · separate sale stock: '+(p.sale_quantity??0)+(p.shared_inventory?' · shared ready: '+p.shared_sale_ready:'')+' '), field=node('input'), button=node('button','Adjust'), result=node('span');
  field.type='number';field.min='-999';field.max='999';field.required=true;field.placeholder='+ or − quantity';field.setAttribute('aria-label','Adjustment for '+p.name);
  button.type='submit';result.setAttribute('role','status');label.append(field);form.append(label,button,result);
  form.onsubmit=async e=>{e.preventDefault();button.disabled=true;try{const d=await api('/api/owner/sale-stock',{id:p.id,delta:Number(field.value)});result.textContent='Saved. Available: '+d.quantity;label.firstChild.textContent=p.name+' · separate sale stock: '+d.quantity+(p.shared_inventory?' · shared ready: '+p.shared_sale_ready:'')+' ';field.value=''}catch(err){result.textContent=err.message}finally{button.disabled=false}};
  const madeLabel=node('label',' Made to order'),made=node('input');made.type='checkbox';made.checked=p.made_to_order;madeLabel.prepend(made);
  made.onchange=async()=>{made.disabled=true;try{await api('/api/owner/made-to-order',{id:p.id,enabled:made.checked});result.textContent='Production option saved'}catch(err){made.checked=!made.checked;result.textContent=err.message}finally{made.disabled=false}};
  form.append(madeLabel);box.append(form);
 }
}

const materialSection=node('section'),materialRecords=node('div'),materialStatus=node('p');
materialRecords.id='material-price-records';materialStatus.setAttribute('role','status');
materialSection.append(node('h2','Material Price Manager'),node('p','Custom design calculator rates in Canadian dollars (CAD), before HST. These do not change your product sale or rental prices.'),materialStatus,materialRecords);
el('panel').insertBefore(materialSection,el('panel').querySelector('#stock').previousElementSibling.previousElementSibling);

const privateCalc=node('details'),privateCalcForm=node('form'),privateResult=node('div');
privateResult.setAttribute('role','status');
privateCalc.append(node('summary','Private custom build calculator'),node('p','Enter confirmed materials and shop time. Customers never have to fill this in.'),privateCalcForm,privateResult);
materialSection.insertBefore(privateCalc,materialStatus);
function buildPrivateCalculator(rates){
 privateCalcForm.replaceChildren();privateResult.replaceChildren();
 const fields={},usage={};
 function numField(key,label,value,step='any',min='0'){
  const l=node('label',label),i=node('input');i.type='number';i.step=step;i.min=min;i.value=value;i.required=true;l.append(i);privateCalcForm.append(l);fields[key]=i;return i;
 }
 const kind=node('select');for(const [id,name] of [['arch','Flat solid arch'],['open_arch','Flat open arch'],['layered_arch','3D layered arch'],['panel','Flat panel'],['plinth','Decorative pedestal (including round)'],['bar','Portable bar'],['cubby','Storage cubby']]){const x=node('option',name);x.value=id;kind.append(x)}
 const kl=node('label','Design');kl.append(kind);privateCalcForm.append(kl);
 for(const [key,label,val] of [['width','Width (inches)','48'],['height','Height (inches)','72'],['depth','Depth (inches)','12']])numField(key,label,val,'any','0.001');
 const sections=numField('sections','Compartments (for cubby)','5','1','2');sections.max='10';
 const qty=numField('quantity','Quantity','1','1','1');qty.max='10';
 privateCalcForm.append(node('h3','Materials for the entire order'));
 for(const rate of rates){usage[rate.id]=numField('usage-'+rate.id,rate.name+' — '+rate.usage_unit+' · CAD '+(rate.unit_cents/100).toFixed(2)+' per '+rate.unit,'0',rate.whole_units?'1':'any')}
 numField('paintable_sqft','Total painted surface (sq ft)','0');
 numField('labor_hours','Total labour hours','','any','0.01');
 const submit=node('button','Calculate private build cost');submit.type='submit';privateCalcForm.append(submit);
 privateCalcForm.onsubmit=async e=>{e.preventDefault();if(!privateCalcForm.reportValidity())return;const g=generation;submit.disabled=true;privateResult.replaceChildren();try{
  const get=k=>Number(fields[k].value),data={kind:kind.value,width:get('width'),height:get('height'),depth:get('depth'),sections:get('sections'),quantity:get('quantity'),complexity:'detailed',plan_confirmed:true,reference_photo_attached:false,usage:Object.fromEntries(Object.entries(usage).map(([k,input])=>[k,Number(input.value)])),paintable_sqft:get('paintable_sqft'),labor_hours:get('labor_hours')};
  const result=await api('/api/owner/custom-build-estimate',data);if(g!==generation)return;
  for(const row of result.rows)privateResult.append(node('p',row.name+' · '+row.quantity+' '+row.unit+' · CAD '+(row.total_cents/100).toFixed(2)));
  for(const [label,key] of [['Materials','material_cents'],['Labour','labor_cents'],['Build cost','total_cents'],['HST','hst_cents'],['Total including HST','grand_total_cents']])privateResult.append(node('p',label+': CAD '+(result[key]/100).toFixed(2)));
  privateResult.append(node('p',result.review_notice));
 }catch(err){if(g===generation)privateResult.textContent=err.message}finally{submit.disabled=false}};
}

function materialPriceInput(parent, initial){
  const field=amountField('Unit price (CAD)',parent,initial);field.min='.01';field.max='10000';return field;
}
async function loadMaterialPrices(g){
  if(!token)return;materialStatus.textContent='';
  try{
    const d=await api('/api/owner/material-prices');if(g!==generation)return;
    materialRecords.replaceChildren();
    buildPrivateCalculator(d.usage_rates||[]);
    for(const m of d.materials){
      const f=node('form');f.className='product';f.append(node('h3',m.name),node('p','Per '+m.unit+(m.is_extra?' · Optional additional material':'')));
      if(m.source_url){const p=node('p',m.price_status+' · CAD $'+(m.listed_cents/100).toFixed(2)+' listed · '+m.checked_on+(m.last_attempt?' · last automatic attempt '+m.last_attempt:'')+' · ');const a=node('a',m.supplier);a.href=m.source_url;a.target='_blank';a.rel='noopener noreferrer';p.append(a);f.append(p);}else f.append(node('p',m.price_status||'Owner-entered rate'));
      const price=materialPriceInput(f,(m.unit_cents/100).toFixed(2));const save=node('button','Save price');save.type='submit';f.append(save);
      f.onsubmit=async e=>{e.preventDefault();save.disabled=true;try{
        await api('/api/owner/material-prices',{action:'update',id:m.id,unit_cents:Math.round(Number(price.value)*100)});
        if(g===generation){await loadMaterialPrices(g);if(g===generation)materialStatus.textContent=m.name+' saved. New estimates will use this price.';}
      }catch(err){if(g===generation)materialStatus.textContent=err.message}finally{save.disabled=false}};
      if(m.is_extra){const remove=node('button','Remove optional material');remove.type='button';remove.onclick=async()=>{
        if(!confirm('Remove '+m.name+' from future estimates?'))return;remove.disabled=true;
        try{await api('/api/owner/material-prices',{action:'remove',id:m.id});if(g===generation){await loadMaterialPrices(g);if(g===generation)materialStatus.textContent='Material removed.'}}
        catch(err){if(g===generation)materialStatus.textContent=err.message}finally{remove.disabled=false}
      };f.append(remove);}
      materialRecords.append(f);
    }
    const add=node('form');add.className='product';add.append(node('h3','Add a material'),node('p','Optional extra materials for the business rate card.'));
    function stringField(label,max,placeholder){const l=node('label',label),i=node('input');i.required=true;i.maxLength=max;i.placeholder=placeholder;l.append(i);add.append(l);return i}
    const name=stringField('Material name',100,'Corrugated PVC, 4 × 8 ft'),unit=stringField('Unit',30,'sheet');
    const price=materialPriceInput(add,'');const button=node('button','Add material');button.type='submit';add.append(button);
    add.onsubmit=async e=>{e.preventDefault();button.disabled=true;
      try{await api('/api/owner/material-prices',{action:'add',name:name.value,unit:unit.value,unit_cents:Math.round(Number(price.value)*100)});
        if(g===generation){await loadMaterialPrices(g);if(g===generation)materialStatus.textContent='Material added to the business rate card.'}}
      catch(err){if(g===generation)materialStatus.textContent=err.message}finally{button.disabled=false}
    };materialRecords.append(add);
  }catch(e){if(g===generation)materialStatus.textContent=e.message}
}



const exactRequests=node('section'),exactRecords=node('div'),exactRefresh=node('button','Refresh submitted designs');
exactRecords.id='exact-design-records';exactRefresh.type='button';exactRefresh.onclick=()=>loadExactDesigns(generation,0);
exactRequests.append(node('h2','Exact design quote requests'),node('p','Review the customer’s submitted reference image and requirements. Publish the price for that same reference when you are ready.'),exactRefresh,exactRecords);el('panel').prepend(exactRequests);
async function loadExactDesigns(g,offset=0){
 if(!token)return;
 try{const result=await api('/api/owner/design-requests?offset='+offset);if(g!==generation)return;exactRecords.replaceChildren();
 if(!result.records.length)exactRecords.append(node('p','No design requests on this page.'));
 for(const r of result.records){
  const card=node('article');card.className='product';const p=r.project;
  card.append(node('h3',r.reference+(r.quote_cents===null?(r.photo_estimate?' · Instant estimate':' · Awaiting quote'):' · Quoted')),node('p',r.email),node('p',new Date(r.created_at*1000).toLocaleString('en-CA',{timeZone:'America/Toronto'})),node('p',[p.kind.replaceAll('_',' '),[p.width,p.height,p.depth].filter(Boolean).join(' × ')+' in','Quantity: '+p.quantity,'Finish: '+p.finish].join(' · ')));
  if(p.notes)card.append(node('p',p.notes));
  if(r.photo_estimate){const e=r.photo_estimate;card.append(node('p','Instant estimate: $'+(e.grand_total_cents/100).toFixed(2)+' CAD including HST'),node('p',e.description),node('p','Materials $'+(e.material_cents/100).toFixed(2)+' · Labour $'+(e.labor_cents/100).toFixed(2)));}
  if(r.has_photo){
   const b=node('button','View submitted reference photo');b.type='button';const cv=node('canvas');cv.hidden=true;cv.style.maxWidth='100%';cv.style.height='auto';cv.setAttribute('aria-label','Original submitted design');
   b.onclick=async()=>{b.disabled=true;try{const res=await fetch('/api/owner/design-photo?reference='+encodeURIComponent(r.reference),{headers:{Authorization:'Bearer '+token}});if(!res.ok)throw Error('Photo unavailable');const bitmap=await createImageBitmap(await res.blob());if(g!==generation){bitmap.close();return}cv.width=bitmap.width;cv.height=bitmap.height;cv.getContext('2d').drawImage(bitmap,0,0);bitmap.close();cv.hidden=false;}catch(e){el('message').textContent=e.message}finally{b.disabled=false}};
   const download=node('button','Download saved photo');download.type='button';
   download.onclick=async()=>{download.disabled=true;try{const res=await fetch('/api/owner/design-photo?reference='+encodeURIComponent(r.reference),{headers:{Authorization:'Bearer '+token}});if(!res.ok)throw Error('Photo unavailable');const blob=await res.blob();if(g!==generation)return;const url=URL.createObjectURL(blob),a=node('a');a.href=url;a.download=r.reference+'.jpg';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(e){el('message').textContent=e.message}finally{download.disabled=false}};
   card.append(b,download,cv);
  }
  const form=node('form'),price=node('input'),notes=node('textarea'),l=node('label','Quote amount before HST (CAD)'),nl=node('label','Quote details and conditions'),confirmLabel=node('label','I reviewed this exact design and its construction.'),confirmed=node('input'),submit=node('button','Publish quote for this reference'),feedback=node('p');
  price.type='number';price.min='.01';price.max='1000000';price.step='.01';price.required=true;if(r.quote_cents!==null)price.value=(r.quote_cents/100).toFixed(2);
  notes.maxLength=1000;notes.value=r.quote_notes||'';confirmed.type='checkbox';confirmed.required=true;confirmLabel.prepend(confirmed);l.append(price);nl.append(notes);submit.type='submit';feedback.setAttribute('role','status');form.append(l,nl,confirmLabel,submit,feedback);card.append(form);
  form.onsubmit=async e=>{e.preventDefault();if(!form.reportValidity())return;submit.disabled=true;try{const value=Math.round(Number(price.value)*100);await api('/api/owner/design-quote',{reference:r.reference,quote_cents:value,notes:notes.value});if(g!==generation)return;feedback.textContent='Quote published. The customer can retrieve it with this private design reference.';confirmed.checked=false;}catch(e){if(g===generation)feedback.textContent=e.message}finally{submit.disabled=false}};
  exactRecords.append(card);
 }
 for(const [label,next] of [['Previous page',offset-30],['Next page',offset+30]])if(next>=0&&(next<offset||result.records.length===30)){const b=node('button',label);b.type='button';b.onclick=()=>loadExactDesigns(g,next);exactRecords.append(b);}
 }catch(e){if(g===generation)exactRecords.textContent=e.message;}
}

const quoteHistorySection=node('section');
quoteHistorySection.id='custom-quote-history';
quoteHistorySection.append(node('h2','Custom quote activity'),node('p','Private history of submitted estimates and quote-related actions. Estimates are not paid orders. Email clicks do not confirm that an email was sent.'));
const quoteHistoryRecords=node('div'),quoteHistoryRefresh=node('button','Refresh quote history');
quoteHistoryRecords.id='custom-quote-records';quoteHistoryRefresh.type='button';
quoteHistoryRefresh.onclick=()=>loadCustomQuoteHistory(generation,0);
quoteHistorySection.append(quoteHistoryRefresh,quoteHistoryRecords);el('panel').prepend(quoteHistorySection);
const quoteEvents={estimated:'Estimate generated',needs_review:'Estimate needs review',review_email_opened:'Design review email opened',estimate_email_opened:'Estimate email opened',copied:'Estimate copied'};
async function loadCustomQuoteHistory(g,offset){
 if(!token)return;
 try{
  const d=await api('/api/owner/custom-quote-history?offset='+offset);if(g!==generation)return;
  quoteHistoryRecords.replaceChildren(node('p',d.total+' recorded actions'));
  if(!d.records.length)quoteHistoryRecords.append(node('p','No quote activity on this page.'));
  for(const r of d.records){
   const card=node('article');card.className='product';
   card.append(node('h3',quoteEvents[r.event]||r.event),node('p',new Date(r.created_at*1000).toLocaleString('en-CA',{timeZone:'America/Toronto'})+' (Toronto) · '+r.reference),node('p',r.customer_email||'Anonymous guest'));
   const p=r.project,dimensions=[p.width,p.height,p.depth].filter(v=>v!==undefined).join(' × ');
   card.append(node('p',[p.kind?.replaceAll('_',' '),dimensions?dimensions+' in':null,p.quantity?'Quantity: '+p.quantity:null,p.finish,p.complexity,p.kind==='open_arch'&&p.opening_width?'Opening: '+p.opening_width+' in':null,p.sections&&p.kind==='cubby'?'Compartments: '+p.sections:null].filter(Boolean).join(' · ')));
   if(r.estimate_reference)card.append(node('p','Related estimate: '+r.estimate_reference));
   if(r.estimate){
    const pdf=node('button','Download estimate PDF');pdf.type='button';pdf.onclick=async()=>{try{const res=await fetch('/api/owner/custom-estimate-pdf?reference='+encodeURIComponent(r.reference),{headers:{Authorization:'Bearer '+token}});if(!res.ok)throw Error('PDF unavailable');if(g!==generation)return;const url=URL.createObjectURL(await res.blob()),a=node('a');a.href=url;a.download=r.reference+'.pdf';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}catch(e){el('message').textContent=e.message}};card.append(node('p','Business email: '+(r.notice_status||'not queued')),pdf);
    const e=r.estimate;card.append(node('p','Materials '+moneyCAD(e.material_cents)+' · Labour '+moneyCAD(e.labor_cents)+' · Before HST '+moneyCAD(e.total_cents)+' · Including HST '+moneyCAD(e.grand_total_cents)));
    const details=node('details');details.append(node('summary','View original material and cutting list'));
    for(const row of e.rows||[])details.append(node('p',row.name+' — '+row.quantity+' '+row.unit+' · '+moneyCAD(row.total_cents)));
    for(const cut of e.cut_list||[])details.append(node('p',cut.quantity+' × '+cut.name+' — '+cut.width+' × '+cut.height+' in'));
    if(e.review_notice)details.append(node('p',e.review_notice));card.append(details);
   }
   quoteHistoryRecords.append(card);
  }
  for(const [label,next] of [['Previous page',offset-50],['Next page',offset+50]])if(next>=0&&next<d.total){const b=node('button',label);b.type='button';b.onclick=()=>loadCustomQuoteHistory(g,next);quoteHistoryRecords.append(b)}
 }catch(e){if(g===generation)quoteHistoryRecords.textContent=e.message}
}

const financeSection=node('section'),financeRecords=node('div'),expenseForm=node('form');
financeRecords.id='finance-records';
financeSection.append(node('h2','Sales, expenses and cash performance'),node('p','Lifetime conservative cash estimate, not actual profit. Refunds can include returned deposits; reconcile deposits, tax, Stripe fees and all expenses separately.'),financeRecords);
const expenseDate=node('input');expenseDate.type='date';expenseDate.required=true;
const expenseCategory=node('select');for(const cat of ['materials','labour','delivery','rent','utilities','processing','other']){const o=node('option',cat);o.value=cat;expenseCategory.append(o)}
const expenseDesc=node('input');expenseDesc.required=true;expenseDesc.maxLength=200;
for(const [label,input] of [['Expense date',expenseDate],['Category',expenseCategory],['Description',expenseDesc]]){const l=node('label',label);l.append(input);expenseForm.append(l)}
const expenseAmount=amountField('Amount paid (CAD)',expenseForm,'');expenseAmount.min='.01';
const expenseSave=node('button','Record paid expense');expenseSave.type='submit';expenseForm.append(expenseSave);financeSection.append(expenseForm);el('panel').prepend(financeSection);
let expenseKey=null,expenseSig=null;
expenseForm.onsubmit=async e=>{e.preventDefault();const g=generation;const payload={date:expenseDate.value,category:expenseCategory.value,description:expenseDesc.value,amount:Math.round(Number(expenseAmount.value)*100)},sig=JSON.stringify(payload);if(sig!==expenseSig){expenseKey=crypto.randomUUID();expenseSig=sig}expenseSave.disabled=true;try{await api('/api/owner/expense',{...payload,key:expenseKey});if(g===generation){expenseForm.reset();expenseKey=expenseSig=null;await loadFinances(g)}}catch(e){el('message').textContent=e.message}finally{expenseSave.disabled=false}};
async function loadFinances(g){try{const d=await api('/api/owner/finances');if(g!==generation)return;financeRecords.replaceChildren();for(const [label,key] of [['Sales receipts excluding estimated tax/deposit','sales'],['Rental receipts excluding estimated tax/deposit','rentals'],['Gross payments recorded','receipts'],['Refunds recorded','refunds'],['Potential deposit balance (review separately)','deposit'],['Recorded expenses','expenses'],['Conservative cash estimate after recorded expenses','net']])financeRecords.append(node('p',label+': '+moneyCAD(d[key])));for(const r of d.records)financeRecords.append(node('p',r.date+' · '+r.category+' · '+r.description+' · '+moneyCAD(r.amount)))}catch(e){if(g===generation)financeRecords.textContent=e.message}}

const extrasSection=node('section'),extrasRecords=node('div');extrasRecords.id='extras-records';extrasSection.append(node('h2','Reviews and digital plans'),extrasRecords);el('panel').prepend(extrasSection);
function extrasField(form,label,type='text'){const l=node('label',label),i=node(type==='textarea'?'textarea':'input');if(type!=='textarea')i.type=type;i.required=true;l.append(i);form.append(l);return i}
async function loadExtras(g){try{const [reviews,plans]=await Promise.all([api('/api/owner/reviews'),api('/api/owner/plans')]);if(g!==generation)return;extrasRecords.replaceChildren(node('h3','Customer reviews'),node('p','Publish genuine reviews regardless of rating. Hide only spam, abusive content or private information, and record the reason.'));
if(!reviews.reviews.length)extrasRecords.append(node('p','No reviews submitted.'));for(const r of reviews.reviews){const c=node('article');c.className='product';c.append(node('p',r.name+' · '+r.rating+'/5 · '+r.status),node('p',r.body));const approve=node('button','Publish review');approve.onclick=async()=>{try{await api('/api/owner/moderate-review',{reference:r.reference,status:'published'});loadExtras(g)}catch(e){el('message').textContent=e.message}};const hide=node('button','Hide review');hide.onclick=async()=>{const reason=prompt('Reason (spam, privacy or abusive content only):');if(!reason)return;try{await api('/api/owner/moderate-review',{reference:r.reference,status:'hidden',reason});loadExtras(g)}catch(e){el('message').textContent=e.message}};c.append(approve,hide);extrasRecords.append(c)}
extrasRecords.append(node('h3','Digital plan library'),node('p','Upload original, reviewed PDF plans (maximum 2 MB). Drafts are private. Publish only after confirming the price and construction details. Downloads are released after you verify payment manually.'));
const f=node('form'),title=extrasField(f,'Plan title'),description=extrasField(f,'Description','textarea'),price=extrasField(f,'CAD price','number'),file=extrasField(f,'Completed PDF','file'),save=node('button','Save private draft');price.min='0.01';price.step='0.01';file.accept='application/pdf';save.type='submit';f.append(save);f.onsubmit=async e=>{e.preventDefault();save.disabled=true;try{if(!file.files[0]||file.files[0].size>2000000)throw Error('PDF must be smaller than 2 MB');const encoded=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file.files[0])});await api('/api/owner/add-plan',{title:title.value,description:description.value,price:Math.round(Number(price.value)*100),pdf:encoded});if(g===generation)loadExtras(g)}catch(e){el('message').textContent=e.message}finally{save.disabled=false}};extrasRecords.append(f);
for(const p of plans.plans){const c=node('article');c.className='product';c.append(node('h4',p.title+' · '+moneyCAD(p.price)),node('p',p.description),node('p',p.published?'Published':'Private draft'));const download=node('button','Review PDF'),publish=node('button',p.published?'Unpublish':'Approve and publish');download.onclick=async()=>{const r=await fetch('/api/owner/plan-pdf?id='+encodeURIComponent(p.id),{headers:{Authorization:'Bearer '+token}});if(!r.ok){el('message').textContent='Unable to download PDF';return}const u=URL.createObjectURL(await r.blob()),a=node('a');a.href=u;a.download=p.id+'.pdf';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};publish.onclick=async()=>{if(!p.published&&!confirm('Confirm the PDF is reviewed, original and the selling price is correct?'))return;try{await api('/api/owner/publish-plan',{id:p.id,published:!p.published});loadExtras(g)}catch(e){el('message').textContent=e.message}};c.append(download,publish);if(p.published){const grant=node('form'),email=extrasField(grant,'Verified customer email','email'),ref=extrasField(grant,'Payment reference (already received)'),b=node('button','Release paid PDF');b.type='submit';grant.append(b);grant.onsubmit=async e=>{e.preventDefault();if(!confirm('Confirm this customer has paid for the plan?'))return;try{await api('/api/owner/grant-plan',{id:p.id,email:email.value,payment_reference:ref.value});el('message').textContent='Download access granted.';grant.reset()}catch(err){el('message').textContent=err.message}};c.append(grant)}extrasRecords.append(c)}
}catch(e){if(g===generation)extrasRecords.textContent=e.message}}

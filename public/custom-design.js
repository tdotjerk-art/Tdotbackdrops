(() => {
  const $=id=>document.getElementById(id);
  const form=$('cq-form'); if(!form)return;
  let estimateText='', generation=0, estimateRevision=0;
  const money=c=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(c/100);
  const status=(id,msg)=>{$(id).textContent=msg;};
  const field=id=>$(id).value;
  const num=id=>Number(field(id));
  function invalidate(){ estimateRevision++; $('cq-result').hidden=true; estimateText=''; }
  const usageInputs=new Map();
  let ready=false;
  const supported=['arch','layered_arch','panel','plinth','bar','cubby'];
  function fields(){
    const kind=field('cq-kind'), depth=['layered_arch','plinth','bar','cubby','learning_tower','other'].includes(kind);
    const eligible=supported.includes(kind)&&!$('cq-file').files.length;
    const plan=eligible&&$('cq-plan-confirmed').checked;
    $('cq-depth-label').hidden=!depth; $('cq-depth').required=depth&&plan;
    $('cq-sections-label').hidden=kind!=='cubby'; $('cq-sections').required=kind==='cubby'&&plan;
    $('cq-measures').hidden=false;
    ['cq-width','cq-height','cq-qty'].forEach(id=>$(id).required=plan);
    $('cq-plan-wrap').hidden=!eligible;
    $('cq-usage-panel').hidden=!plan;
    $('cq-area').required=plan; $('cq-labor').required=plan;
    $('cq-submit').disabled=!ready||!plan;
    if(!eligible&&kind)status('cq-status','Design review required. Send your photo and dimensions for an accurate material list.');
    else status('cq-status','');
    const details=['Custom design review', 'Design: '+($('cq-kind').selectedOptions[0]?.text||'Not selected'),
      'Width: '+(field('cq-width')||'not entered')+' in', 'Height: '+(field('cq-height')||'not entered')+' in',
      ...(depth?['Depth: '+(field('cq-depth')||'not entered')+' in']:[]),
      'Quantity: '+field('cq-qty'),'Please attach your reference photo and any existing cutting list before sending.'];
    $('cq-review').href='mailto:tdotbackdrops@gmail.com?subject='+encodeURIComponent('Custom design review')+'&body='+encodeURIComponent(details.join('\n'));
  }
  const dimensionIds=['cq-width','cq-height','cq-depth'];
  function feetText(inches){
    const feet=Math.floor(inches/12), remainder=inches-feet*12;
    return feet.toLocaleString('en-CA')+' ft '+Number(remainder.toFixed(4)).toLocaleString('en-CA',{maximumFractionDigits:4})+' in';
  }
  function updateDimensions(){
    const lines=[];
    for(const id of dimensionIds){
      const input=$(id), active=id!=='cq-depth'||!$('cq-depth-label').hidden;
      const value=Number(input.value);
      input.setCustomValidity(active&&input.value!==''&&(!Number.isFinite(value)||value<=0)?'Enter a positive measurement.':'');
      if(active&&input.value!==''&&Number.isFinite(value)&&value>0){
        const label=id==='cq-width'?'Width':id==='cq-height'?'Height':'Depth';
        lines.push(label+': '+feetText(value));
      }
    }
    $('cq-feet-live').textContent=lines.join(' · ')||'Enter your measurements to see them in feet and inches.';
  }
  form.addEventListener('input',()=>{invalidate();fields();updateDimensions();});
  $('cq-kind').addEventListener('change',()=>{fields();updateDimensions();});
  fields();updateDimensions();
  fetch('/api/custom-design/materials').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{
    const container=$('cq-usage-fields');
    for(const m of d.usage_rates){
      const l=document.createElement('label');
      l.textContent=m.name+' — '+m.usage_unit+' (rate card: '+money(m.unit_cents)+' / '+m.unit+'; '+m.price_status+')';
      const input=document.createElement('input');input.type='number';input.min='0';input.step=m.whole_units?'1':'any';input.inputMode=m.whole_units?'numeric':'decimal';input.value='0';l.append(input);container.append(l);usageInputs.set(m.id,input);
    }
    ready=usageInputs.size>0;fields();
  }).catch(()=>{status('cq-status','Material rates unavailable. Request design review instead.');});
  $('cq-file').addEventListener('change',async()=>{
    const id=++generation; invalidate();$('cq-plan-confirmed').checked=false;fields();updateDimensions();
    $('cq-preview').hidden=true; 
    const file=$('cq-file').files[0];if(!file)return;
    if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>15*1024*1024){status('cq-photo-status','Choose a JPEG, PNG or WebP under 15 MB.');return;}
    try{
      const bitmap=await createImageBitmap(file);
      if(id!==generation){bitmap.close();return;}
      const canvas=$('cq-preview');const scale=Math.min(1,1024/Math.max(bitmap.width,bitmap.height));
      canvas.width=Math.max(1,Math.round(bitmap.width*scale));canvas.height=Math.max(1,Math.round(bitmap.height*scale));
      const ctx=canvas.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);bitmap.close();
      canvas.hidden=false;
      status('cq-photo-status','Photo selected. Request design review and attach this photo to your email. The image stays on your device.');
    }catch{status('cq-photo-status','Unable to preview that photo. Try JPEG or PNG.');}
  });
  async function post(url,data){
    const res=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const out=await res.json();if(!res.ok)throw new Error(out.error||'Request unavailable');return out;
  }
  form.addEventListener('submit',async e=>{
    e.preventDefault();invalidate();updateDimensions();if($('cq-file').files.length||!supported.includes(field('cq-kind'))||!$('cq-plan-confirmed').checked||!ready){status('cq-status','Design review required.');return;}if(!form.reportValidity())return;
    const revision=estimateRevision;
    const payload={kind:field('cq-kind'),width:num('cq-width'),height:num('cq-height'),depth:num('cq-depth'),sections:num('cq-sections'),quantity:num('cq-qty'),complexity:field('cq-complexity'),plan_confirmed:true,reference_photo_attached:false,usage:Object.fromEntries([...usageInputs].map(([k,v])=>[k,Number(v.value)])),paintable_sqft:num('cq-area'),labor_hours:num('cq-labor')};
    $('cq-submit').disabled=true;status('cq-status','Calculating…');
    try{
      const out=await post('/api/custom-design/estimate',payload);
      if(revision!==estimateRevision){status('cq-status','Details changed. Calculate again.');return;}
      const body=$('cq-rows');body.replaceChildren();
      out.rows.forEach(r=>{const tr=document.createElement('tr');[r.name,r.quantity+' '+r.unit,money(r.unit_cents)+' / '+r.retail_unit+' ('+r.package_quantity+' '+r.unit+')',r.included?'Included — $0.00':money(r.total_cents)].forEach((v,i)=>{const td=document.createElement('td');td.textContent=v;td.dataset.label=['Material','Quantity','Unit price','Amount'][i];tr.append(td);});if(r.source_url){const source=document.createElement('a');source.href=r.source_url;source.target='_blank';source.rel='noopener noreferrer';source.textContent=r.supplier+' · checked '+r.checked_on;const info=document.createElement('small');info.style.display='block';info.append(source,document.createTextNode(' · '+r.price_status+' ('+money(r.listed_cents)+' listed)'));tr.firstChild.append(info);}else{const info=document.createElement('small');info.style.display='block';info.textContent=r.price_status;tr.firstChild.append(info);}body.append(tr);});
      const totals=$('cq-totals');totals.replaceChildren();
      [['Materials',money(out.material_cents)],['Fabrication & finishing ('+out.labor_hours+' hr × '+money(out.labor_rate_cents)+')',money(out.labor_cents)],['Estimated build cost',money(out.total_cents)],['Estimated Ontario HST (13%)',money(out.hst_cents)],['Estimated build cost including HST',money(out.grand_total_cents)]].forEach(([k,v])=>{const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=k;dd.textContent=v;totals.append(dt,dd);});
      let note=$('cq-audit-note');if(!note){note=document.createElement('p');note.id='cq-audit-note';totals.after(note);}const primerNote=out.primer_charge_waived?'No primer charge: estimated paintable surface '+Number(out.estimated_paintable_sqft.toFixed(2))+' sq ft (under 150 sq ft). ':'';note.textContent=primerNote+out.review_notice;
      estimateText=['T Dot Backdrops – provisional custom design estimate',payload.kind+' | '+payload.width+' × '+payload.height+' inches'+(['layered_arch','bar','plinth','cubby'].includes(payload.kind)?' × '+payload.depth+' inches':''),'Quantity: '+payload.quantity,...out.rows.map(r=>r.name+' – '+r.quantity+' '+r.unit+' = '+money(r.total_cents)),'Materials: '+money(out.material_cents),'Fabrication and finishing: '+money(out.labor_cents),'Estimated build cost before HST: '+money(out.selling_cents),'Estimated Ontario HST: '+money(out.hst_cents),'Estimated build cost including HST: '+money(out.grand_total_cents),primerNote+out.review_notice,'Subject to final review; photo attached separately.'].join('\n');
      $('cq-email').href='mailto:tdotbackdrops@gmail.com?subject='+encodeURIComponent('Custom design quote request')+'&body='+encodeURIComponent(estimateText+'\n\nPlease attach your reference photo before sending.');
      $('cq-result').hidden=false;status('cq-status','Provisional build cost ready. Final price requires review.');$('cq-result').scrollIntoView({block:'nearest',behavior:'smooth'});
    }catch(e){status('cq-status',e.message);}finally{$('cq-submit').disabled=!ready||!$('cq-plan-confirmed').checked||!!$('cq-file').files.length||!supported.includes(field('cq-kind'));}
  });
  $('cq-copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(estimateText);status('cq-status','Estimate copied.');}catch{status('cq-status','Copy unavailable; use Email for final quote instead.');}});
})();
(() => {
  const $=id=>document.getElementById(id);
  const form=$('cq-form'); if(!form)return;
  let estimateText='', generation=0, estimateRevision=0;
  const money=c=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(c/100);
  const status=(id,msg)=>{$(id).textContent=msg;};
  const field=id=>$(id).value;
  const num=id=>Number(field(id));
  function invalidate(){ estimateRevision++; $('cq-result').hidden=true; estimateText=''; }
  function fields(){
    const kind=field('cq-kind'), depth=['plinth','bar','cubby'].includes(kind);
    $('cq-depth-label').hidden=!depth; $('cq-depth').required=depth;
    $('cq-sections-label').hidden=kind!=='cubby';
    $('cq-sections').required=kind==='cubby';
    $('cq-measures').hidden=kind==='other';
    ['cq-width','cq-height','cq-qty'].forEach(id=>$(id).required=kind!=='other');
    if(kind==='other')status('cq-status','This design needs a manual review. Email tdotbackdrops@gmail.com with the photo and dimensions.');
    else status('cq-status','');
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
  form.addEventListener('input',()=>{invalidate();updateDimensions();});
  $('cq-kind').addEventListener('change',()=>{fields();updateDimensions();});
  fields();updateDimensions();
  const extraBox=document.createElement('div');extraBox.hidden=true;
  const extraLabel=document.createElement('label');extraLabel.textContent='Optional additional material';
  const extraSelect=document.createElement('select');extraSelect.id='cq-extra-id';extraLabel.append(extraSelect);
  const extraQtyLabel=document.createElement('label');extraQtyLabel.textContent='Total additional units (for the whole estimate)';
  const extraQty=document.createElement('input');extraQty.type='number';extraQty.min='1';extraQty.max='1000';extraQty.step='1';extraQty.value='1';extraQtyLabel.append(extraQty);extraQtyLabel.hidden=true;extraQty.disabled=true;
  extraBox.append(extraLabel,extraQtyLabel);$('cq-submit').before(extraBox);
  extraSelect.addEventListener('change',()=>{extraQtyLabel.hidden=!extraSelect.value;extraQty.disabled=!extraSelect.value;extraQty.required=!!extraSelect.value;invalidate();});
  fetch('/api/custom-design/materials').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{
    const empty=document.createElement('option');empty.value='';empty.textContent='None';extraSelect.append(empty);
    for(const m of d.materials){const o=document.createElement('option');o.value=m.id;o.textContent=m.name+' · per '+m.unit;extraSelect.append(o);}
    extraBox.hidden=!d.materials.length;
  }).catch(()=>{extraBox.hidden=true;});

  $('cq-file').addEventListener('change',async()=>{
    const id=++generation; invalidate();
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
      status('cq-photo-status','Photo selected. Choose the design type and enter its measurements. The image stays on your device.');
    }catch{status('cq-photo-status','Unable to preview that photo. Try JPEG or PNG.');}
  });
  async function post(url,data){
    const res=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const out=await res.json();if(!res.ok)throw new Error(out.error||'Request unavailable');return out;
  }
  form.addEventListener('submit',async e=>{
    e.preventDefault();invalidate();updateDimensions();if(!form.reportValidity())return;
    const revision=estimateRevision;
    const payload={kind:field('cq-kind'),width:num('cq-width'),height:num('cq-height'),depth:num('cq-depth'),sections:num('cq-sections'),quantity:num('cq-qty'),complexity:field('cq-complexity'),extra_id:extraSelect.value,extra_quantity:extraSelect.value?Number(extraQty.value):0};
    $('cq-submit').disabled=true;status('cq-status','Calculating…');
    try{
      const out=await post('/api/custom-design/estimate',payload);
      if(revision!==estimateRevision){status('cq-status','Details changed. Calculate again.');return;}
      const body=$('cq-rows');body.replaceChildren();
      out.rows.forEach(r=>{const tr=document.createElement('tr');[r.name,r.quantity+' '+r.unit,money(r.unit_cents),money(r.total_cents)].forEach((v,i)=>{const td=document.createElement('td');td.textContent=v;td.dataset.label=['Material','Quantity','Unit price','Amount'][i];tr.append(td);});if(r.source_url){const source=document.createElement('a');source.href=r.source_url;source.target='_blank';source.rel='noopener noreferrer';source.textContent=r.supplier+' · checked '+r.checked_on;const info=document.createElement('small');info.style.display='block';info.append(source,document.createTextNode(' · '+r.price_status+' ('+money(r.listed_cents)+' listed)'));tr.firstChild.append(info);}else{const info=document.createElement('small');info.style.display='block';info.textContent=r.price_status;tr.firstChild.append(info);}body.append(tr);});
      const totals=$('cq-totals');totals.replaceChildren();
      [['Materials',money(out.material_cents)],['Fabrication & finishing ('+out.labor_hours+' hr × '+money(out.labor_rate_cents)+')',money(out.labor_cents)],['Estimated build cost',money(out.total_cents)],['Incidentals reserve (10% of materials; allowance)',money(out.incidentals_cents)],['Estimated selling price before HST',money(out.selling_cents)],['Estimated Ontario HST (13%)',money(out.hst_cents)],['Estimated customer total',money(out.grand_total_cents)]].forEach(([k,v])=>{const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=k;dd.textContent=v;totals.append(dt,dd);});
      let note=$('cq-audit-note');if(!note){note=document.createElement('p');note.id='cq-audit-note';totals.after(note);}const primerNote=out.primer_charge_waived?'No primer charge: estimated paintable surface '+Number(out.estimated_paintable_sqft.toFixed(2))+' sq ft (under 150 sq ft). ':'';note.textContent=primerNote+out.review_notice;
      estimateText=['T Dot Backdrops – provisional custom design estimate',payload.kind+' | '+payload.width+' × '+payload.height+' inches'+(['bar','plinth','cubby'].includes(payload.kind)?' × '+payload.depth+' inches':''),'Quantity: '+payload.quantity,...out.rows.map(r=>r.name+' – '+r.quantity+' × '+money(r.unit_cents)+' = '+money(r.total_cents)),'Materials: '+money(out.material_cents),'Fabrication and finishing: '+money(out.labor_cents),'Incidentals reserve: '+money(out.incidentals_cents),'Estimated selling price before HST: '+money(out.selling_cents),'Estimated Ontario HST: '+money(out.hst_cents),'Estimated customer total: '+money(out.grand_total_cents),primerNote+out.review_notice,'Subject to final review; photo attached separately.'].join('\n');
      $('cq-email').href='mailto:tdotbackdrops@gmail.com?subject='+encodeURIComponent('Custom design quote request')+'&body='+encodeURIComponent(estimateText+'\n\nPlease attach your reference photo before sending.');
      $('cq-result').hidden=false;status('cq-status','Estimate ready.');$('cq-result').scrollIntoView({block:'nearest',behavior:'smooth'});
    }catch(e){status('cq-status',e.message);}finally{$('cq-submit').disabled=false;}
  });
  $('cq-copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(estimateText);status('cq-status','Estimate copied.');}catch{status('cq-status','Copy unavailable; use Email for final quote instead.');}});
})();
(() => {
  const $=id=>document.getElementById(id);
  const form=$('cq-form'); if(!form)return;
  let photo=null, estimateText='', generation=0;
  const money=c=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(c/100);
  const status=(id,msg)=>{$(id).textContent=msg;};
  const field=id=>$(id).value;
  const num=id=>Number(field(id));
  function invalidate(){ $('cq-result').hidden=true; estimateText=''; }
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
  form.addEventListener('input',invalidate);
  $('cq-kind').addEventListener('change',fields);
  fields();
  fetch('/api/custom-design/config').then(r=>r.json()).then(data=>{
    $('cq-ai').hidden=!data.ai_enabled;
    if(!data.ai_enabled)status('cq-photo-status','Photo preview stays on your device. Select the design type below to estimate; automated photo analysis is not enabled.');
  }).catch(()=>status('cq-photo-status','Photo preview stays on your device. Select the design type to estimate.'));
  $('cq-file').addEventListener('change',async()=>{
    const id=++generation; photo=null; invalidate();
    $('cq-preview').hidden=true; status('cq-suggestion',''); $('cq-consent').checked=false;
    const file=$('cq-file').files[0];if(!file)return;
    if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>15*1024*1024){status('cq-photo-status','Choose a JPEG, PNG or WebP under 15 MB.');return;}
    try{
      const bitmap=await createImageBitmap(file);
      if(id!==generation){bitmap.close();return;}
      const canvas=$('cq-preview');const scale=Math.min(1,1024/Math.max(bitmap.width,bitmap.height));
      canvas.width=Math.max(1,Math.round(bitmap.width*scale));canvas.height=Math.max(1,Math.round(bitmap.height*scale));
      const ctx=canvas.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);bitmap.close();
      photo=canvas.toDataURL('image/jpeg',.82).split(',')[1];canvas.hidden=false;
      status('cq-photo-status','Photo selected. Confirm the type and measurements, or use photo analysis if available.');
    }catch{status('cq-photo-status','Unable to preview that photo. Try JPEG or PNG.');}
  });
  async function post(url,data){
    const res=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const out=await res.json();if(!res.ok)throw new Error(out.error||'Request unavailable');return out;
  }
  $('cq-analyze').addEventListener('click',async()=>{
    if(!photo||!$('cq-consent').checked){status('cq-suggestion','Select a valid image and agree to AI processing first.');return;}
    const id=generation;$('cq-analyze').disabled=true;status('cq-suggestion','Analyzing design…');
    try{
      const result=await post('/api/custom-design/analyze',{image:photo,consent:true});
      if(id!==generation)return;
      $('cq-kind').value=result.kind;$('cq-complexity').value=result.complexity;fields();invalidate();
      status('cq-suggestion','AI suggestion: '+result.summary+' Confirm the design type and enter the actual measurements.');
    }catch(e){if(id===generation)status('cq-suggestion',e.message+' You can still choose the design manually.');}
    finally{$('cq-analyze').disabled=false;}
  });
  form.addEventListener('submit',async e=>{
    e.preventDefault();invalidate();if(!form.reportValidity())return;
    const payload={kind:field('cq-kind'),width:num('cq-width'),height:num('cq-height'),depth:num('cq-depth'),sections:num('cq-sections'),quantity:num('cq-qty'),complexity:field('cq-complexity')};
    $('cq-submit').disabled=true;status('cq-status','Calculating…');
    try{
      const out=await post('/api/custom-design/estimate',payload);
      const body=$('cq-rows');body.replaceChildren();
      out.rows.forEach(r=>{const tr=document.createElement('tr');[r.name,r.quantity+' '+r.unit,money(r.unit_cents),money(r.total_cents)].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td);});body.append(tr);});
      const totals=$('cq-totals');totals.replaceChildren();
      [['Materials',money(out.material_cents)],['Fabrication & finishing ('+out.labor_hours+' hr × '+money(out.labor_rate_cents)+')',money(out.labor_cents)],['Estimated total before HST',money(out.total_cents)]].forEach(([k,v])=>{const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=k;dd.textContent=v;totals.append(dt,dd);});
      estimateText=['T Dot Backdrops – provisional custom design estimate',payload.kind+' | '+payload.width+' × '+payload.height+' inches'+(['bar','plinth','cubby'].includes(payload.kind)?' × '+payload.depth+' inches':''),'Quantity: '+payload.quantity,...out.rows.map(r=>r.name+' – '+r.quantity+' × '+money(r.unit_cents)+' = '+money(r.total_cents)),'Materials: '+money(out.material_cents),'Fabrication and finishing: '+money(out.labor_cents),'Estimated total before HST: '+money(out.total_cents),'Subject to final review; photo attached separately.'].join('\n');
      $('cq-email').href='mailto:tdotbackdrops@gmail.com?subject='+encodeURIComponent('Custom design quote request')+'&body='+encodeURIComponent(estimateText+'\n\nPlease attach your reference photo before sending.');
      $('cq-result').hidden=false;status('cq-status','Estimate ready.');$('cq-result').scrollIntoView({block:'nearest',behavior:'smooth'});
    }catch(e){status('cq-status',e.message);}finally{$('cq-submit').disabled=false;}
  });
  $('cq-copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(estimateText);status('cq-status','Estimate copied.');}catch{status('cq-status','Copy unavailable; use Email for final quote instead.');}});
})();
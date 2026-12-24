(() => {
  const $=id=>document.getElementById(id);
  const form=$('cq-form'); if(!form)return;
  let estimateText='', estimateRef='', pdfData='', generation=0, estimateRevision=0;
  const money=c=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(c/100);
  const status=(id,msg)=>{$(id).textContent=msg;};
  const field=id=>$(id).value;
  const num=id=>Number(field(id));
  function invalidate(){ estimateRevision++; $('cq-result').hidden=true; estimateText=''; estimateRef='';pdfData=''; $('cq-download').hidden=true; }
  const templates={
    open_arch:'Flat open arch face with concentric rounded opening. No feet or support; opening width determines the border.',
    arch:'Flat solid arch face with rounded top; larger sizes are estimated in joined sections. No stands, bracing, hinges or mounting hardware.',
    panel:'Flat rectangular plywood face; larger sizes are estimated in joined sections. No stands, bracing, hinges or mounting hardware.',
    plinth:'Rectangular decorative shell: four sides and top, open bottom. No internal reinforcement or rated load capacity.',
    bar:'Three-sided decorative shell and top, open back. No shelves, doors, framing or service equipment.',
    cubby:'Single row of open-back storage compartments, fixed vertical dividers. No backing, shelves, hooks or wall anchors. Not for child-use.'};
  function basePayload(){return {kind:field('cq-kind'),width:num('cq-width'),height:num('cq-height'),depth:num('cq-depth'),sections:num('cq-sections'),quantity:num('cq-qty'),opening_width:num('cq-opening'),complexity:field('cq-complexity')};}
  let busy=false, photoReady=false, sending=false;
  function fields(){
    const kind=field('cq-kind'), depth=['layered_arch','plinth','bar','cubby','learning_tower','other'].includes(kind);
    const customFinish=field('cq-finish')==='custom';
    const automatic=!$('cq-file').files.length&&!!templates[kind]&&field('cq-complexity')==='simple'&&!customFinish;
    $('cq-opening-label').hidden=kind!=='open_arch';$('cq-opening').required=kind==='open_arch'&&automatic;
    $('cq-custom-colour-label').hidden=!customFinish;
    $('cq-auto-panel').hidden=!automatic;
    $('cq-template-description').textContent=templates[kind]||'';
    $('cq-auto-submit').disabled=busy||!automatic;
    $('cq-review-details').open=(!!kind||!!$('cq-file').files.length)&&!automatic;
    $('cq-depth-label').hidden=!depth; $('cq-depth').required=depth&&automatic;
    $('cq-sections-label').hidden=kind!=='cubby'; $('cq-sections').required=kind==='cubby'&&automatic;
    ['cq-width','cq-height','cq-qty'].forEach(id=>$(id).required=automatic);
    status('cq-status',kind&&!automatic?'We will calculate this custom design for you. No material knowledge is needed.':'');
    const details=['Custom design review','Design: '+($('cq-kind').selectedOptions[0]?.text||'Not selected'),
      'Width: '+(field('cq-width')||'not entered')+' in','Height: '+(field('cq-height')||'not entered')+' in',
      ...(depth?['Depth: '+(field('cq-depth')||'not entered')+' in']:[]),
      ...(kind==='cubby'?['Compartments: '+field('cq-sections')]:[]),
      'Finish: '+(customFinish?field('cq-custom-colour'):$('cq-finish').selectedOptions[0].text),
      'Quantity: '+field('cq-qty'),'Notes: '+(field('cq-notes')||'None'),'Please attach your reference photo if available.'];
    $('cq-ai-consent-label').hidden=!$('cq-file').files.length;
    $('cq-review').textContent=$('cq-file').files.length?'Get my photo estimate':'Submit my design for a quote';
    $('cq-review').disabled=sending||!!$('cq-file').files.length&&!photoReady;
  }
  const dimensionIds=['cq-width','cq-height','cq-depth','cq-opening'];
  function feetText(inches){
    const feet=Math.floor(inches/12), remainder=inches-feet*12;
    return feet.toLocaleString('en-CA')+' ft '+Number(remainder.toFixed(4)).toLocaleString('en-CA',{maximumFractionDigits:4})+' in';
  }
  function updateDimensions(){
    const lines=[];
    for(const id of dimensionIds){
      const input=$(id), active=(id!=='cq-depth'||!$('cq-depth-label').hidden)&&(id!=='cq-opening'||!$('cq-opening-label').hidden);
      const value=Number(input.value);
      input.setCustomValidity(active&&input.value!==''&&(!Number.isFinite(value)||value<=0)?'Enter a positive measurement.':'');
      if(active&&input.value!==''&&Number.isFinite(value)&&value>0){
        const label=id==='cq-width'?'Width':id==='cq-height'?'Height':id==='cq-opening'?'Opening width':'Depth';
        lines.push(label+': '+feetText(value));
      }
    }
    $('cq-feet-live').textContent=lines.join(' · ')||'Enter your measurements to see them in feet and inches.';
  }
  form.addEventListener('input',e=>{const reviewFields=['cq-notes','cq-contact','cq-consent','cq-ai-consent'].includes(e.target.id), wasOpen=$('cq-review-details').open;if(!reviewFields)invalidate();fields();if(reviewFields)$('cq-review-details').open=wasOpen;updateDimensions();});
  $('cq-kind').addEventListener('change',()=>{fields();updateDimensions();});
  fields();updateDimensions();
  $('cq-file').addEventListener('change',async()=>{
    const id=++generation; photoReady=false;invalidate();fields();updateDimensions();
    $('cq-preview').hidden=true; 
    const file=$('cq-file').files[0];if(!file){status('cq-photo-status','Select an optional reference photo.');return;}
    if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>15*1024*1024){status('cq-photo-status','Choose a JPEG, PNG or WebP under 15 MB.');return;}
    try{
      const bitmap=await createImageBitmap(file);
      if(id!==generation){bitmap.close();return;}
      const canvas=$('cq-preview');const scale=Math.min(1,1600/Math.max(bitmap.width,bitmap.height));
      canvas.width=Math.max(1,Math.round(bitmap.width*scale));canvas.height=Math.max(1,Math.round(bitmap.height*scale));
      const ctx=canvas.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);bitmap.close();
      canvas.hidden=false;photoReady=true;fields();
      status('cq-photo-status','Photo ready. Enter approximate width and height to estimate this exact design.');
    }catch{status('cq-photo-status','Unable to preview that photo. Try JPEG or PNG.');}
  });
  async function post(url,data){
    const res=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const out=await res.json();if(!res.ok)throw new Error(out.error||'Request unavailable');return out;
  }
  function historyEvent(event){
    const data={...basePayload(),finish:field('cq-finish'),event,estimate_reference:estimateRef};
    // Best-effort click recording. The email is composed in the customer's own mail app.
    fetch('/api/custom-design/history-event',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),keepalive:true}).catch(()=>{});
  }
  function renderResult(out,payload){
      estimateRef=out.reference||'';pdfData=out.pdf_base64||'';$('cq-download').hidden=!pdfData;
      $('cq-reference').textContent=estimateRef?'Estimate reference: '+estimateRef:'';

      $('cq-breakdown').open=false;const cut=$('cq-cut-list');cut.replaceChildren();cut.hidden=!out.cut_list;if(out.cut_list){const title=document.createElement('h4');title.textContent='Estimated cutting list';cut.append(title);const ul=document.createElement('ul');for(const p of out.cut_list){const li=document.createElement('li');li.textContent=p.quantity+' × '+p.name+' — '+p.width+' × '+p.height+' in';ul.append(li);}cut.append(ul);const desc=document.createElement('p');desc.textContent=out.template_description;cut.append(desc);}
      const body=$('cq-rows');body.replaceChildren();
      out.rows.forEach(r=>{const tr=document.createElement('tr');[r.name,r.quantity+' '+r.unit,money(r.unit_cents)+' / '+r.retail_unit+' ('+r.package_quantity+' '+r.unit+')',r.included?'Included — $0.00':money(r.total_cents)].forEach((v,i)=>{const td=document.createElement('td');td.textContent=v;td.dataset.label=['Material','Quantity','Unit price','Amount'][i];tr.append(td);});if(r.source_url){const source=document.createElement('a');source.href=r.source_url;source.target='_blank';source.rel='noopener noreferrer';source.textContent=r.supplier+' · checked '+r.checked_on;const info=document.createElement('small');info.style.display='block';info.append(source,document.createTextNode(' · '+r.price_status+' ('+money(r.listed_cents)+' listed)'));tr.firstChild.append(info);}else{const info=document.createElement('small');info.style.display='block';info.textContent=r.price_status;tr.firstChild.append(info);}body.append(tr);});
      const totals=$('cq-totals');totals.replaceChildren();
      [['Materials',money(out.material_cents)],['Fabrication & finishing ('+out.labor_hours+' hr × '+money(out.labor_rate_cents)+')',money(out.labor_cents)],['Estimated build cost',money(out.total_cents)],['Estimated Ontario HST (13%)',money(out.hst_cents)],['Your estimated total (including HST)',money(out.grand_total_cents)]].forEach(([k,v])=>{const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=k;dd.textContent=v;totals.append(dt,dd);});
      let note=$('cq-audit-note');if(!note){note=document.createElement('p');note.id='cq-audit-note';$('cq-breakdown').append(note);}const primerNote=out.primer_charge_waived?'No primer charge: estimated paintable surface '+Number(out.estimated_paintable_sqft.toFixed(2))+' sq ft (under 150 sq ft). ':'';note.textContent=primerNote+out.review_notice;
      estimateText=['T Dot Backdrops – provisional custom design estimate','Estimate reference: '+estimateRef,payload.kind+' | '+payload.width+' × '+payload.height+' inches'+(payload.kind==='open_arch'?' · Opening '+payload.opening_width+' in':'')+(['layered_arch','bar','plinth','cubby'].includes(payload.kind)?' × '+payload.depth+' inches':''),'Quantity: '+payload.quantity,...(out.cut_list?[out.template_description,...out.cut_list.map(p=>p.quantity+' × '+p.name+' '+p.width+' × '+p.height+' in')]:[]),...out.rows.map(r=>r.name+' – '+r.quantity+' '+r.unit+' = '+money(r.total_cents)),'Materials: '+money(out.material_cents),'Fabrication and finishing: '+money(out.labor_cents),'Estimated build cost before HST: '+money(out.selling_cents),'Estimated Ontario HST: '+money(out.hst_cents),'Estimated build cost including HST: '+money(out.grand_total_cents),primerNote+out.review_notice,'Subject to final review; photo attached separately.'].join('\n');
      $('cq-email').href='mailto:tdotbackdrops@gmail.com?subject='+encodeURIComponent('Custom design quote request '+estimateRef)+'&body='+encodeURIComponent(estimateText+'\n\nPlease attach your reference photo before sending.');
      $('cq-result').hidden=false;status('cq-status','Your estimated price is ready. Final custom price is confirmed after review.');$('cq-result').scrollIntoView({block:'nearest',behavior:'smooth'});
  }
  form.addEventListener('submit',async e=>{
    e.preventDefault();if(busy)return;invalidate();updateDimensions();
    if($('cq-file').files.length||!templates[field('cq-kind')]||field('cq-complexity')!=='simple'||field('cq-finish')==='custom'){status('cq-status','Request design review for this design or finish.');return;}
    if(!form.reportValidity())return;
    const payload={...basePayload(),finish:field('cq-finish'),template_confirmed:true};
    const revision=estimateRevision;
    busy=true;$('cq-auto-submit').disabled=true;status('cq-status','Calculating your estimated price…');
    try{const out=await post('/api/custom-design/template-estimate',payload);if(revision!==estimateRevision)return;renderResult(out,payload);}
    catch(e){if(revision===estimateRevision){status('cq-status',e.message);$('cq-review-details').open=true;}}
    finally{busy=false;$('cq-auto-submit').disabled=false;}
  });
  $('cq-download').addEventListener('click',()=>{
    if(!pdfData)return;const bytes=Uint8Array.from(atob(pdfData),c=>c.charCodeAt(0)),url=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'})),a=document.createElement('a');a.href=url;a.download=estimateRef+'.pdf';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  $('cq-review').addEventListener('click',async()=>{
    if(sending)return;
    if(!$('cq-contact').value||!$('cq-contact').reportValidity()){status('cq-request-status','Enter your contact email.');return;}
    if(!$('cq-consent').checked){status('cq-request-status','Please confirm permission to save your design.');return;}
    if(!['cq-width','cq-height','cq-depth','cq-opening','cq-qty'].every(id=>$(id).disabled||$(id).closest('label')?.hidden||$(id).reportValidity()))return;
    if($('cq-file').files.length&&!photoReady){status('cq-request-status','Choose a valid reference photo.');return;}
    let image='';
    if(photoReady){
      image=$('cq-preview').toDataURL('image/jpeg',0.88).split(',')[1]||'';
      if(image.length>1300000)image=$('cq-preview').toDataURL('image/jpeg',0.68).split(',')[1]||'';
      if(!image||image.length>1400000){status('cq-request-status','Choose a smaller photo.');return;}
    }
    const data={...basePayload(),kind:field('cq-kind')||'other',finish:field('cq-finish')==='custom'?field('cq-custom-colour'):field('cq-finish'),notes:field('cq-notes'),email:field('cq-contact'),consent:true,ai_consent:$('cq-ai-consent').checked,image};
    for(const [key,id] of [['depth','cq-depth-label'],['opening_width','cq-opening-label'],['sections','cq-sections-label']])if($(id).hidden)delete data[key];
    sending=true;$('cq-review').disabled=true;status('cq-request-status',image&&data.ai_consent?'Analyzing your design and estimating materials and labour…':'Submitting your exact design…');
    try{const result=await post('/api/custom-design/submit',data);$('cq-track-reference').value=result.reference;$('cq-track-panel').open=true;status('cq-request-status','Design received: '+result.reference+'. Save this private reference to check your quote. No payment has been taken.');showPhotoQuote(result);$('cq-track-panel').scrollIntoView({block:'nearest',behavior:'smooth'});}
    catch(e){status('cq-request-status',e.message);}
    finally{sending=false;fields();}
  });
  function showPhotoQuote(out){
    const node=$('cq-track-result');node.replaceChildren();
    if(out.status==='estimated'&&out.estimate){
      const e=out.estimate;
      const heading=document.createElement('strong');heading.textContent='Estimated total: '+money(e.grand_total_cents)+' CAD (including HST)';node.append(heading);
      const lines=[e.description,'Materials: '+money(e.material_cents),'Fabrication and finishing'+(typeof e.base_labor_hours==='number'?' ('+e.base_labor_hours+' + '+e.allowance_hours+' hours)':'')+': '+money(e.labor_cents),'Before HST: '+money(e.selling_cents),'HST: '+money(e.hst_cents),...e.rows.filter(r=>r.name.includes('bending plywood')).map(r=>'Flexible plywood included: '+money(r.total_cents)),'Photo-based estimate only. Final price, dimensions, safety, delivery and availability require confirmation. No payment taken.'];
      for(const line of lines){node.append(document.createElement('br'),document.createTextNode(line));}
    }else status('cq-track-result',out.status==='quoted'?'Quote for '+out.reference+': '+money(out.quote_cents)+' before HST; HST '+money(out.hst_cents)+'; total '+money(out.quote_cents+out.hst_cents)+'. '+(out.quote_notes||''):'Automatic pricing is unavailable for this submission. Your exact design is saved for review.');
  }
  $('cq-track-button').addEventListener('click',async()=>{
    const reference=field('cq-track-reference').trim().toUpperCase();if(!reference){status('cq-track-result','Enter your private design reference.');return;}
    $('cq-track-button').disabled=true;
    try{const out=await post('/api/custom-design/status',{reference});showPhotoQuote(out);}
    catch(e){status('cq-track-result',e.message);}
    finally{$('cq-track-button').disabled=false;}
  });
  $('cq-email').addEventListener('click',()=>historyEvent('estimate_email_opened'));
  $('cq-copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(estimateText);historyEvent('copied');status('cq-status','Estimate copied.');}catch{status('cq-status','Copy unavailable; use Email for final quote instead.');}});
})();

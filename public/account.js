'use strict';
const el=id=>document.getElementById(id);

function feedback(form,message){
 let p=form.querySelector('[data-feedback]');
 if(!p){p=document.createElement('p');p.setAttribute('data-feedback','');p.setAttribute('role','status');p.setAttribute('aria-live','polite');form.append(p)}
 p.textContent=message;
}
for(const id of ['login','register','recover','redeem']){
 const f=el(id);f.addEventListener('invalid',e=>feedback(f,e.target.validationMessage),true);
}
async function request(path,data){const r=await fetch('/api/customer/'+path,{method:data?'POST':'GET',headers:data?{'Content-Type':'application/json'}:{},...(data?{body:JSON.stringify(data)}:{})});const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d}
async function refresh(){const d=await request('session');el('forms').hidden=!d.enabled||!!d.email;el('profile').hidden=!d.enabled||!d.email;el('email').textContent=d.email||'';el('status').textContent=d.enabled?(d.email?'Signed in.':'Welcome. Sign in or create an account.'):'Customer accounts are coming soon.'}
for(const action of ['login','register'])el(action).onsubmit=async e=>{e.preventDefault();const f=e.currentTarget,b=f.querySelector('button');b.disabled=true;const label=b.textContent;b.textContent=action==='register'?'Creating your account…':'Signing in…';feedback(f,'Processing your request…');const data={email:f.elements.email.value,password:f.elements.password.value};try{await request(action,data);f.elements.password.value='';if(action==='register'){feedback(f,'If your email is eligible, a verification link will be sent. Check your inbox and spam folder.')}else{await refresh();feedback(f,'Signed in.')}}catch(err){feedback(f,err.message||'Unable to connect. Please try again.')}finally{b.disabled=false;b.textContent=label}};
el('logout').onclick=async()=>{try{await request('logout',{});await refresh()}catch(e){el('status').textContent=e.message}};
let code=null,purpose=null;const fragment=new URLSearchParams(location.hash.slice(1));for(const k of ['verify','reset'])if(fragment.has(k)){purpose=k;code=fragment.get(k);break}if(code){history.replaceState(null,'',location.pathname);el('redeem').hidden=false;el('redeem-title').textContent=purpose==='verify'?'Verify email and set password':'Reset your password'}
el('recover').onsubmit=async e=>{e.preventDefault();const f=e.currentTarget,b=f.querySelector('button');b.disabled=true;feedback(f,'Requesting recovery link…');try{await request('recover',{email:f.elements.email.value});feedback(f,'If your email is eligible, a recovery link will be sent. Check your inbox and spam folder.')}catch(err){feedback(f,err.message)}finally{b.disabled=false}};
el('redeem').onsubmit=async e=>{e.preventDefault();const f=e.currentTarget,b=f.querySelector('button');b.disabled=true;const password=f.elements.password.value;feedback(f,'Saving your password…');try{await request(purpose,{token:code,password});f.elements.password.value='';code=null;el('redeem').hidden=true;await refresh();el('status').textContent='Password saved. You can sign in now.'}catch(err){feedback(f,err.message)}finally{b.disabled=false}};
refresh().catch(e=>{el('status').textContent=e.message});
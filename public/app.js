'use strict';
const el=id=>document.getElementById(id), money=n=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(n/100);let products=[],cart=new Map(),colours=[],chosenColours=new Map();
const trioIds=['BP02-S','BP02-M','BP02-L'],flutedIds=['FP-S','FP-M','FP-L'];
const packageRates=[{ids:trioIds,sale:59999,rental:null},{ids:flutedIds,sale:74999,rental:15000}];
function trioDiscount(mode,quantities){let savings=0;for(const pack of packageRates){if(pack[mode]===null)continue;const units=pack.ids.map(id=>products.find(p=>p.id===id));if(units.some(p=>!p))continue;const sets=Math.min(...pack.ids.map(id=>quantities.get(id)||0));savings+=sets*Math.max(0,units.reduce((a,p)=>a+p[mode],0)-pack[mode])}return savings}
function packagePrice(ids,mode){const units=ids.map(id=>products.find(p=>p.id===id));if(units.some(p=>!p))return null;return units.reduce((a,p)=>a+p[mode],0)-trioDiscount(mode,new Map(ids.map(id=>[id,1])))}
const colourExtra=(code,mode)=>code==='001'?0:(mode==='rental'?1999:5999);
const extraLabel=(code,mode)=>code==='001'?'Included':'+'+money(colourExtra(code,mode));
function node(tag,text,cls){const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n;}
function sizePicker(items){const d=node('details','','size-disclosure');d.append(node('summary','View all sizes / dimensions'));for(const p of items)d.append(node('p',p.name+' — '+p.size));return d;}

function quoteButton(ids,label='Add to cart'){
 const b=node('button',label,'quote-add');b.type='button';
 b.dataset.quoteIds=JSON.stringify(ids);b.dataset.quoteLabel=label;
 b.onclick=()=>{for(const id of ids){if(!cart.has(id))cart.set(id,1)}renderCart()};
 refreshQuoteButton(b);return b;
}
function refreshQuoteButton(b){
 const ids=JSON.parse(b.dataset.quoteIds),added=ids.every(id=>cart.has(id));
 b.disabled=added;b.classList.toggle('quote-added',added);
 b.textContent=added?(ids.length===1?'✓ Added to cart ('+cart.get(ids[0])+')':'✓ Package added'):b.dataset.quoteLabel;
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
 syncConfigurators();
}

const styledImageNames={'BP01':'rectangle','BP02':'classic','BP03':'rainbow','CS':'square','FP':'fluted','PB01':'bar','CW01':'champagne','CC01':'cart','WS01':'welcome'};
const stylingNote='Styled design reference. Balloons, drapery, florals and other decorative accessories are for inspiration only and are not sold or rented by T Dot Backdrops.';
const royalSpecs='Complete seven-piece package: three wave arch sections and four half-round, flat-backed columns. Planned overall size: approximately 12 ft wide × 8 ft high at the highest point. Each upper arch section is 48 in wide × 36 in high, 4 in thick, with a 35 in wide opening. Each column is 60 in high with a nominal 13 in finished diameter. Standard white finish. Custom-made; final dimensions and availability confirmed before ordering. Delivery and installation are confirmed separately.';
function productImage(p){if(p.id==='BP04')return '/royal-wave-triple-arch.webp';const key=p.id.replace(/-(S|M|L)$/,'');return styledImageNames[key]?'/styled/'+styledImageNames[key]+'.webp?v=styled-only-20261224':''}
// Decorative styling is a local visual concept only; never sent to the order API.
const eventDesigns=new Map();
const designPalette=()=>[...colours,['gold','Metallic Gold','#CE9D28'],['silver','Metallic Silver','#B9BDC4'],['rosegold','Rose Gold','#C58E80']];
const designLayouts=[['none','No balloons'],['left','Left-side garland'],['right','Right-side garland'],['both','Two side garlands'],['arch','Top and side garland']];
const drapeStyles=[['pleated','Pleated satin'],['velvet','Velvet'],['sheer','Sheer voile'],['swag','Swag drapery'],['side','Side curtains']];
const flowerStyles=[['none','No flowers'],['rose','Roses'],['hydrangea','Hydrangeas'],['peony','Peonies'],['orchid','Orchids'],['daisy','Daisies'],['greenery','Greenery'],['pampas','Pampas grass'],['tulip','Tulips'],['sunflower','Sunflowers']];
const ornamentStyles=[['none','No ornaments'],['leaves','Tropical leaves'],['butterfly','Butterflies'],['star','Stars'],['bauble','Hanging ornaments'],['bow','Decorative bows'],['lights','Fairy lights'],['feathers','Feathers'],['ribbon','Ribbons'],['lantern','Lanterns']];
const placements=[['both','Both sides'],['left','Left side'],['right','Right side'],['top','Top corners']];
const emptyDesign=()=>({fabric:'none',drape_style:'pleated',balloon_layout:'none',balloon_colours:[],flower:'none',flower_colour:'001',flower_place:'both',ornament:'none',ornament_colour:'gold',ornament_place:'top'});
// Curated palettes pair decorative accents rather than randomly mixing colours.
const autoThemes=[
 {name:'Royal Emerald & Gold',events:['wedding','birthday','corporate','holiday'],match:['010','011','001','003','gold'],fabric:'gold',drape_style:'velvet',balloon_layout:'arch',balloon_colours:['010','gold','001'],flower:'hydrangea',flower_colour:'001',flower_place:'both',ornament:'leaves',ornament_colour:'gold',ornament_place:'top'},
 {name:'Ivory & Champagne',events:['wedding','baby','corporate'],match:['001','003','004','021','022'],fabric:'003',drape_style:'pleated',balloon_layout:'both',balloon_colours:['001','004','gold'],flower:'rose',flower_colour:'001',flower_place:'both',ornament:'lights',ornament_colour:'gold',ornament_place:'top'},
 {name:'Blush Romance',events:['wedding','birthday','baby'],match:['005','015','003','001','017','018'],fabric:'005',drape_style:'sheer',balloon_layout:'arch',balloon_colours:['005','003','rosegold'],flower:'peony',flower_colour:'005',flower_place:'both',ornament:'butterfly',ornament_colour:'rosegold',ornament_place:'top'},
 {name:'Midnight & Gold',events:['birthday','corporate','graduation','holiday'],match:['002','008','023','009'],fabric:'002',drape_style:'velvet',balloon_layout:'both',balloon_colours:['002','gold','001'],flower:'orchid',flower_colour:'001',flower_place:'both',ornament:'star',ornament_colour:'gold',ornament_place:'top'},
 {name:'Garden Elegance',events:['wedding','baby','birthday'],match:['006','010','011','012','001','003'],fabric:'006',drape_style:'sheer',balloon_layout:'left',balloon_colours:['006','003','001'],flower:'hydrangea',flower_colour:'001',flower_place:'both',ornament:'leaves',ornament_colour:'gold',ornament_place:'top'},
 {name:'Blue & Silver',events:['birthday','baby','corporate','graduation'],match:['007','008','009','022','001'],fabric:'008',drape_style:'pleated',balloon_layout:'arch',balloon_colours:['007','009','silver'],flower:'orchid',flower_colour:'001',flower_place:'both',ornament:'star',ornament_colour:'silver',ornament_place:'top'},
 {name:'Lavender Dream',events:['wedding','baby','birthday'],match:['013','014','005','001','003'],fabric:'013',drape_style:'sheer',balloon_layout:'right',balloon_colours:['013','014','001'],flower:'peony',flower_colour:'014',flower_place:'both',ornament:'butterfly',ornament_colour:'silver',ornament_place:'top'},
 {name:'Terracotta & Cream',events:['wedding','birthday','baby'],match:['017','018','019','020','021','003','001'],fabric:'003',drape_style:'side',balloon_layout:'left',balloon_colours:['017','018','003'],flower:'pampas',flower_colour:'004',flower_place:'both',ornament:'feathers',ornament_colour:'004',ornament_place:'top'},
 {name:'Ruby Celebration',events:['birthday','holiday','graduation'],match:['016','024','002','001','015'],fabric:'016',drape_style:'swag',balloon_layout:'arch',balloon_colours:['024','016','gold'],flower:'rose',flower_colour:'024',flower_place:'both',ornament:'lights',ornament_colour:'gold',ornament_place:'top'},
 {name:'Winter White & Silver',events:['wedding','corporate','graduation','holiday'],match:['001','022','023','002','007','008'],fabric:'001',drape_style:'pleated',balloon_layout:'both',balloon_colours:['001','silver','022'],flower:'rose',flower_colour:'001',flower_place:'both',ornament:'bauble',ornament_colour:'silver',ornament_place:'top'},
 {name:'Sunshine Celebration',events:['birthday','baby','graduation'],match:['019','018','001','003','004'],fabric:'003',drape_style:'swag',balloon_layout:'arch',balloon_colours:['019','018','001'],flower:'sunflower',flower_colour:'019',flower_place:'both',ornament:'bow',ornament_colour:'gold',ornament_place:'top'},
 {name:'Modern Monochrome',events:['corporate','graduation','birthday','wedding'],match:['002','022','023','001'],fabric:'022',drape_style:'side',balloon_layout:'right',balloon_colours:['002','001','silver'],flower:'orchid',flower_colour:'001',flower_place:'both',ornament:'lights',ornament_colour:'silver',ornament_place:'top'}
];
const eventOccasions=[['any','Any occasion'],['wedding','Wedding'],['birthday','Birthday'],['baby','Baby shower'],['corporate','Corporate event'],['graduation','Graduation'],['holiday','Holiday celebration']];
function autoDesignOptions(finish,occasion){
 const list=autoThemes.filter(t=>occasion==='any'||t.events.includes(occasion));
 return [...list].sort((a,b)=>Number(b.match.includes(finish))-Number(a.match.includes(finish)));
}
function makeAutoDesign(theme){const {name,events,match,...design}=theme;return {...emptyDesign(),...design,balloon_colours:[...theme.balloon_colours],theme:name};}
const designColour=code=>designPalette().find(c=>c[0]===code);
const styleName=(list,id)=>list.find(a=>a[0]===id)?.[1]||'';
function hasDesign(d){return !!(d&&(d.fabric!=='none'||d.balloon_layout!=='none'||d.flower!=='none'||d.ornament!=='none'))}
function designSummary(d){if(!hasDesign(d))return '';const name=code=>designColour(code)?.[1]||'';
 return [d.fabric!=='none'?'Drapery: '+styleName(drapeStyles,d.drape_style)+' · '+name(d.fabric):'',d.balloon_layout!=='none'?'Balloons: '+styleName(designLayouts,d.balloon_layout)+' · '+d.balloon_colours.map(name).join(', '):'',d.flower!=='none'?'Flowers: '+styleName(flowerStyles,d.flower)+' · '+name(d.flower_colour)+' · '+styleName(placements,d.flower_place):'',d.ornament!=='none'?'Ornaments: '+styleName(ornamentStyles,d.ornament)+' · '+name(d.ornament_colour)+' · '+styleName(placements,d.ornament_place):''].filter(Boolean).join(' · ')}
function designArt(pid){const d=eventDesigns.get(pid);if(!hasDesign(d))return null;return {fabricHex:designColour(d.fabric)?.[2],drapeStyle:d.drape_style,balloonLayout:d.balloon_layout,balloonHexes:d.balloon_layout==='none'?[]:d.balloon_colours.map(c=>designColour(c)?.[2]).filter(Boolean),flowerStyle:d.flower,flowerHex:designColour(d.flower_colour)?.[2],flowerPlace:d.flower_place,ornamentStyle:d.ornament,ornamentHex:designColour(d.ornament_colour)?.[2],ornamentPlace:d.ornament_place}}
function designControls(items,wrapper){
 const panel=node('details','','event-design-controls');panel.open=true;
 panel.append(node('summary','Customize event design'),node('p','Decorations are for visual inspiration only. We do not sell or rent balloons, fabric, flowers or ornaments.'));
 const fields=node('div','','event-design-fields'), palette=designPalette(), colourChoices=palette.map(c=>[c[0],c[1]]);
 const auto=node('section','','auto-design-box');auto.append(node('h4','Automatic design'),node('p','Not sure what to choose? Get a coordinated look for your selected equipment.'));
 const autoControls=node('div','','auto-design-actions'),occasionLabel=node('label','Event occasion'),occasion=node('select');occasion.setAttribute('aria-label','Event occasion');
 for(const [v,t] of eventOccasions){const option=node('option',t);option.value=v;occasion.append(option)}occasionLabel.append(occasion);
 const autoButton=node('button','Style it for me','auto-design-button');autoButton.type='button';const autoStatus=node('p','','auto-design-status');autoStatus.setAttribute('role','status');
 autoControls.append(occasionLabel,autoButton);auto.append(autoControls,autoStatus);panel.append(auto);
 const autoPositions=new Map();
 autoButton.onclick=()=>{
  const p=chosenProduct(items),finish=chosenColours.get(p.id)||'001',kind=occasion.value;
  const options=autoDesignOptions(finish,kind);if(!options.length)return;
  const key=p.id+':'+finish+':'+kind;const previous=autoPositions.get(key)||0;
  let theme=options[previous%options.length];if(options.length>1&&eventDesigns.get(p.id)?.theme===theme.name)theme=options[(previous+1)%options.length];
  autoPositions.set(key,options.indexOf(theme)+1);search.value='';results.replaceChildren();save(makeAutoDesign(theme));
 };

 const searchBox=node('div','','decoration-search');const searchLabel=node('label','Search decorations'),search=node('input');search.type='search';search.placeholder='Try gold leaves, pink roses, velvet…';search.setAttribute('aria-label','Search decorations');searchLabel.append(search);const results=node('div','','decoration-results');results.setAttribute('aria-live','polite');searchBox.append(searchLabel,results);panel.append(searchBox);
 const section=(title)=>{const h=node('h4',title,'design-group-title');fields.append(h)};
 function select(labelText,choices,container=fields){const label=node('label',labelText),sel=node('select');sel.setAttribute('aria-label',labelText);for(const [v,t] of choices){const o=node('option',t);o.value=v;sel.append(o)}label.append(sel);container.append(label);return sel}
 section('Drapery');const fabric=select('Fabric draping colour',[['none','No fabric'],...colourChoices]),drape=select('Drapery style',drapeStyles);
 section('Balloons');const layout=select('Balloon arrangement',designLayouts);
 const balloonGroup=node('div','','event-balloon-fields');balloonGroup.append(node('p','Choose up to three balloon colours'));
 const balloons=[];for(let i=0;i<3;i++)balloons.push(select('Balloon colour '+(i+1),[['none','None'],...colourChoices],balloonGroup));fields.append(balloonGroup);
 section('Flowers');const flower=select('Flower type',flowerStyles);const flowerGroup=node('div','','event-accent-fields');const flowerColour=select('Flower colour',colourChoices,flowerGroup),flowerPlace=select('Flower placement',placements,flowerGroup);fields.append(flowerGroup);
 section('Ornaments');const ornament=select('Ornament type',ornamentStyles);const ornamentGroup=node('div','','event-accent-fields');const ornamentColour=select('Ornament colour',colourChoices,ornamentGroup),ornamentPlace=select('Ornament placement',placements,ornamentGroup);fields.append(ornamentGroup);
 const clear=node('button','Clear decorations','outline-action');clear.type='button';
 const download=node('button','Download design preview','outline-action');download.type='button';
 download.onclick=()=>{const canvas=wrapper.querySelector('canvas');if(!canvas)return;const product=chosenProduct(items),colour=colours.find(c=>c[0]===(chosenColours.get(product.id)||'001'))||colours[0];window.drawProductPreview(canvas,product,colour,designArt(product.id));canvas.toBlob(blob=>{if(!blob)return;const url=URL.createObjectURL(blob),a=node('a');a.href=url;a.download='Tdot-'+product.id+'-design.png';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)},'image/png')};
 const status=node('p','','event-design-summary');status.setAttribute('role','status');panel.append(fields,clear,download,status);wrapper.append(panel);
 function sync(){const d=eventDesigns.get(chosenProduct(items).id)||emptyDesign();fabric.value=d.fabric;drape.value=d.drape_style;layout.value=d.balloon_layout;balloons.forEach((sel,i)=>sel.value=d.balloon_colours[i]||'none');balloonGroup.hidden=d.balloon_layout==='none';flower.value=d.flower;flowerColour.value=d.flower_colour;flowerPlace.value=d.flower_place;flowerGroup.hidden=d.flower==='none';ornament.value=d.ornament;ornamentColour.value=d.ornament_colour;ornamentPlace.value=d.ornament_place;ornamentGroup.hidden=d.ornament==='none';autoStatus.textContent=d.theme?d.theme:'';autoButton.textContent=d.theme?'Try another design':'Style it for me';status.textContent=hasDesign(d)?designSummary(d)+' — visual inspiration only.':'No decorative styling selected.'}
 function save(d){const p=chosenProduct(items);eventDesigns.set(p.id,d);previewActive.add(familyKey(p));renderCart();sync()}
 function apply(){const selected=[...new Set(balloons.map(s=>s.value).filter(c=>c!=='none'))];save({fabric:fabric.value,drape_style:drape.value,balloon_layout:layout.value,balloon_colours:layout.value==='none'?[]:selected.length?selected:['001'],flower:flower.value,flower_colour:flowerColour.value,flower_place:flowerPlace.value,ornament:ornament.value,ornament_colour:ornamentColour.value,ornament_place:ornamentPlace.value})}
 for(const sel of [fabric,drape,layout,...balloons,flower,flowerColour,flowerPlace,ornament,ornamentColour,ornamentPlace])sel.onchange=apply;
 clear.onclick=()=>{eventDesigns.delete(chosenProduct(items).id);search.value='';results.replaceChildren();renderCart();sync()};
 // Search locally across a curated, combinable library of decoration types and colours.
 const library=[];
 const aliases={pleated:'curtain fabric silky silk satin drape drapery',velvet:'curtain fabric drape drapery heavy',sheer:'curtain fabric transparent chiffon voile organza drape drapery',swag:'curtain fabric valance drape drapery',side:'curtain fabric drape drapery',rose:'flower floral roses bouquet',hydrangea:'flower floral hydrangea bouquet',peony:'flower floral peony bouquet',orchid:'flower floral orchid bouquet',daisy:'flower floral daisy daisies bouquet',greenery:'foliage ferns eucalyptus greenery flower',pampas:'grass foliage pampas dried floral',tulip:'flower floral tulip bouquet',sunflower:'flower floral sunflower bouquet',leaves:'ornament foliage monstera palm tropical leaf leaves',butterfly:'ornament butterfly butterflies',star:'ornament stars star',bauble:'ornament hanging baubles spheres',bow:'ornament ribbon bows bow',lights:'fairy light lights led string twinkle',feathers:'feather feathers plume',ribbon:'ribbon streamers ribbon',lantern:'lantern lanterns lighting'};
 const add=(label,colour,words,change)=>library.push({label,colour,words:(label+' '+colour[1]+' '+words).toLowerCase(),change});
 for(const colour of palette){
  add(colour[1]+' balloons',colour,'balloon balloon garland',d=>{if(d.balloon_layout==='none')d.balloon_layout='arch';d.balloon_colours=[...new Set([...d.balloon_colours,colour[0]])].slice(-3)});
  for(const [id,label] of drapeStyles)add(colour[1]+' '+label,colour,aliases[id],d=>{d.fabric=colour[0];d.drape_style=id});
  for(const [id,label] of flowerStyles.slice(1))add(colour[1]+' '+label,colour,aliases[id],d=>{d.flower=id;d.flower_colour=colour[0]});
  for(const [id,label] of ornamentStyles.slice(1))add(colour[1]+' '+label,colour,aliases[id],d=>{d.ornament=id;d.ornament_colour=colour[0]});
 }
 const localized=word=>window.TDotLang?.translate(word)||word;
 let matches=[];
 function findMatches(query){const words=query.split(/\s+/);return library.filter(v=>{const hay=v.words+' '+localized(v.label).toLowerCase();return words.every(w=>hay.includes(w)||w.length>3&&w.endsWith('s')&&hay.includes(w.slice(0,-1)))}).sort((a,b)=>Number(b.label.toLowerCase().includes(query))-Number(a.label.toLowerCase().includes(query)))}
 function applyMatches(itemsToApply){const d={...(eventDesigns.get(chosenProduct(items).id)||emptyDesign())};for(const m of itemsToApply)m.change(d);delete d.theme;save(d);search.value='';results.replaceChildren()}
 function showSearch(){const query=search.value.trim().toLowerCase();results.replaceChildren();matches=[];if(!query)return;
  const phrases=query.split(/\s+and\s+|[,;]+/).map(x=>x.trim()).filter(Boolean),groups=phrases.map(findMatches);
  matches=[...new Set(groups.flatMap(g=>g.slice(0,phrases.length>1?3:8)))].slice(0,12);
  if(phrases.length>1&&groups.every(g=>g.length)){const all=node('button','Preview all matches','decoration-result decoration-all');all.type='button';all.onclick=()=>applyMatches(groups.map(g=>g[0]));results.append(all)}
  if(!matches.length){results.append(node('p','No matching decoration in the library. Try balloons, roses, leaves, butterflies, lights or drapery.'));return}
  if(groups.some(g=>!g.length))results.append(node('p','Some decoration words were not found. Choose from the matching results.'));
  for(const m of matches){const b=node('button','','decoration-result');b.type='button';const sw=node('span','','decoration-swatch');sw.style.backgroundColor=m.colour[2];b.append(sw,node('span',m.label));b.onclick=()=>applyMatches([m]);results.append(b)}
 }
 search.addEventListener('input',showSearch);search.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();const all=results.querySelector('.decoration-all');if(all)all.click();else if(matches.length===1)results.querySelector('button')?.click();else showSearch()}});
 return {sync,panel};
}
const selectedSizes=new Map();
const previewActive=new Set();
const configRegistry=new WeakMap();
const familyKey=p=>p.id.replace(/-(S|M|L)$/,'');
function chosenProduct(items){return items.find(p=>p.id===selectedSizes.get(familyKey(items[0])))||items[0]}
function showCatalogueDetails(name,items,designMode=false){
 const url=productImage(items[0]);showDetails(name,'',url,[],true);
 const config=buildConfigurator(name,items,true);info.append(config);if(designMode){previewActive.add(familyKey(items[0]));config.querySelector(".event-design-controls")?.setAttribute("open","");}
 if(items[0].id==='BP04'){const specs=node('details','','size-disclosure');specs.append(node('summary','Full construction dimensions'),node('p',royalSpecs));info.append(specs)}
 info.append(node('p',stylingNote,'catalogue-disclaimer'));syncConfigurators();
}
function buildConfigurator(name,items,modal=false){
 const key=familyKey(items[0]),root=node('div','','product-configurator');
 root.dataset.configFamily=key;
 const media=node('div','','config-media');const stage=node('button','','catalogue-preview config-stage');stage.type='button';stage.setAttribute('aria-label','View details for '+name);
 const photo=node('img','','catalogue-image');photo.src=productImage(items[0]);photo.alt=name+' styled with colourful balloons';photo.width=960;photo.height=960;photo.loading='lazy';photo.decoding='async';
 const canvas=node('canvas','','config-canvas');canvas.setAttribute('role','img');canvas.hidden=true;
 stage.append(photo,canvas);stage.onclick=()=>{if(!modal)showCatalogueDetails(name,items);else{previewActive.add(key);syncConfigurators()}};
 const views=node('div','','config-views');const styled=node('button','Styled photo','config-view'),live=node('button','Event styling preview','config-view');
 for(const b of [styled,live])b.type='button';
 styled.onclick=()=>{previewActive.delete(key);syncConfigurators()};live.onclick=()=>{previewActive.add(key);syncConfigurators()};
 views.append(styled,live);media.append(stage,views);
 const note=node('p','Illustrative finish and scale preview. Actual finish may vary.','config-note');note.hidden=true;
 const controls=node('div','','config-controls');const sizeLabel=node('label','Size','config-label'),sizePick=node('select','','config-size');
 sizePick.setAttribute('aria-label','Size for '+name);
 for(const p of items){let o=node('option',p.name.includes(' — ')?p.name.split(' — ').pop()+' · '+p.size:p.size);o.value=p.id;sizePick.append(o)}
 sizeLabel.append(sizePick);
 const colorLabel=node('label','Colour','config-label'),colorRow=node('div','','config-colour-row'),swatch=node('span','','config-swatch'),colorPick=node('select','','config-colour');swatch.setAttribute('aria-hidden','true');colorPick.setAttribute('aria-label','Colour for '+name);colorRow.append(swatch,colorPick);colorLabel.append(colorRow);controls.append(sizeLabel,colorLabel);
 const details=node('p','','config-dimensions');details.setAttribute('role','status');
 const price=node('p','','catalogue-price config-price');
 const quote=quoteButton([items[0].id],'Add selected item to cart');
 sizePick.onchange=()=>{const prev=chosenProduct(items),next=items.find(p=>p.id===sizePick.value);if(!next)return;const current=chosenColours.get(prev.id)||'001';selectedSizes.set(key,next.id);if(!chosenColours.has(next.id))chosenColours.set(next.id,current);if(eventDesigns.has(prev.id)&&!eventDesigns.has(next.id)){const d=eventDesigns.get(prev.id);eventDesigns.set(next.id,{...d,balloon_colours:[...d.balloon_colours]})}previewActive.add(key);renderCart()};
 colorPick.onchange=()=>{const p=chosenProduct(items);chosenColours.set(p.id,colorPick.value);previewActive.add(key);renderCart()};
 root.append(media,note,details,price,quote);
 let designUi=null;
 if(key!=='TB'){
  if(modal)designUi=designControls(items,root);
  else{const customize=node('button','Customize event design','event-design-open outline-action');customize.type='button';customize.onclick=()=>showCatalogueDetails(name,items,true);root.append(customize);}
 }
 const pair=key==='FP'?flutedIds:key==='BP02'?trioIds:null;
 // Fixed catalogue packages: all listed dimensions are included.
 configRegistry.set(root,{items,photo,canvas,note,styled,live,sizePick,colorPick,swatch,details,price,quote,stage,key,name,designUi});
 return root;
}
function syncConfigurators(){
 const mode=el('mode').value;
 document.querySelectorAll('[data-config-family]').forEach(root=>{
  const c=configRegistry.get(root);if(!c)return;
  const p=chosenProduct(c.items);c.sizePick.value=p.id;
  const palette=mode==='rental'?colours.slice(0,6):colours;
  let code=chosenColours.get(p.id)||'001';if(!palette.some(v=>v[0]===code)){code='001';chosenColours.set(p.id,code)}
  const colour=palette.find(v=>v[0]===code)||palette[0];if(!colour)return;
  const optionsKey=mode+':'+palette.length;
  if(c.colorPick.dataset.optionsKey!==optionsKey){c.colorPick.replaceChildren();for(const co of palette){const o=node('option',co[1]+' · '+(co[0]==='001'?'Included':extraLabel(co[0],mode)));o.value=co[0];c.colorPick.append(o)}c.colorPick.dataset.optionsKey=optionsKey;}
  c.colorPick.value=code;c.swatch.style.backgroundColor=colour[2];
  const ids=c.items.map(item=>item.id);
  c.details.textContent=(ids.length>1?'Includes '+ids.length+' pieces: '+c.items.map(item=>item.size).join(' · '):p.size)+' · Standard white';
  c.price.textContent=money(packagePrice(ids,'sale'))+' purchase · '+money(packagePrice(ids,'rental'))+'/day';
  c.quote.dataset.quoteIds=JSON.stringify(ids);c.quote.dataset.quoteLabel=ids.length>1?'Add complete package to cart':'Add to cart';c.quote.onclick=()=>{for(const id of ids){if(!cart.has(id)){cart.set(id,1);chosenColours.set(id,'001')}}renderCart()};refreshQuoteButton(c.quote);
  const active=previewActive.has(c.key);c.photo.hidden=active;c.canvas.hidden=!active;c.note.hidden=!active;c.styled.setAttribute('aria-pressed',String(!active));c.live.setAttribute('aria-pressed',String(active));
  if(active&&typeof window.drawProductPreview==='function')window.drawProductPreview(c.canvas,p,colour,designArt(p.id));if(c.designUi)c.designUi.sync();
 });
}
function render(){
 el('products').replaceChildren();const groups=new Map();
 const query=el('product-search').value.trim().toLowerCase().split(/\s+/).filter(Boolean);
 const matches=products.filter(p=>(!el('category').value||p.category===el('category').value)&&query.every(word=>JSON.stringify(p).toLowerCase().includes(word)));
 el('product-search-status').textContent=query.length?(matches.length?matches.length+' matching product pieces':'No matching products. Try another search.') : '';
 el('layered-rainbow-arch').hidden=query.length>0&&!matches.some(p=>p.id==='BP03');
 const matchedFamilies=new Set(matches.map(familyKey));for(const p of products){if(!matchedFamilies.has(familyKey(p)))continue;const base=p.name.replace(/ — (Small|Medium|Large)$/,'');const name=['BP01','BP02','CS','FP'].includes(familyKey(p))?base+' trio':base;if(!groups.has(name))groups.set(name,[]);groups.get(name).push(p)}
 for(const [name,items] of groups){
  const c=node('article','','product catalogue-product');c.dataset.productIds=items.map(p=>p.id).join(',');c.dataset.canonicalName=name;
  c.append(node('h3',name),buildConfigurator(name,items));
  if(items[0].id==='BP04'){const specs=node('details','','size-disclosure');specs.append(node('summary','Full construction dimensions'),node('p',royalSpecs));c.append(specs)}
  el('products').append(c);
 }
 syncProductColours();
}
function renderFeaturedRainbow(){const p=products.find(p=>p.id==='BP03'),root=el('rainbow-prices');if(!p||!root)return;root.replaceChildren(node('strong',money(p.sale)+' purchase · '+money(p.rental)+'/day'),node('p','7 ft high × 4 ft wide · Standard white'),quoteButton([p.id],'Add rainbow arch to cart'));const b=node('button','View details','outline-action');b.type='button';b.onclick=()=>{previewActive.add(familyKey(p));showCatalogueDetails(p.name,[p])};root.append(b);}
function colourPicker(id,mode){const wrap=node('div','','colour-picker');const selected=chosenColours.get(id)||'001';const choices=mode==='rental'?colours.slice(0,6):colours;const current=choices.find(c=>c[0]===selected)||choices[0];if(!current)return wrap;chosenColours.set(id,current[0]);const disclosure=node('details','','colour-disclosure');disclosure.append(node('summary','Change colour — '+current.join(' · ')+(current[0]!=='001'?' ('+extraLabel(current[0],mode)+'/unit)':'')));const grid=node('div','','colour-grid');for(const [code,name,hex] of choices){const b=node('button',code+' · '+name+' · '+hex+(code!=='001'?' ('+extraLabel(code,mode)+'/unit)':''),'colour-choice');b.type='button';b.setAttribute('aria-pressed',String(code===current[0]));const sw=node('span','','swatch swatch-'+code);b.prepend(sw);b.onclick=()=>{chosenColours.set(id,code);const p=products.find(x=>x.id===id);if(p){selectedSizes.set(familyKey(p),id);previewActive.add(familyKey(p))}renderCart()};grid.append(b)}disclosure.append(grid);wrap.append(disclosure);return wrap;}
function renderCart(){syncProductColours();const mode=el('mode').value;el('dateWrap').hidden=mode!=='rental';el('date').required=mode==='rental';el('items').replaceChildren();let total=0,count=0;for(const [id,q] of cart){const p=products.find(p=>p.id===id);if(!p)continue;const picker=node('span', 'Finish: '+(colours.find(c=>c[0]===(chosenColours.get(id)||'001'))?.[1]||'Pure White'));const code=chosenColours.get(id)||'001';const unit=p[mode]+colourExtra(code,mode);total+=unit*q;count+=q;const l=node('div','','line'),qty=node('input');qty.type='number';qty.min=1;qty.max=mode==='rental'?20:99999999;qty.value=q;qty.setAttribute('aria-label','Quantity for '+p.name);qty.onchange=()=>{cart.set(id,Math.max(1,Math.min(Number(qty.max),Math.trunc(Number(qty.value)||1))));renderCart()};const rm=node('button','Remove');rm.onclick=()=>{cart.delete(id);renderCart()};l.append(node('span',p.name+' — '+money(unit)),qty,rm,picker);if(hasDesign(eventDesigns.get(id))){const design=node('div','','cart-design');design.append(node('p',designSummary(eventDesigns.get(id))+' — inspiration only (not included in your order).'));const edit=node('button','Edit event design','outline-action');edit.type='button';edit.onclick=()=>{selectedSizes.set(familyKey(p),p.id);showCatalogueDetails(p.name,products.filter(x=>familyKey(x)===familyKey(p)),true)};design.append(edit);l.append(design)}el('items').append(l)}const savings=trioDiscount(mode,cart);total-=savings;el('count').textContent=count;el('total').textContent=(savings?'Package savings: '+money(savings)+' · ':'')+'Equipment subtotal: '+money(total);const deposits=el('rentalDepositEstimate');deposits.hidden=mode!=='rental'||!count;deposits.textContent='Automatic rental checkout: full rental price plus refundable damage deposit '+money(count*10000)+' ($100 per item), with tax and any delivery displayed before payment.';el('submit').disabled=!cart.size;el('request-section').hidden=!cart.size;syncOrderButton();syncQuoteButtons();syncProductColours();}
el('product-search').oninput=render;el('category').onchange=render;el('mode').onchange=renderCart;
el('submit').onclick=()=>{if(!cart.size)return;el('request-section').scrollIntoView({behavior:'smooth',block:'start'});el('commercial-form').elements.name.focus({preventScroll:true})};
fetch('/api/catalogue').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{products=d.products;colours=d.colours||[];if(d.card_after_confirmation){const methods=el('commercial-form').elements.payment_preference;const card=node('option','Credit or debit card after confirmation');card.value='card';methods.append(card);el('checkout-payment-guidance').hidden=false}for(const cat of new Set(products.map(p=>p.category))){const o=node('option',cat);o.value=cat;el('category').append(o)}restoreReorder();render();renderFeaturedRainbow();renderCart();renderPackages()}).catch(()=>{el('products').textContent='Catalogue unavailable. Refresh to retry.'});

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

function detailColours(){
 const wrap=node('details','','detail-colours colour-disclosure');wrap.append(node('summary','Choose your colour — tap to view chart'));
 const mode=node('select');mode.setAttribute('aria-label','Colour chart for purchase or rental');
 for(const [v,t] of [['rental','Rental colours'],['sale','Purchase colours']]){const o=node('option',t);o.value=v;mode.append(o)}
 mode.value=el('mode').value;
 const grid=node('div','','colour-grid'),status=node('p');status.setAttribute('role','status');
 let selected='001';
 function draw(){grid.replaceChildren();const choices=mode.value==='rental'?colours.slice(0,6):colours;if(!choices.some(c=>c[0]===selected))selected='001';
 for(const [code,name,hex] of choices){const b=node('button',code+' · '+name+' · '+hex+(' ('+extraLabel(code,mode.value)+')'),'colour-choice');b.type='button';b.setAttribute('aria-pressed',String(code===selected));b.prepend(node('span','','swatch swatch-'+code));b.onclick=()=>{selected=code;draw();wrap.open=false;wrap.querySelector('summary').textContent='Colour '+code+' — '+name+' · '+hex+(code!=='001'?' ('+extraLabel(code,mode.value)+'/unit)':'')+' — change colour'};grid.append(b)}
 const c=choices.find(c=>c[0]===selected);status.textContent=c?'Selected: '+c.join(' · ')+' — choose this same code in your cart.':'Colour chart is loading. Reopen the details if necessary.';}
 mode.onchange=()=>{draw();wrap.querySelector('summary').textContent='Choose your colour — tap to view chart'};wrap.append(mode,status,grid,node('p','Digital colour references; actual paint finish may vary.'));draw();return wrap;
}

function showDetails(title,img,link,items,concept){
 heading.textContent=title; picture.alt=title+' — styled event design'; picture.hidden=!img; if(img)picture.src=img;
 full.hidden=!link; if(link)full.href=link;
 info.replaceChildren();
 
 if(!concept && !items.length){info.append(node('p','Catalogue is loading or unavailable. Close and retry.'));}
 if(items.length)info.append(sizePicker(items));
 for(const p of items){
  const unit=node('article','','detail-unit');
  unit.append(node('h3',p.name),node('p','Purchase: '+(p.sale===null?'Contact us':money(p.sale))),node('p','Rental: '+(p.rental===null?'Contact us':money(p.rental)+' / day')));
  if(p.id){unit.append(quoteButton([p.id]));}
  info.append(unit);
 }
 // Custom finishes are available by separate inquiry.
 syncProductColours();
 if(!detail.open)detail.showModal();
}

const gallerySets={
 'F334A20F':{name:'Complete White Event Collection',rows:[['Classic arch backdrop trio','24 × 48, 30 × 60, 36 × 72 in',599.99,195],['Fluted pedestal trio','16 × 24; 18 × 30; 20 × 36 in (diameter × height)',749.99,150],['Classic portable bar','48 × 20 × 42 in',549.99,109.99],['Champagne wall — 24 glasses','36 × 72 in',549.99,149],['Classic candy cart','48 × 24 × 72 in',899.99,175],['Welcome stand','60 in high',149.99,35]],note:'Flowers, food, drinks, glassware and styling excluded. Contact us about larger custom dimensions.'},
 '33CD7158':{name:'Classic Arch Backdrop Trio',rows:[['Small','24 × 48 in',249.99,45],['Medium','30 × 60 in',299.99,65],['Large','36 × 72 in',359.99,85]],note:'Larger 48 × 96 in concept arrangement is not a standard catalogue item.'},
 'C2E18B5B':{name:'Fluted Round Cake Pedestal Trio',rows:[['Short pedestal','16 in diameter × 24 in high',249.99,45],['Medium pedestal','18 in diameter × 30 in high',279.99,55],['Tall pedestal','20 in diameter × 36 in high',329.99,65]],note:'Backdrops, cake and flowers excluded. Final construction and availability confirmed before ordering.'},
 '85DC525A':{name:'Classic White Portable Bar',rows:[['Standard bar','48 × 20 × 42 in',549.99,109.99]],note:'Larger pictured concept: 72 × 24 × 42 in, not a standard catalogue item. Decorations and drinks excluded.'},
 '528D8990':{name:'White Champagne Display Wall',rows:[['Standard 24-glass wall','36 × 72 in',549.99,149]],note:'The picture illustrates a larger capacity than the standard unit. Larger version is not a standard catalogue item. Glassware, drinks and flowers excluded.'},
 'C94CD805':{name:'Classic White Candy Cart',rows:[['Candy cart with canopy','48 × 24 × 72 in',899.99,175]],note:'Candy, jars, flowers and serving accessories excluded.'},
 '109D5548':{name:'Arched Welcome Sign Stand',rows:[['Welcome stand','60 in high',149.99,35]],note:'Flowers and personalized lettering excluded.'},
 'A0C41DDD':{name:'Custom Event Equipment Design Specifications',rows:[],note:'Reference drawing only; not a rental or sale unit. Concept arch arrangement: 48 × 96 in overall; panel widths 36, 48, 36 in. Round pedestals: 16 × 30, 20 × 36 and 18 × 24 in (diameter × height). Custom bar: 72 × 24 × 42 in. Contact us about custom manufacturing.'}
};

const galleryPriceIds={
 'F334A20F':[['BP02-S','BP02-M','BP02-L'],['FP-S','FP-M','FP-L'],['PB01'],['CW01'],['CC01'],['WS01']],
 '33CD7158':[['BP02-S'],['BP02-M'],['BP02-L']],
 'C2E18B5B':[['FP-S'],['FP-M'],['FP-L']],
 '85DC525A':[['PB01']], '528D8990':[['CW01']], 'C94CD805':[['CC01']], '109D5548':[['WS01']]
};
function galleryRows(key,set){return set.rows.map(([name,size],i)=>{const ids=galleryPriceIds[key]?.[i];const matches=ids?.map(id=>products.find(p=>p.id===id));return {name,size,sale:matches?.every(Boolean)?packagePrice(ids,'sale'):null,rental:matches?.every(Boolean)?packagePrice(ids,'rental'):null}})}
function galleryNote(set){return set.note.replace(/Equipment package total: \$2,300 purchase \/ \$799 daily rental\. /,'').replace(/Three-piece total: \$597 purchase \/ \$195 daily rental\. /,'').replace(/Proposed round-pedestal prices based on existing square-stand rates: \$357 purchase \/ \$120 daily rental for all three\. /,'Contact us about non-standard pedestal sizes. ').replace(/Three-bag total: \$187 purchase \/ \$30 daily rental\. /,'')}
const styledGallery={'F334A20F':'collection','33CD7158':'classic','C2E18B5B':'fluted','C94CD805':'cart','528D8990':'champagne','85DC525A':'bar','109D5548':'welcome'};
document.querySelectorAll('.gallery figure').forEach((figure,i)=>{
 const link=figure.querySelector('a'), img=link.querySelector('img');
 const key=figure.dataset.galleryKey;
 const set=gallerySets[key]; if(!set)return;
 const title=set.name; const styled=styledGallery[key];if(styled){img.src='/styled/'+styled+'.webp?v=styled-only-20261224';img.alt=title+' — styled with gold drapery and emerald, gold and ivory balloons';}
 const caption=node('figcaption',title+' · View details');figure.append(caption);
 link.setAttribute('aria-label','View details for '+title);
 link.addEventListener('click',e=>{e.preventDefault();const idsForConfig=galleryPriceIds[key]?.flat();const realItems=idsForConfig?.map(id=>products.find(p=>p.id===id));if(styled&&key!=='F334A20F'&&realItems?.length&&realItems.every(Boolean)){showCatalogueDetails(title,realItems);info.append(node('p',galleryNote(set)));return;}showDetails(title,img.src,styled?img.src:link.href,galleryRows(key,set),false);if(styled){info.prepend(node('p',stylingNote));} if(key==='33CD7158'||key==='C2E18B5B'){const ids=key==='33CD7158'?trioIds:flutedIds;const price=packagePrice(ids,'sale'),rent=packagePrice(ids,'rental');if(price!==null&&rent!==null){const saving=trioDiscount('sale',new Map(ids.map(id=>[id,1])));const bundle=node('article','','detail-unit');bundle.append(node('h3','Complete three-piece package'),node('p','Purchase: '+money(price)+' · Rental: '+money(rent)+' / day'),node('p','Includes all three pieces in standard white'+(saving?' · Save '+money(saving)+' on purchase':'')),quoteButton(ids,'Add complete trio to cart'));info.prepend(bundle)}} if(!set.rows.length)info.replaceChildren(); if(!set.rows.length){const specs=node('details','','size-disclosure');specs.append(node('summary','View design sizes / specifications'),node('p',galleryNote(set)));info.append(specs)}else{const notes=info.querySelector('.size-disclosure');if(notes)notes.append(node('p',galleryNote(set)))} info.append(node('p','CAD before tax. Availability and orders require separate confirmation.'))});
 caption.addEventListener('click',()=>link.click());
});
document.getElementById('products').addEventListener('click',e=>{
 const card=e.target.closest('.product');if(!card||e.target.closest('button,a,input,select,details,summary,label,.product-configurator'))return;
 const ids=(card.dataset.productIds||'').split(',');const items=products.filter(p=>ids.includes(p.id));if(items.length)showCatalogueDetails(card.dataset.canonicalName,items);
});

/* Package estimates use existing catalogue IDs and the server-authoritative unit prices. */
const packages=[
 {name:'Classic Arch Backdrop Trio',ids:trioIds},
 {name:'Fluted Round Cake Pedestal Trio',ids:flutedIds},
 {name:'Wedding package',ids:['BP02-S','BP02-M','BP02-L','CW01','CS-S','CS-M','CS-L','WS01']},
 {name:'Birthday package',ids:['BP02-S','BP02-M','BP02-L','CS-S','CS-M','CS-L','CC01']},
 {name:'Baby shower package',ids:['BP02-S','BP02-M','BP02-L','CS-S','CS-M','CS-L','WS01']},
 {name:'Corporate package',ids:['BP01-L','PB01','WS01']}
];
function renderPackages(){
 const root=el('event-packages');if(!root)return;root.replaceChildren();
 for(const pack of packages){
 const units=pack.ids.map(id=>products.find(p=>p.id===id));if(units.some(p=>!p))continue;
 const card=node('article','','product event-package-card');card.append(node('h3',pack.name));
 const groups=new Map();
 for(const p of units){const name=p.name.replace(/ — (Small|Medium|Large)$/,'');if(!groups.has(name))groups.set(name,[]);groups.get(name).push(p)}
 const contents=node('ul','','package-contents');
 for(const [name,items] of groups){
  const item=node('li','','package-item');
  const src=productImage(items[0]);if(src){const img=node('img','','package-image');img.src=src;img.alt='';img.loading='lazy';img.decoding='async';img.width=96;img.height=96;item.append(img)}
  const details=node('div','','package-item-details');details.append(node('strong',(items.length>1?items.length+' × ':'')+name));
  for(const p of items)details.append(node('span',p.size,'package-dimension'));
  item.append(details);contents.append(item);
 }
 card.append(contents);
 const rates=node('div','','package-prices');
 for(const [label,mode] of [['Purchase','sale'],['Rent per day','rental']]){
  const rate=node('div','','package-rate');rate.append(node('span',label),node('strong',money(packagePrice(pack.ids,mode))));rates.append(rate);
 }
 card.append(rates);
 const b=quoteButton(units.map(p=>p.id),'Add package to cart');card.append(b);root.append(card)
 }
}
function initEventPlanner(){
 const section=el('event-planner');if(!section)return;
 const dateInput=el('planner-date'),postal=el('planner-postal'),result=el('planner-result');
 el('planner-apply').onclick=async()=>{
 const value=postal.value.trim().toUpperCase().replace(/\s+/g,'');
 const today=new Date();const localDay=[today.getFullYear(),String(today.getMonth()+1).padStart(2,'0'),String(today.getDate()).padStart(2,'0')].join('-');
 if(!dateInput.value||dateInput.value<localDay){result.textContent='Choose a valid upcoming event date.';return;}
 if(value&&!/^[ABCEGHJ-NPRSTVXY][0-9][ABCEGHJ-NPRSTV-Z][0-9][ABCEGHJ-NPRSTV-Z][0-9]$/.test(value)){result.textContent='Enter a valid Canadian postal code or leave it blank for Grab & Go.';return;}
 el('mode').value='rental';el('date').value=dateInput.value;if(value){el('fulfilment').value='delivery';el('deliveryPostal').value=value;syncFulfilment()}renderCart();
 result.textContent='Event date added to your cart. '+(value?'Delivery to '+value.slice(0,3)+' '+value.slice(3)+' requires delivery confirmation. ':'Pickup requested. ')+'Checking inventory…';
 const day=dateInput.value;try{const r=await fetch('/api/availability?date='+encodeURIComponent(day));if(!r.ok)throw Error();const d=await r.json();if(dateInput.value!==day)return;const summary=Array.from(cart,([id,q])=>{const p=products.find(x=>x.id===id);return (p?.name||id)+': '+(Object.hasOwn(d.stock,id)?(d.stock[id]>=q?'quantity available in inventory':'insufficient stock'):'stock not configured')});result.textContent=(summary.length?summary.join(' · '):'Add items to your cart to check individual stock.')+' — No reservation made. Stock is rechecked and held when you proceed to eligible automatic checkout.';}catch{result.textContent='Inventory check unavailable. No reservation made.';}
 };
 const file=el('design-inspiration');file.onchange=()=>{const f=file.files[0];const out=el('inspiration-status');if(!f){out.textContent='';return}if(!['image/jpeg','image/png','image/webp'].includes(f.type)||f.size>10*1024*1024){file.value='';out.textContent='Choose a JPG, PNG or WebP image under 10 MB.';return}out.textContent='Selected locally: '+f.name+'. This image has not been uploaded or sent.'};
}
initEventPlanner();

/* Monthly rental date picker. Availability is checked only for a selected date. */
function initRentalCalendar(){
 const input=el('planner-date'), result=el('planner-result'), cartDate=el('date');
 if(!input||!result||!cartDate)return;
 const iso=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
 const today=()=>iso(new Date());
 let month=new Date();month=new Date(month.getFullYear(),month.getMonth(),1,12);
 input.min=today();cartDate.min=today();
 const panel=node('div','','rental-calendar');panel.setAttribute('aria-label','Rental calendar');
 const controls=node('div','','calendar-controls'),prev=node('button','Previous'),next=node('button','Next'),title=node('strong');
 prev.type=next.type='button';title.setAttribute('aria-live','polite');controls.append(prev,title,next);
 const grid=node('div','','calendar-grid'),hint=node('p','Select a date to check the stock of items in your cart. Dates are not confirmed bookings until payment succeeds.','calendar-hint');
 panel.append(controls,grid,hint);input.closest('label').after(panel);
 const apply=el('planner-apply');apply.textContent='Check availability and update cart';
 const intro=el('event-planner').querySelector('p');intro.textContent='Choose your event date, add equipment to your cart and check configured inventory. Eligible in-stock white equipment can be booked online.';
 let checkedVersion=0,monthVersion=0;
 function invalidate(){checkedVersion++;result.textContent='Availability not checked for the current selection. Select Check availability to update.'}
 async function colourDays(){
  const version=++monthVersion,monthKey=iso(month).slice(0,7);
  if(!cart.size)return;
  try{
   const r=await fetch('/api/availability/month?month='+encodeURIComponent(monthKey));if(!r.ok)throw Error();
   const d=await r.json();if(version!==monthVersion)return;
   for(const b of grid.querySelectorAll('[data-rental-day]')){
    const stock=d.days[b.dataset.rentalDay];if(!stock||b.disabled)continue;
    const items=[...cart],known=items.every(([id])=>Object.hasOwn(stock,id)),available=known&&items.every(([id,qty])=>stock[id]>=qty);
    const label=!known?'stock not configured':available?'stock available':'insufficient stock';
    b.textContent=b.dataset.rentalDay.slice(-2)+' '+(!known?'?':available?'✓':'×');
    b.title=label;b.setAttribute('aria-label',b.dataset.rentalDay+' — '+label);
   }
  }catch{if(version===monthVersion)hint.textContent='Calendar stock could not be checked. Select a date to retry.';}
 }
 function draw(){
  title.textContent=new Intl.DateTimeFormat('en-CA',{month:'long',year:'numeric'}).format(month);
  prev.disabled=iso(month).slice(0,7)<=today().slice(0,7);
  grid.replaceChildren();
  for(const day of ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])grid.append(node('span',day,'calendar-weekday'));
  for(let i=0;i<month.getDay();i++)grid.append(node('span','','calendar-blank'));
  const days=new Date(month.getFullYear(),month.getMonth()+1,0,12).getDate();
  for(let i=1;i<=days;i++){
   const d=new Date(month.getFullYear(),month.getMonth(),i,12),value=iso(d),b=node('button',String(i),'calendar-day');
   b.type='button';b.dataset.rentalDay=value;b.disabled=value<today();b.setAttribute('aria-label',new Intl.DateTimeFormat('en-CA',{dateStyle:'full'}).format(d));b.setAttribute('aria-pressed',String(value===input.value));
   b.onclick=()=>{input.value=value;cartDate.value=value;el('mode').value='rental';renderCart();draw();apply.click();};grid.append(b);
  }
  hint.textContent='✓ available · × insufficient stock · ? stock not configured. Availability is rechecked before booking.';colourDays();
 }
 prev.onclick=()=>{if(!prev.disabled){month=new Date(month.getFullYear(),month.getMonth()-1,1,12);draw()}};
 next.onclick=()=>{month=new Date(month.getFullYear(),month.getMonth()+1,1,12);draw()};
 function sync(source,target){if(source.value){const d=new Date(source.value+'T12:00:00');if(Number.isFinite(d.getTime()))month=new Date(d.getFullYear(),d.getMonth(),1,12)}target.value=source.value;invalidate();draw()}
 input.addEventListener('change',()=>sync(input,cartDate));
 cartDate.addEventListener('change',()=>sync(cartDate,input));
 // Discard outdated checks when the cart changes; no stock is held by this page.
 const original=apply.onclick;
 apply.onclick=async()=>{
  const version=++checkedVersion, selected=input.value, signature=JSON.stringify(Array.from(cart));
  await original();
  if(version!==checkedVersion||selected!==input.value||signature!==JSON.stringify(Array.from(cart)))invalidate();
 };
 let previous=JSON.stringify(Array.from(cart));
 const observer=new MutationObserver(()=>{const current=JSON.stringify(Array.from(cart));if(current!==previous){previous=current;invalidate();draw()}});
 observer.observe(el('items'),{childList:true});
 el('mode').addEventListener('change',invalidate);
 draw();
}
initRentalCalendar();

function restoreReorder(){
 try{const raw=sessionStorage.getItem('tdot-reorder');if(!raw)return;sessionStorage.removeItem('tdot-reorder');const d=JSON.parse(raw);if(!['sale','rental'].includes(d.mode)||!Array.isArray(d.items))return;el('mode').value=d.mode;el('date').value='';for(const i of d.items.slice(0,products.length)){if(products.some(p=>p.id===i.id)&&Number.isInteger(i.qty)&&i.qty>=1&&i.qty<=(d.mode==='rental'?20:99999999)){cart.set(i.id,i.qty);chosenColours.set(i.id,colours.some(c=>c[0]===i.colour)?i.colour:'001')}}el('status').textContent='Previous items loaded. Review current prices and choose a new rental date if needed.'}catch{}
}

let deliveryVersion=0;
async function syncFulfilment(){
 const v=++deliveryVersion,method=el('fulfilment').value,postal=el('deliveryPostal').value,mode=el('mode').value;
 el('postalWrap').hidden=method!=='delivery';el('addressWrap').hidden=method!=='delivery';el('pickupPrefs').hidden=method!=='pickup';
 const out=el('fulfilmentNote');out.textContent=method==='pickup'?'Grab & Go selected — free. Location and time require confirmation.':method==='delivery'?'Enter your postal code for an estimated delivery fee.':'Delivery charges are not included.';
 if(method!=='delivery'||postal.replace(/\s/g,'').length!==6)return;
 try{const r=await fetch('/api/delivery-estimate?mode='+encodeURIComponent(mode)+'&postal='+encodeURIComponent(postal));const d=await r.json();if(v!==deliveryVersion)return;out.textContent=!r.ok?d.error:d.delivery_fee===null?(d.distance_km!=null?d.distance_km+' km — contact us to arrange delivery.':'Delivery fee requires confirmation.'):'Estimated delivery fee: '+money(d.delivery_fee)+' · '+(d.distance_km!=null?d.distance_km+' km driving, about '+d.estimated_minutes+' min (postal-code estimate)':d.zone)+'. Before tax; arrangements require confirmation.'}catch{if(v===deliveryVersion)out.textContent='Delivery fee will be confirmed separately.'}
}
el('fulfilment').addEventListener('change',syncFulfilment);el('deliveryPostal').addEventListener('input',syncFulfilment);el('mode').addEventListener('change',syncFulfilment);syncFulfilment();

let commercialKey=null,commercialSignature=null,commercialBusy=false,submittedSignature=null;
let pickupOptions={enabled:false},extendedStock=null,extendedFee=null,extendedVersion=0,extendedSignature='';
async function refreshExtended(){
 const mode=el('mode').value,method=el('fulfilment').value,day=el('date').value,postal=el('deliveryPostal').value;
 const signature=JSON.stringify([mode,method,day,postal,[...cart]]);if(signature===extendedSignature)return;extendedSignature=signature;const version=++extendedVersion;extendedStock=null;extendedFee=null;syncOrderButton();updateCheckoutReview();
 try{const [stock,fee]=await Promise.all([mode==='rental'&&day?fetch('/api/availability?date='+encodeURIComponent(day)).then(r=>r.ok?r.json():null):null,method==='delivery'&&postal.replace(/\s/g,'').length===6?fetch('/api/delivery-estimate?mode='+mode+'&postal='+encodeURIComponent(postal)).then(r=>r.ok?r.json():null):null]);if(version!==extendedVersion)return;extendedStock=stock;extendedFee=fee;syncOrderButton();updateCheckoutReview()}catch{}
}

function pickupTotal(){
 const mode=el('mode').value,method=el('fulfilment').value,ext=pickupOptions.extended||{};
 if(!pickupOptions.enabled||!cart.size||!['pickup','delivery'].includes(method))return null;
 if([...cart.keys()].some(id=>(pickupOptions.paused||[]).includes(id)))return null;
 if(method==='delivery'&&(!ext.delivery||!Number.isInteger(extendedFee?.delivery_fee)||el('deliveryAddress').value.trim().length<8))return null;
 if(mode==='rental'&&(!ext.rental||!extendedStock||extendedStock.date!==el('date').value||!extendedStock.booking_enabled||el('date').value<=new Date().toLocaleDateString('sv-SE',{timeZone:'America/Toronto'})||(method==='delivery'&&!ext.rental_delivery_trips)))return null;
 let subtotal=0,made=0;
 for(const [id,qty] of cart){
  const p=products.find(row=>row.id===id),colour=chosenColours.get(id)||'001';if(!p)return null;
  if(mode==='rental'){if(colour!=='001'||(extendedStock.stock[id]||0)<qty)return null;subtotal+=p.rental*qty;continue;}
  const ready=colour==='001'?Math.min(qty,pickupOptions.stock[id]||0):0;
  const toMake=qty-ready;if(toMake&&!(pickupOptions.made_to_order||[]).includes(id))return null;
  made+=toMake;subtotal+=(p.sale+colourExtra(colour,'sale'))*qty;
 }
 subtotal-=trioDiscount(mode,cart);const delivery=method==='delivery'?extendedFee.delivery_fee*(mode==='rental'?ext.rental_delivery_trips:1):0;const deposit=mode==='rental'?(ext.deposit_rule==='item'?10000*[...cart.values()].reduce((a,b)=>a+b,0):ext.deposit_rule==='half'?Math.max(10000,Math.ceil(subtotal/2)):10000):0;const tax=Math.floor(((subtotal+delivery)*pickupOptions.tax_bps+5000)/10000);
 const extra=Math.ceil(Math.max(0,made-2)/2),days=made===1?[5,5]:made?[5+extra*2,7+extra*3]:null;
 if(subtotal+tax+delivery+deposit>99999999 || subtotal+tax+delivery+deposit<50)return null;
 return {tax,total:subtotal+tax+delivery+deposit,days,made,delivery,deposit};
}
async function refreshPickupOptions(){
 try{const r=await fetch('/api/instant-pickup/options');if(!r.ok)throw Error();pickupOptions=await r.json()}catch{pickupOptions={enabled:false}}
 syncOrderButton();updateCheckoutReview();
}
function orderData(){
 const f=el('commercial-form');
 const quotation={mode:el('mode').value,event_date:el('date').value||null,fulfilment:el('fulfilment').value,postal_code:el('deliveryPostal').value,items:Array.from(cart,([id,qty])=>({id,qty,colour:chosenColours.get(id)||'001'}))};
 return {name:f.elements.name.value,email:f.elements.email.value,payment_preference:pickupTotal()?'undecided':f.elements.payment_preference.value,consent:f.elements.consent.checked,quotation,...(quotation.fulfilment==='delivery'&&el('deliveryAddress').value.trim()?{delivery_address:el('deliveryAddress').value.trim()}:{}),...(quotation.fulfilment==='pickup'?{pickup_date:el('pickupDate').value,pickup_window:el('pickupWindow').value}:{})};
}
function syncOrderButton(){
 const b=el('request-button'),submitted=submittedSignature===JSON.stringify(orderData()),pay=pickupTotal();
 el('instant-pay-guidance').hidden=!pay;el('checkout-payment-guidance').style.display=pay?'none':'';el('request-pay-method').hidden=!!pay;el('request-pay-reminder').hidden=!!pay;
 b.disabled=!cart.size||commercialBusy||submitted;
 if(pay&&(pay.made||el('mode').value==='rental')){el('pickupDate').value='';el('pickupWindow').value='';}
 el('pickupDate').disabled=!!(pay&&(pay.made||el('mode').value==='rental'));el('pickupWindow').disabled=!!(pay&&(pay.made||el('mode').value==='rental'));
 b.textContent=commercialBusy?(pay?'Opening Stripe…':'Submitting your order…'):submitted?'✓ Order submitted':pay?'Pay '+money(pay.total)+' by card':'Place order';
 b.classList.toggle('quote-added',submitted);
}
el('commercial-form').onsubmit=async e=>{
 e.preventDefault();const b=el('request-button'),out=el('request-status');if(b.disabled||commercialBusy)return;
 if(!cart.size){out.textContent='Add equipment to your cart first.';return}
 if(el('mode').value==='rental'&&!el('date').reportValidity()){el('date').focus();return}
 const data=orderData(),pay=pickupTotal();if(pay){data.expected_total=pay.total;data.expected_production_days=pay.days;}const signature=JSON.stringify(data);if(signature!==commercialSignature){commercialKey=crypto.randomUUID();commercialSignature=signature}data.request_key=commercialKey;
 commercialBusy=true;syncOrderButton();out.textContent='Submitting your order…';
 try{const r=await fetch(pay?'/api/instant-pickup/start':'/api/order-request',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const d=await r.json();if(!r.ok)throw Error(d.error);if(pay){const url=new URL(d.url);if(url.protocol!=='https:'||url.hostname!=='checkout.stripe.com')throw Error('Invalid payment link');location.assign(url.href);return;}submittedSignature=signature;out.textContent=d.status==='already_received'?'This order was already received. Please do not submit it again.':'Order request received — '+d.reference+' · '+money(d.subtotal)+' equipment subtotal. '+(Number.isInteger(d.delivery_fee)?'Estimated delivery fee '+money(d.delivery_fee)+'. ':'Delivery fee not included. ')+'Your order is pending confirmation. No payment or reservation has been made.'}
 catch(err){out.textContent=err.message||'Unable to send. Please try again.';if(pay)refreshPickupOptions()}
 finally{commercialBusy=false;syncOrderButton()}
};
el('commercial-form').addEventListener('input',syncOrderButton);
for(const id of ['mode','date','fulfilment','deliveryPostal','pickupDate','pickupWindow'])el(id).addEventListener('input',syncOrderButton);

function updateCheckoutReview(){
 const root=el('checkout-review');root.replaceChildren();
 if(!cart.size){root.append(node('p','Choose equipment above to begin your order.'));return}
 const mode=el('mode').value;root.append(node('p',mode==='rental'?'One-day rental · '+(el('date').value||'Choose event date'):'Purchase'));
 for(const [id,qty] of cart){const p=products.find(p=>p.id===id);if(!p)continue;const colour=colours.find(c=>c[0]===(chosenColours.get(id)||'001'));root.append(node('p',p.name+' × '+qty+' · '+(colour?colour[1]:'White')))}
 if((pickupOptions.paused||[]).some(id=>cart.has(id)))root.append(node('p','Automatic payment is paused for the Royal Wave. You can still submit a request. To pay online for other eligible items, check out without the Royal Wave.'));
 root.append(node('p',el('total').textContent));const pay=pickupTotal();root.append(node('p',pay?(pay.delivery?'Delivery '+money(pay.delivery):'Free pickup')+' · Tax '+money(pay.tax)+(pay.deposit?' · Refundable damage deposit '+money(pay.deposit):'')+' · Final total '+money(pay.total):'Applicable tax and delivery are confirmed before payment.'));if(pay){
  root.append(node('p',mode==='rental'?'One-day rental (return on the event date). Date held at checkout and confirmed upon verified payment. Damage deposit refundable subject to return condition.':pay.days?'Made to order: '+pay.made+' item(s), estimated '+(pay.days[0]===pay.days[1]?String(pay.days[0]):pay.days.join('–'))+' business days. Fulfilment arranged when ready.':'In stock; fulfilment arranged with you.'));
  const terms=pickupOptions.terms;if(terms){root.append(node('p',terms.name+' · '+terms.address+' · '+terms.phone+' · '+terms.email),node('p',terms.refund_policy));}
 }
 if([...cart.keys()].some(id=>hasDesign(eventDesigns.get(id))))root.append(node('p','All decorations are visual inspiration only and are not included in your order.'));
}
new MutationObserver(()=>{updateCheckoutReview();refreshExtended()}).observe(el('items'),{childList:true,subtree:true});
for(const id of ['mode','date','fulfilment'])el(id).addEventListener('change',updateCheckoutReview);
for(const id of ['mode','date','fulfilment','deliveryPostal'])el(id).addEventListener('input',refreshExtended);
el('deliveryAddress').addEventListener('input',()=>{syncOrderButton();updateCheckoutReview()});
updateCheckoutReview();
refreshPickupOptions();refreshExtended();
async function showPickupReturn(){
 const query=new URLSearchParams(location.search),session=query.get('pickup_payment'),cancelled=query.has('pickup_unpaid');
 if(!session&&!cancelled)return;
 const out=el('instant-return'),section=el('request-section');section.before(out);out.hidden=false;
 out.textContent=session?'Verifying your card payment. Please do not pay again.':'You left the payment page. No new payment was taken by returning here.';
 out.focus();out.scrollIntoView();
 if(!session)return;
 for(let count=0;count<8;count++){
  try{
   const r=await fetch('/api/instant-pickup/status?session='+encodeURIComponent(session)), d=await r.json();
   if(r.ok&&d.status==='paid'){out.textContent='Payment verified. Order '+d.reference+'. We will contact you to arrange fulfilment.';return;}
   if(r.ok&&d.status==='expired'){out.textContent='This checkout expired without payment.';return;}
  }catch{}
  await new Promise(resolve=>setTimeout(resolve,2500));
 }
 out.textContent='Payment has not been verified yet. Do not pay again. Refresh to check or contact T Dot Backdrops if you received a Stripe receipt.';
}
showPickupReturn();

function syncShopMode(){const mode=el('mode').value;document.querySelectorAll('.shop-mode [data-shop-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.shopMode===mode)))}
document.querySelectorAll('[data-shop-mode]').forEach(b=>b.addEventListener('click',()=>{el('mode').value=b.dataset.shopMode;renderCart();syncFulfilment();syncShopMode()}));el('mode').addEventListener('change',syncShopMode);syncShopMode();



// Saved carts retain only equipment choices, not pricing, addresses or payment information.
async function savedCart(data){const r=await fetch('/api/customer/saved-cart',{method:data?'POST':'GET',headers:data?{'Content-Type':'application/json'}:{},...(data?{body:JSON.stringify(data)}:{})});if(r.status===401)return null;const out=await r.json();if(!r.ok)throw Error(out.error||'Saved cart unavailable');return out}
el('save-shop-cart').onclick=async()=>{const payload={mode:el('mode').value,items:[...cart].filter(([id])=>products.some(p=>p.id===id)).map(([id,qty])=>({id,qty,colour:chosenColours.get(id)||'001'}))};if(!payload.items.length){el('save-cart-result').textContent='Add equipment first.';return}try{const result=await savedCart(payload);if(!result){sessionStorage.setItem('tdot-saved-cart',JSON.stringify(payload))}el('save-cart-result').textContent=result?'Saved to your account.':'Saved in this browser tab. Sign in to save to your account.'}catch(e){el('save-cart-result').textContent=e.message}};
el('restore-shop-cart').onclick=async()=>{try{let result=await savedCart();if(!result||!result.cart){const local=sessionStorage.getItem('tdot-saved-cart');result=local?{cart:JSON.parse(local)}:{cart:null}}if(!result.cart||!result.cart.items.length){el('save-cart-result').textContent='No saved cart found.';return}if(cart.size&&!confirm('Replace the items currently in your cart?'))return;cart.clear();el('mode').value=result.cart.mode;el('date').value='';for(const i of result.cart.items)if(products.some(p=>p.id===i.id)){cart.set(i.id,i.qty);chosenColours.set(i.id,i.colour)}renderCart();el('save-cart-result').textContent='Restored. Review current prices and select a new rental date.'}catch(e){el('save-cart-result').textContent=e.message}};
fetch('/api/reviews').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{const root=el('review-list');root.replaceChildren();if(!d.reviews.length)root.append(node('p','No published customer reviews yet.'));for(const r of d.reviews){const article=node('article','','product');article.append(node('h3',r.rating+' / 5 stars · '+r.name),node('p','Verified completed order'),node('p',r.body));root.append(article)}}).catch(()=>{el('review-list').textContent='Reviews unavailable.'});
fetch('/api/plans').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{const root=el('plan-list');root.replaceChildren();if(!d.plans.length)root.append(node('p','Plans will appear here once reviewed and approved.'));for(const p of d.plans){const article=node('article','','product');const a=node('a','Request purchase');a.href='mailto:tdotbackdrops@gmail.com?subject='+encodeURIComponent('Purchase digital plan '+p.id);article.append(node('h3',p.title),node('p',p.description),node('strong',money(p.price)+' before applicable tax'),node('p','Digital PDF only. Payment and download access are confirmed separately.'),a);root.append(article)}}).catch(()=>{el('plan-list').textContent='Plan library unavailable.'});

el('clear-shop-cart').onclick=async()=>{try{await savedCart({clear:true});sessionStorage.removeItem('tdot-saved-cart');el('save-cart-result').textContent='Saved cart cleared.'}catch(e){el('save-cart-result').textContent=e.message}};

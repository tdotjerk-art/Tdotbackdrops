'use strict';
/* Scale-aware product previews with photorealistic decorative assets. Composite concepts, not actual event photos. */
(() => {
 const dimensions={
  'BP01-S':[24,48,2], 'BP01-M':[30,60,2], 'BP01-L':[36,72,2],
  'BP02-S':[24,48,2], 'BP02-M':[30,60,2], 'BP02-L':[36,72,2],
  BP03:[48,84,4], BP04:[144,96,4],
  'CS-S':[12,24,12], 'CS-M':[14,30,14], 'CS-L':[16,36,16],
  'FP-S':[18,24,18], 'FP-M':[16,30,16], 'FP-L':[20,36,20],
  PB01:[48,42,20],CW01:[36,72,6],CC01:[48,72,24],WS01:[22,60,5],
  'TB-S':[24,42,4],'TB-M':[30,48,4],'TB-L':[36,54,4]
 };
 const maxSizes={BP01:[36,72],BP02:[36,72],BP03:[48,84],BP04:[144,96],CS:[16,36],FP:[20,36],PB01:[48,42],CW01:[36,72],CC01:[48,72],WS01:[22,60],TB:[36,54]};
 const family=id=>id.replace(/-(S|M|L)$/,'');
 const mix=(hex,to,a)=>{
  const n=parseInt(hex.slice(1),16), channels=[n>>16,(n>>8)&255,n&255];
  return '#'+channels.map(v=>Math.round(v+(to-v)*a).toString(16).padStart(2,'0')).join('');
 };
 // A same-origin photo atlas is loaded once. Recolour its photographic shading rather
 // than painting flat shapes; all selected decoration colours remain independently editable.
 const photoAtlas=new Image(), waiting=new Map(), spriteCache=new Map();
 const spriteCells={"balloon":[0,0,158,192],"balloon-chrome":[192,0,182,192],"rose":[384,0,192,181],"hydrangea":[576,0,192,185],"peony":[768,0,192,185],"orchid":[0,192,181,192],"daisy":[192,192,192,192],"greenery":[384,192,173,192],"pampas":[576,192,156,192],"tulip":[768,192,126,192],"sunflower":[0,384,192,192],"leaves":[192,384,188,192],"butterfly":[384,384,192,146],"star":[576,384,192,186],"bauble":[768,384,149,192],"bow":[0,576,192,192],"lights":[192,576,192,149],"feathers":[384,576,174,192],"ribbon":[576,576,181,192],"lantern":[768,576,172,192],"fabric-pleated":[0,768,192,192],"fabric-velvet":[192,768,192,192],"fabric-sheer":[384,768,191,192],"fabric-swag":[576,768,192,192],"fabric-side":[768,768,192,192]};
 let photoReady=false;
 photoAtlas.onload=()=>{photoReady=true;for(const [canvas,args] of waiting)if(canvas.isConnected)draw(canvas,...args);waiting.clear()};
 photoAtlas.onerror=()=>waiting.clear();
 photoAtlas.src='/styled/decoration-photos-v1.webp';
 const metallic=new Set(['#ce9d28','#b9bdc4','#c58e80']);
 function sprite(name,hex){
  const src=spriteCells[name];if(!photoReady||!src)return null;
  const color=(hex||'#ffffff').toLowerCase(),key=name+'|'+color;
  if(spriteCache.has(key))return spriteCache.get(key);
  const [sx,sy,w,h]=src, c=document.createElement('canvas');c.width=w;c.height=h;
  const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(photoAtlas,sx,sy,w,h,0,0,w,h);
  if(color!=='natural'&&!/^#(?:fff(?:fff)?|f[0-9a-f]f[0-9a-f]f[0-9a-f])$/i.test(color)){
   const data=g.getImageData(0,0,w,h),a=data.data,n=parseInt(color.slice(1),16),rgb=[n>>16,(n>>8)&255,n&255];
   // Preserve intrinsic shadow detail and specular reflections for the selected material.
   for(let i=0;i<a.length;i+=4){if(!a[i+3])continue;const l=(a[i]*.2126+a[i+1]*.7152+a[i+2]*.0722)/255;
    for(let k=0;k<3;k++){const base=rgb[k],shade=l<.82?base*Math.pow(l/.82,1.3):base+(255-base)*Math.pow((l-.82)/.18,metallic.has(color)?1.8:3.3);a[i+k]=Math.max(0,Math.min(255,shade))}
   }g.putImageData(data,0,0);
  }
  if(spriteCache.size>=140)spriteCache.delete(spriteCache.keys().next().value);spriteCache.set(key,c);return c;
 }
 function draw(canvas,p,colour,design=null){
  if(!canvas||!p||!colour)return;
  if(design&&!photoReady&&!photoAtlas.complete){waiting.set(canvas,[p,colour,design]);for(const c of waiting.keys())if(!c.isConnected)waiting.delete(c)}else waiting.delete(canvas);
  const ctx=canvas.getContext('2d');if(!ctx)return;
  const W=720,H=540;canvas.width=W;canvas.height=H;
  const id=family(p.id),d=dimensions[p.id]||[36,60,3],max=maxSizes[id]||[36,60],base=430;
  const scale=Math.min(420/max[0],335/max[1]),w=d[0]*scale,h=d[1]*scale,x=(W-w)/2,y=base-h;
  const finish=colour[2],dark=mix(finish,0,.27),line=mix(finish,0,.42),light=mix(finish,255,.28);
  const bg=ctx.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#f8f5ee');bg.addColorStop(.78,'#f1e9dc');bg.addColorStop(1,'#e8dfd0');ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
  function stamp(name,color,cx,cy,width,height,angle=0,shadow=true){
   const img=sprite(name,color);if(!img)return false;
   const scale=Math.min(width/img.width,height/img.height),sw=img.width*scale,sh=img.height*scale;
   ctx.save();ctx.translate(cx,cy);ctx.rotate(angle);if(shadow){ctx.shadowColor='rgba(25,18,12,.24)';ctx.shadowBlur=5;ctx.shadowOffsetY=2}ctx.drawImage(img,-sw/2,-sh/2,sw,sh);ctx.restore();return true;
  }
  // Optional photographic fabric drapery is behind the selected equipment.
  if(design?.fabricHex&&photoReady){
   const f=design.fabricHex,style=design.drapeStyle||'pleated',img=sprite('fabric-'+style,f);
   if(img){ctx.save();if(style==='side'){ctx.drawImage(img,0,0,W*.29,base+7);ctx.translate(W,0);ctx.scale(-1,1);ctx.drawImage(img,0,0,W*.29,base+7)}
   else{ctx.globalAlpha=style==='sheer'?.82:1;const repeat=style==='swag'?2:3,tile=W/repeat;for(let i=0;i<repeat;i++){ctx.save();ctx.translate(i*tile+(i%2?tile:0),0);if(i%2)ctx.scale(-1,1);ctx.drawImage(img,0,0,tile+.5,base+7);ctx.restore()}}ctx.restore()}
  }else if(design?.fabricHex){
   const f=design.fabricHex,style=design.drapeStyle||'pleated';
   const drawFolds=(left,width,alpha=1,folds=30)=>{
    ctx.save();ctx.globalAlpha=alpha;
    ctx.fillStyle=mix(f,0,style==='velvet'?.35:.16);ctx.fillRect(left,0,width,base);
    for(let i=0;i<folds;i++){
     const xx=left+i*width/folds,ww=width/folds+1,g=ctx.createLinearGradient(xx,0,xx+ww,0);
     g.addColorStop(0,mix(f,0,style==='velvet'?.5:.29));g.addColorStop(.23,mix(f,255,style==='velvet'?.09:.25));g.addColorStop(.51,f);g.addColorStop(.83,mix(f,0,.32));g.addColorStop(1,mix(f,0,.11));
     ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(xx,0);ctx.bezierCurveTo(xx+4,base*.35,xx-6,base*.75,xx-2,base);ctx.lineTo(xx+ww,base);ctx.bezierCurveTo(xx+ww-3,base*.66,xx+ww+2,base*.28,xx+ww,0);ctx.closePath();ctx.fill();
    }ctx.restore();
   };
   if(style==='side'){drawFolds(0,W*.22,1,8);drawFolds(W*.78,W*.22,1,8)}
   else if(style==='sheer'){drawFolds(0,W,.52,42);drawFolds(0,W,.22,27)}
   else if(style==='swag'){
    drawFolds(0,W,.85,28);
    for(let j=0;j<3;j++){const a=j*W/3,b=(j+1)*W/3;for(let k=8;k>=0;k--){ctx.beginPath();ctx.moveTo(a,0);ctx.bezierCurveTo(a+(b-a)*.24,72+k*3,b-(b-a)*.24,72+k*3,b,0);ctx.lineWidth=12;ctx.strokeStyle=mix(f,k%2?255:0,k%2?.15:.19);ctx.stroke()}}
   }else drawFolds(0,W,1,style==='velvet'?20:30);
  }
  const floor=ctx.createLinearGradient(0,base-3,0,H);floor.addColorStop(0,'#e6ded0');floor.addColorStop(1,'#f2ece3');ctx.fillStyle=floor;ctx.fillRect(0,base, W,H-base);
  ctx.save();ctx.globalAlpha=.2;ctx.filter='blur(10px)';ctx.fillStyle='#554b3c';ctx.beginPath();ctx.ellipse(W/2,base+5,Math.min(240,w*.57+15),12,0,0,Math.PI*2);ctx.fill();ctx.restore();
  const gradient=(xx,ww,c=finish)=>{const g=ctx.createLinearGradient(xx,0,xx+ww,0);g.addColorStop(0,mix(c,0,.13));g.addColorStop(.2,mix(c,255,.1));g.addColorStop(.65,c);g.addColorStop(1,mix(c,0,.2));return g};
  function rect(xx,yy,ww,hh,fill=finish,stroke=line){ctx.fillStyle=fill;ctx.fillRect(xx,yy,ww,hh);if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1.5;ctx.strokeRect(xx+.75,yy+.75,Math.max(0,ww-1.5),Math.max(0,hh-1.5))}}
  function ellipse(xx,yy,rx,ry,fill,stroke){ctx.beginPath();ctx.ellipse(xx,yy,Math.max(1,rx),Math.max(1,ry),0,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1.5;ctx.stroke()}}
  function path(shape,fill,stroke=line){ctx.beginPath();shape(ctx);ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1.5;ctx.stroke()}}
  function archPath(c,xx,yy,ww,hh){let r=Math.min(ww/2,hh/2);c.moveTo(xx,yy+hh);c.lineTo(xx,yy+r);c.arc(xx+ww/2,yy+r,r,Math.PI,0);c.lineTo(xx+ww,yy+hh);c.closePath()}
  function plinth(xx,yy,ww,hh,round=false,flute=false){
   const depth=Math.min(28,ww*.18);
   if(!round){path(c=>{c.moveTo(xx,yy);c.lineTo(xx+depth,yy-depth);c.lineTo(xx+ww+depth,yy-depth);c.lineTo(xx+ww,yy);c.closePath()},light);path(c=>{c.moveTo(xx+ww,yy);c.lineTo(xx+ww+depth,yy-depth);c.lineTo(xx+ww+depth,yy+hh-depth);c.lineTo(xx+ww,yy+hh);c.closePath()},dark);rect(xx,yy,ww,hh,gradient(xx,ww));return}
   const ry=depth*.55;ellipse(xx+ww/2,yy+hh,ww/2,ry,dark,line);rect(xx,yy,ww,hh,gradient(xx,ww),null);
   if(flute){for(let i=0;i<18;i++){let px=xx+i*ww/18;rect(px,yy+2,ww/44,hh-2,mix(finish,0,.18),null);rect(px+ww/44,yy+2,ww/65,hh-2,mix(finish,255,.22),null)}}
   ellipse(xx+ww/2,yy,ww/2,ry,light,line);
  }
  if(id==='BP01'||id==='BP02'||id==='WS01'){
   if(id==='BP01'){rect(x+7,y-5,w,h,dark);rect(x,y,w,h,gradient(x,w))}
   else{path(c=>archPath(c,x+6,y-3,w,h+3),dark);path(c=>archPath(c,x,y,w,h),gradient(x,w));}
   if(id==='WS01')rect(x-13,base-7,w+26,10,dark);
  }else if(id==='BP03'){
   const step=w*.045,band=w*.22;
   for(let i=0;i<4;i++){
    const xx=x+i*step,yy=y+i*step,ww=w-2*i*step,hh=base-yy,inner=band-i*step*.45;
    ctx.beginPath();archPath(ctx,xx,yy,ww,hh);archPath(ctx,xx+inner,yy+inner,ww-2*inner,hh-inner+2);
    ctx.fillStyle=gradient(xx,ww,mix(finish,0,i*.055));ctx.fill('evenodd');ctx.strokeStyle=line;ctx.lineWidth=1.3;ctx.stroke();
   }
  }else if(id==='BP04'){
   const ch=60*scale,cw=13*scale,top=base-ch, gap=(w-cw)/3;
   for(let i=0;i<4;i++){let xx=x+gap*i;rect(xx,top,cw,ch,gradient(xx,cw));for(let j=1;j<6;j++)rect(xx+j*cw/6,top+7,1.5,ch-14,dark,null);rect(xx-4,top-3,cw+8,7,light);rect(xx-4,base-7,cw+8,7,light)}
   path(c=>{c.moveTo(x,top);c.lineTo(x,y+12);c.bezierCurveTo(x+w*.28,y-55,x+w*.57,y+72,x+w,y+37);c.lineTo(x+w,top);for(let i=2;i>=0;i--){const right=x+(i+1)*gap,left=x+i*gap+cw;c.lineTo(right,top);c.quadraticCurveTo((right+left)/2,top-39*scale,left,top)}c.lineTo(x,top);c.closePath()},gradient(x,w));
  }else if(id==='CS'||id==='FP'){plinth(x,y,w,h,id==='FP',id==='FP')}
  else if(id==='PB01'){
   plinth(x,y+9,w,h-9);rect(x-9,y,w+18,14,light);for(let i=0;i<3;i++){const pw=w/3;rect(x+i*pw+12,y+30,pw-24,h-52,gradient(x+i*pw,pw),dark)}
  }else if(id==='CW01'){
   rect(x,y,w,h,gradient(x,w));rect(x+7,y+7,w-14,h-14,finish);
   for(let r=0;r<4;r++){let yy=y+(r+1)*h/5;rect(x+12,yy,w-24,5,dark);for(let j=0;j<6;j++){const gx=x+23+j*(w-46)/5;ctx.strokeStyle='#857b70';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(gx-5,yy-18);ctx.quadraticCurveTo(gx-8,yy-9,gx,yy-7);ctx.quadraticCurveTo(gx+8,yy-9,gx+5,yy-18);ctx.moveTo(gx,yy-7);ctx.lineTo(gx,yy-2);ctx.moveTo(gx-4,yy-2);ctx.lineTo(gx+4,yy-2);ctx.stroke()}}
  }else if(id==='CC01'){
   const cartH=h*.43,cartY=base-cartH-16;rect(x+7,cartY,w-14,cartH,gradient(x,w));rect(x-5,cartY-5,w+10,12,light);rect(x+9,y+15,8,cartY-y-15,dark);rect(x+w-17,y+15,8,cartY-y-15,dark);
   path(c=>{c.moveTo(x-10,y+30);c.lineTo(x+8,y);c.lineTo(x+w-8,y);c.lineTo(x+w+10,y+30);c.closePath()},gradient(x,w));for(let i=0;i<2;i++){let xx=x+w*(i===0?.21:.79);ellipse(xx,base-22,24,24,light,line);for(let j=0;j<8;j++){const a=j*Math.PI/4;ctx.strokeStyle=dark;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(xx,base-22);ctx.lineTo(xx+22*Math.cos(a),base-22+22*Math.sin(a));ctx.stroke()}ellipse(xx,base-22,5,5,dark,line)}
  }else if(id==='TB'){
   // Fit width is known; bag height is illustrative, not a published dimension.
   const bag=finish;path(c=>c.roundRect(x,y,w,h,12),gradient(x,w,bag));rect(x+12,y+16,w-24,h-30,mix(bag,0,.08),dark);ctx.strokeStyle=dark;ctx.lineWidth=8;ctx.beginPath();ctx.roundRect(x+w*.35,y-22,w*.3,29,10);ctx.stroke();rect(x+6,y+8,4,h-16,dark,null);
  }
  // Organic, deterministic balloon garlands with individually shaded balloons.
  if(design?.balloonHexes?.length && design.balloonLayout!=='none'){
   const palette=design.balloonHexes, layout=design.balloonLayout, points=[];
   const seed=(i,n)=>{const v=Math.sin(i*37.719+n*17.449)*43758.5453;return v-Math.floor(v)};
   const push=(xx,yy,index)=>points.push({x:xx+(seed(index,1)-.5)*24,y:yy+(seed(index,2)-.5)*22,r:12+seed(index,3)*19,i:index});
   const left=Math.max(69,x-25),right=Math.min(W-69,x+w+25),top=Math.max(58,y+3);
   function column(xx,start,end,offset){const n=10;for(let i=0;i<n;i++) {const t=i/(n-1);push(xx+Math.sin(t*Math.PI*2)*15,start+(end-start)*t,offset+i);push(xx-19*Math.cos(t*Math.PI),start+(end-start)*t+8,offset+i+40)}}
   if(layout==='left'||layout==='both')column(left,top,base-17,0);
   if(layout==='right'||layout==='both')column(right,top,base-17,100);
   if(layout==='arch'){
    for(let i=0;i<23;i++){const t=i/22,xx=left+(right-left)*t,yy=top+Math.sin(t*Math.PI)*-27;push(xx,yy,200+i);}
    column(left,top+15,base-18,300);
   }
   // Large balloons first and smaller accents on top.
   points.sort((a,b)=>b.r-a.r);
   for(const b of points){
    const color=palette[b.i%palette.length],rx=b.r,ry=rx*1.12;
    if(stamp(metallic.has(color.toLowerCase())?'balloon-chrome':'balloon',color,b.x,b.y,rx*2.15,ry*2.33,(seed(b.i,4)-.5)*.62))continue;
    ctx.save();ctx.translate(b.x,b.y);ctx.rotate((seed(b.i,4)-.5)*.58);
    ctx.shadowColor='#00000026';ctx.shadowBlur=5;ctx.shadowOffsetY=3;
    const g=ctx.createRadialGradient(-rx*.34,-ry*.42,1,0,0,rx*1.2);
    g.addColorStop(0,mix(color,255,.84));g.addColorStop(.25,mix(color,255,.36));g.addColorStop(.61,color);g.addColorStop(1,mix(color,0,.34));
    ellipse(0,0,rx,ry,g,mix(color,0,.15));ctx.shadowColor='transparent';
    ctx.fillStyle='rgba(255,255,255,.5)';ctx.beginPath();ctx.ellipse(-rx*.28,-ry*.43,rx*.22,ry*.12,-.4,0,Math.PI*2);ctx.fill();
    ctx.fillStyle=mix(color,0,.23);ctx.beginPath();ctx.moveTo(-2,ry-1);ctx.lineTo(-5,ry+5);ctx.lineTo(5,ry+5);ctx.lineTo(2,ry-1);ctx.fill();ctx.restore();
   }
  }
  // Floral and ornamental accents are drawn on top of the arrangement.
  const accentLeft=Math.max(57,x-20),accentRight=Math.min(W-57,x+w+20),accentTop=Math.max(50,y+5);
  function accentPositions(place){
   if(place==='top')return [[accentLeft+5,accentTop+12],[accentRight-5,accentTop+12]];
   if(place==='left')return [[accentLeft,base-30],[accentLeft+7,accentTop+60]];
   if(place==='right')return [[accentRight,base-30],[accentRight-7,accentTop+60]];
   return [[accentLeft,base-28],[accentRight,base-28]];
  }
  function leaf(xx,yy,len,angle,color){
   if(stamp(color==='#456747'?'greenery':'leaves',color==='#456747'?'natural':color,xx+Math.sin(angle)*len*.4,yy-Math.cos(angle)*len*.4,len*.85,len*1.28,angle,false))return;
   ctx.save();ctx.translate(xx,yy);ctx.rotate(angle);
   const g=ctx.createLinearGradient(0,-len,0,0);g.addColorStop(0,mix(color,255,.18));g.addColorStop(.5,color);g.addColorStop(1,mix(color,0,.24));
   path(c=>{c.moveTo(0,0);c.bezierCurveTo(-len*.4,-len*.28,-len*.27,-len*.75,0,-len);c.bezierCurveTo(len*.3,-len*.7,len*.43,-len*.22,0,0)},g,mix(color,0,.18));
   ctx.beginPath();ctx.moveTo(0,-len*.88);ctx.lineTo(0,-3);ctx.strokeStyle=mix(color,255,.32);ctx.lineWidth=1;ctx.stroke();ctx.restore();
  }
  function bloom(xx,yy,r,color,style){
   if(stamp(style,style==='greenery'&&color==='#456747'?'natural':color,xx,yy,r*(style==='greenery'||style==='pampas'?3:2.6),r*(style==='greenery'||style==='pampas'?4.2:2.6),(xx%7-3)*.07))return;
   if(style==='greenery'){for(let j=0;j<7;j++)leaf(xx,yy,r*2,(j-3)*.45,color);return}
   if(style==='pampas'){for(let j=0;j<6;j++){ctx.save();ctx.translate(xx,yy);ctx.rotate((j-2.5)*.23);ctx.strokeStyle=mix(color,0,.25);ctx.beginPath();ctx.moveTo(0,8);ctx.lineTo(0,-r*2.8);ctx.stroke();for(let k=0;k<12;k++)ellipse((k%2?1:-1)*(3+k*.25),-r*2.7+k*1.7,4,7,mix(color,255,k/20),null);ctx.restore()}return}
   if(style==='tulip'){ctx.save();ctx.translate(xx,yy);path(t=>{t.moveTo(-r*.8,-r*.8);t.quadraticCurveTo(-r,r*.9,0,r*.8);t.quadraticCurveTo(r,r*.8,r*.8,-r*.8);t.lineTo(0,-r*.2);t.closePath()},gradient(-r,r*2,color));ctx.restore();return}
   ctx.save();ctx.translate(xx,yy);
   const count=style==='hydrangea'?11:(style==='daisy'||style==='sunflower')?12:style==='orchid'?5:style==='peony'?10:8;
   const rings=style==='rose'||style==='peony'?3:1;
   ctx.shadowColor='#00000030';ctx.shadowBlur=2;ctx.shadowOffsetY=1;
   for(let k=0;k<rings;k++)for(let j=0;j<count;j++){
    const a=j*Math.PI*2/count+k*.22,len=r*(1-k*.23),cx=Math.cos(a)*len*.56,cy=Math.sin(a)*len*.56;
    ctx.save();ctx.translate(cx,cy);ctx.rotate(a+Math.PI/2);
    const g=ctx.createRadialGradient(-len*.15,-len*.16,0,0,0,len*.68);g.addColorStop(0,mix(color,255,.34));g.addColorStop(.7,color);g.addColorStop(1,mix(color,0,.2));
    ellipse(0,0,len*((style==='daisy'||style==='sunflower')?.22:.42),len*(style==='orchid'?.67:.51),g,mix(color,0,.09));ctx.restore();
   }
   ctx.shadowColor='transparent';ellipse(0,0,r*.22,r*.22,(style==='daisy'||style==='sunflower')?'#8a5723':mix(color,0,.26),null);
   ctx.restore();
  }
  if(design?.flowerStyle&&design.flowerStyle!=='none'){
   const f=design.flowerHex||'#FFFFFF';
   for(const [xx,yy] of accentPositions(design.flowerPlace)){
    for(let j=0;j<7;j++)leaf(xx+(j%2?12:-12),yy+8,34+(j%3)*9,(j-3)*.43,'#456747');
    const flowers=[[-25,3,12],[0,-20,17],[22,0,13],[-15,-15,14],[9,9,15],[28,-17,11],[-1,-2,16]];
    for(const [dx,dy,r] of flowers)bloom(xx+dx,yy+dy,r,f,design.flowerStyle);
   }
  }
  if(design?.ornamentStyle&&design.ornamentStyle!=='none'){
   const c=design.ornamentHex||'#CE9D28',style=design.ornamentStyle;
   for(const [xx,yy] of accentPositions(design.ornamentPlace)){
    const cy=design.ornamentPlace==='top'?yy-12:yy-37;
    if(photoReady&&spriteCells[style]){
     if(style==='leaves'||style==='feathers'){for(let j=0;j<3;j++)stamp(style,c,xx+(j-1)*13,cy+4,42,74,(j-1)*.62)}
     else if(style==='lights'){stamp(style,c,xx,cy+10,95,75,0,false)}
     else{for(let j=0;j<(style==='bow'?1:2);j++)stamp(style,c,xx+(style==='bow'?0:j*36-18),cy+j*17,style==='bow'?78:45,style==='ribbon'?83:51,(j-.5)*.22)}
     continue;
    }
    if(style==='leaves'){for(let j=0;j<5;j++)leaf(xx,cy+12,43+(j%3)*9,(j-2)*.64,c)}
    else if(style==='butterfly'){
     for(let j=0;j<2;j++){ctx.save();ctx.translate(xx+(j?22:-13),cy+j*21);ctx.rotate(j?.25:-.22);
      const g=gradient(-20,40,c);for(const sign of [-1,1]){path(t=>{t.moveTo(0,0);t.bezierCurveTo(sign*28,-32,sign*40,6,0,5);t.bezierCurveTo(sign*28,22,sign*15,31,0,6);t.closePath()},g,mix(c,0,.3))}ellipse(0,2,2.5,12,mix(c,0,.5));ctx.restore()}
    }else if(style==='star'){
     for(let j=0;j<3;j++){const cx=xx+(j-1)*21,cy2=cy+(j%2)*22,r=15+j*2;path(t=>{for(let k=0;k<10;k++){const a=k*Math.PI/5-Math.PI/2,rr=k%2?r*.43:r,px=cx+Math.cos(a)*rr,py=cy2+Math.sin(a)*rr;k?t.lineTo(px,py):t.moveTo(px,py)}t.closePath()},gradient(cx-r,r*2,c),mix(c,0,.3))}
    }else if(style==='bauble'){
     for(let j=0;j<3;j++){const cx=xx+(j-1)*24,cy2=cy+j*14;ctx.beginPath();ctx.moveTo(cx,cy2-35);ctx.lineTo(cx,cy2-10);ctx.strokeStyle=mix(c,0,.35);ctx.lineWidth=1;ctx.stroke();const g=ctx.createRadialGradient(cx-5,cy2-6,1,cx,cy2,13);g.addColorStop(0,mix(c,255,.76));g.addColorStop(1,mix(c,0,.25));ellipse(cx,cy2,12,13,g,mix(c,0,.3))}
    }else if(style==='lights'){
     ctx.beginPath();ctx.moveTo(xx-34,cy-12);ctx.quadraticCurveTo(xx,cy+36,xx+34,cy-12);ctx.strokeStyle='#55574e';ctx.lineWidth=1;ctx.stroke();
     for(let j=0;j<8;j++){const t=j/7,px=xx-34+t*68,py=cy-12+96*t*(1-t);ctx.save();ctx.shadowColor=c;ctx.shadowBlur=11;ellipse(px,py,3.2,5,mix(c,255,.58),null);ctx.restore()}
    }else if(style==='feathers'){
     for(let j=0;j<5;j++){const a=(j-2)*.33;ctx.save();ctx.translate(xx,cy+12);ctx.rotate(a);for(let k=0;k<14;k++){const yy=-k*3;ellipse(-5,yy,7,3,mix(c,255,.15),null);ellipse(5,yy,7,3,c,null)}ctx.restore()}
    }else if(style==='ribbon'){
     for(let j=0;j<3;j++){const px=xx+(j-1)*13;ctx.beginPath();ctx.moveTo(px,cy-14);ctx.bezierCurveTo(px+21,cy+9,px-19,cy+23,px+5,cy+55);ctx.lineWidth=7;ctx.strokeStyle=gradient(px-8,16,c);ctx.stroke()}
    }else if(style==='lantern'){
     for(let j=0;j<2;j++){const cx=xx+(j?16:-16),ry=cy+j*14;ctx.strokeStyle=mix(c,0,.4);ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(cx,ry-31);ctx.lineTo(cx,ry-15);ctx.stroke();ellipse(cx,ry,13,16,gradient(cx-13,26,c),mix(c,0,.3));rect(cx-5,ry-19,10,4,mix(c,0,.25));rect(cx-5,ry+15,10,4,mix(c,0,.25))}
    }else if(style==='bow'){
     ctx.save();ctx.translate(xx,cy);for(const sign of [-1,1]){path(t=>{t.moveTo(0,0);t.bezierCurveTo(sign*40,-26,sign*43,15,0,5);t.closePath()},gradient(-35,70,c));path(t=>{t.moveTo(sign*3,5);t.lineTo(sign*23,36);t.lineTo(sign*12,29);t.lineTo(sign*5,39);t.closePath()},c)}ellipse(0,3,7,9,mix(c,0,.15));ctx.restore()
    }
   }
  }
  // Dimension rulers communicate actual width and height where published.
  ctx.strokeStyle='#65756d';ctx.fillStyle='#45564f';ctx.lineWidth=1.4;ctx.font='bold 15px system-ui,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
  function dim(x1,y1,x2,y2,label,vertical=false){ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);if(vertical){ctx.moveTo(x1-5,y1);ctx.lineTo(x1+5,y1);ctx.moveTo(x2-5,y2);ctx.lineTo(x2+5,y2)}else{ctx.moveTo(x1,y1-5);ctx.lineTo(x1,y1+5);ctx.moveTo(x2,y2-5);ctx.lineTo(x2,y2+5)}ctx.stroke();ctx.save();ctx.translate((x1+x2)/2,(y1+y2)/2);if(vertical)ctx.rotate(-Math.PI/2);ctx.fillStyle='#45564f';ctx.fillText(label,0,vertical?-13:15);ctx.restore()}
  const widthLabel=id==='BP04'?'12 ft W':id==='FP'?d[0]+' in Ø':id==='TB'?d[0]+' in panel fit':d[0]+' in W';
  if(id!=='WS01')dim(x,base+36,x+w,base+36,widthLabel);
  if(id!=='TB'&&!design)dim(x-30,y,x-30,base,id==='BP04'?'Approx. 8 ft H':d[1]+' in H',true);
  canvas.setAttribute('aria-label',p.name+' in '+colour[1]+', '+p.size+'. Illustrative size and colour preview.'+(design?' Photorealistic decoration composite; visual inspiration only.':''));
 }
 window.drawProductPreview=draw;
})();


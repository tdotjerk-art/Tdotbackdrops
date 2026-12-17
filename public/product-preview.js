'use strict';
/* Scale-aware, browser-rendered finish previews. These are design illustrations, not photographs. */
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
 function draw(canvas,p,colour,design=null){
  if(!canvas||!p||!colour)return;
  const ctx=canvas.getContext('2d');if(!ctx)return;
  const W=720,H=540;canvas.width=W;canvas.height=H;
  const id=family(p.id),d=dimensions[p.id]||[36,60,3],max=maxSizes[id]||[36,60],base=430;
  const scale=Math.min(420/max[0],335/max[1]),w=d[0]*scale,h=d[1]*scale,x=(W-w)/2,y=base-h;
  const finish=colour[2],dark=mix(finish,0,.27),line=mix(finish,0,.42),light=mix(finish,255,.28);
  const bg=ctx.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#f8f5ee');bg.addColorStop(.78,'#f1e9dc');bg.addColorStop(1,'#e8dfd0');ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
  // Optional fabric is shown as room draping, not as a change to the product finish.
  if(design?.fabricHex){
   const f=design.fabricHex;
   ctx.fillStyle=mix(f,0,.16);ctx.fillRect(0,0,W,base);
   for(let i=0;i<30;i++){
    const xx=i*W/30,ww=W/30+1,g=ctx.createLinearGradient(xx,0,xx+ww,0);
    g.addColorStop(0,mix(f,0,.29));g.addColorStop(.23,mix(f,255,.25));g.addColorStop(.51,f);g.addColorStop(.83,mix(f,0,.32));g.addColorStop(1,mix(f,0,.11));
    ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(xx,0);ctx.bezierCurveTo(xx+4,base*.35,xx-6,base*.75,xx-2,base);ctx.lineTo(xx+ww,base);ctx.bezierCurveTo(xx+ww-3,base*.66,xx+ww+2,base*.28,xx+ww,0);ctx.closePath();ctx.fill();
   }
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
    ctx.save();ctx.translate(b.x,b.y);ctx.rotate((seed(b.i,4)-.5)*.58);
    ctx.shadowColor='#00000026';ctx.shadowBlur=5;ctx.shadowOffsetY=3;
    const g=ctx.createRadialGradient(-rx*.34,-ry*.42,1,0,0,rx*1.2);
    g.addColorStop(0,mix(color,255,.84));g.addColorStop(.25,mix(color,255,.36));g.addColorStop(.61,color);g.addColorStop(1,mix(color,0,.34));
    ellipse(0,0,rx,ry,g,mix(color,0,.15));ctx.shadowColor='transparent';
    ctx.fillStyle='rgba(255,255,255,.5)';ctx.beginPath();ctx.ellipse(-rx*.28,-ry*.43,rx*.22,ry*.12,-.4,0,Math.PI*2);ctx.fill();
    ctx.fillStyle=mix(color,0,.23);ctx.beginPath();ctx.moveTo(-2,ry-1);ctx.lineTo(-5,ry+5);ctx.lineTo(5,ry+5);ctx.lineTo(2,ry-1);ctx.fill();ctx.restore();
   }
  }
  // Dimension rulers communicate actual width and height where published.
  ctx.strokeStyle='#65756d';ctx.fillStyle='#45564f';ctx.lineWidth=1.4;ctx.font='bold 15px system-ui,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
  function dim(x1,y1,x2,y2,label,vertical=false){ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);if(vertical){ctx.moveTo(x1-5,y1);ctx.lineTo(x1+5,y1);ctx.moveTo(x2-5,y2);ctx.lineTo(x2+5,y2)}else{ctx.moveTo(x1,y1-5);ctx.lineTo(x1,y1+5);ctx.moveTo(x2,y2-5);ctx.lineTo(x2,y2+5)}ctx.stroke();ctx.save();ctx.translate((x1+x2)/2,(y1+y2)/2);if(vertical)ctx.rotate(-Math.PI/2);ctx.fillStyle='#45564f';ctx.fillText(label,0,vertical?-13:15);ctx.restore()}
  const widthLabel=id==='BP04'?'12 ft W':id==='FP'?d[0]+' in Ø':id==='TB'?d[0]+' in panel fit':d[0]+' in W';
  if(id!=='WS01')dim(x,base+36,x+w,base+36,widthLabel);
  if(id!=='TB'&&!design?.balloonHexes?.length)dim(x-30,y,x-30,base,id==='BP04'?'Approx. 8 ft H':d[1]+' in H',true);
  canvas.setAttribute('aria-label',p.name+' in '+colour[1]+', '+p.size+'. Illustrative size and colour preview.'+(design?' Fabric and balloon styling concept.':''));
 }
 window.drawProductPreview=draw;
})();


const fs=require('fs'),{createCanvas:C,loadImage,Path2D:P}=require('@napi-rs/canvas'),psd=require('ag-psd');
psd.initializeCanvas(C)
const save=(c,f)=>fs.writeFileSync(f,c.toBuffer('image/png')), layers=[], atlas=C(4096,4096),ac=atlas.getContext('2d'), composite=C(2048,3400),cc=composite.getContext('2d')
const out='../GPT-Dragon',src='../Source';for(let p of [out,src,'layers'])fs.mkdirSync(p,{recursive:true})
let ax=8,ay=8,row=0
function add(id,role,c,x,y,w,h,nx,ny,hide=false){
 if(ax+c.width+8>4096){ax=8;ay+=row+16;row=0}if(ay+c.height>4096)throw Error('overflow')
 ac.drawImage(c,ax,ay);save(c,'layers/'+id+'.png')
 layers.push({id,role,x,y,w,h,nx,ny,ax,ay,tw:c.width,th:c.height,hide})
 ax+=c.width+16;row=Math.max(row,c.height)
 let t=C(Math.round(2*w),Math.round(2*h)),g=t.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(c,0,0,t.width,t.height)
 if(!hide)cc.drawImage(t,Math.round(2*x),Math.round(2*y))
 children.push({name:id,canvas:t,left:Math.round(2*x),top:Math.round(2*y),hidden:hide})
}
const children=[]
function piece(im,x,y,w,h,path,flip=false){
 let c=C(w,h),g=c.getContext('2d');if(flip){g.translate(w,0);g.scale(-1,1)}
 g.translate(-x,-y);if(path)g.clip(new P(path));g.drawImage(im,0,0);return c
}
function shape(g,path,color){g.fillStyle=color;g.fill(new P(path))}
;(async()=>{
const [a,head]=await Promise.all(['sheet.png','head.png'].map(x=>loadImage(x)))
add('Tail','accessory',piece(a,600,590,340,288,'M600 590H903L940 650V878H600Z'),370,659,562,860,13,19)
for(let side of ['R','L']){
 const flip=side=='R'
 add('Wing'+side,'accessory',piece(a,554,371,450,253,'M554 371H1004V624H944L900 584H554Z',flip),flip?75:580,423,369,405,12,13)
}
const hair=await loadImage('hair-v2.png');add('BackHair','hair_back',piece(hair,0,0,1020,1254),245,78,534,625,22,27)
const gown=await loadImage("gown-v2.png")
let neck=C(320,384),ng=neck.getContext('2d')
let color=ng.createLinearGradient(0,100,0,337);color.addColorStop(0,'#c98692');color.addColorStop(.68,'#f5cecb');color.addColorStop(1,'#ffe3d9')
shape(ng,'M45 0H275C257 157 255 222 278 300L160 380L42 300C65 222 63 157 45 0Z','#774955')
shape(ng,'M50 0H270C252 157 250 222 273 300L160 380L47 300C70 222 68 157 50 0Z',color)
add('Neck','neck',neck,472,257,80,96,9,12)
let shadow=C(320,384),sg=shadow.getContext('2d')
let tone=sg.createLinearGradient(0,110,0,260);tone.addColorStop(0,'#692e50ad');tone.addColorStop(.73,'#a0566a65');tone.addColorStop(1,'#c16e8100')
shape(sg,'M62 76H258L257 177Q207 207 160 222Q110 204 63 177Z',tone)
add('JawShade','neck',shadow,472,257,80,96,14,14)
let body=piece(gown,0,0,793,1983,'M0 0H354L358 34C381 45 391 45 396 74C402 45 412 45 435 34L439 0H793V1983H0Z')
add('Dress','torso',body,238,282,548,1370,32,60)
for(let side of ['R','L']){
 let right=side=='L',lock=piece(hair,1050,80,196,1135,null,!right)
 add('Lock'+side,'hair_side',lock,right?546:420,216,58,220,7,21)
}
let s=.252,X=512-628*s,Y=300-1063*s
function face(id,role,c,x=0,y=0,n=10,m=6,hide=false){add(id,role,c,X+s*x,Y+s*y,c.width*s,c.height*s,n,m,hide)}
let base=piece(head,0,0,1254,1254),g=base.getContext('2d')
// The registered repair has the same bounds as the close-up at (196,613).
const skin=await loadImage('skin.png')
const patch=C(860,345),pc=patch.getContext('2d')
pc.imageSmoothingQuality='high'
pc.drawImage(skin,0,0,860,345)
const mask=C(860,345),mc=mask.getContext('2d')
mc.filter='blur(10px)';mc.fillStyle='#fff'
mc.fillRect(126,85,290,175);mc.fillRect(449,85,290,175)
pc.globalCompositeOperation='destination-in';pc.drawImage(mask,0,0)
g.drawImage(patch,196,613)

shape(g,'M596 950H656V970H596Z','#fff0ee')
face('Head','face_base',base,0,0,32,34)
for(let side of ['R','L']){
 let flip=side=='L',x=flip?676:339,box='M351 757Q417 754 433 731Q516 729 552 763L578 799L544 830L441 830L406 795L392 776Z'
 let e=piece(head,x,727,241,108,flip?'M905 757Q839 754 823 731Q740 729 704 763L678 799L712 830L815 830L850 795L864 776Z':box)
 let ec=e.getContext("2d");ec.resetTransform();ec.globalCompositeOperation="destination-in";let fa=ec.createLinearGradient(0,0,0,108);for(let [k,v] of [[0,0],[.14,1],[.84,1],[.98,0]])fa.addColorStop(k,"rgba(0,0,0,"+v+")");ec.fillStyle=fa;ec.fillRect(0,0,241,108);face('Eye'+side,'eye_'+side.toLowerCase(),e,x,727,18,10)
 let lid=C(241,108),l=lid.getContext('2d');if(flip){l.translate(241,0);l.scale(-1,1)}
 shape(l,'M20 45Q49 53 69 49Q125 88 223 59Q145 98 69 63L47 67L58 60L33 58L48 55Z','#482b40')
 face('Lid'+side,'eye_closed_'+side.toLowerCase(),lid,x,727,9,3,true)
}
let mouth=C(140,90),mg=mouth.getContext('2d')
shape(mg,'M15 28Q70 15 125 28Q74 99 15 28Z','#813d51');shape(mg,'M38 48Q71 33 102 48Q70 72 38 48Z','#e88a97');shape(mg,'M24 28Q70 20 116 28Q68 39 24 28Z','#fffafa')
face('Voice','mouth_cavity',mouth,558,934,10,6,true)
let lips=C(140,60);shape(lips.getContext('2d'),'M26 32Q68 21 114 32Q69 28 26 32Z','#903f54')
face('Lips','mouth',lips,558,929,12,3)
let blush=C(600,130),bl=blush.getContext('2d')
for(let cx of [107,493]){let grad=bl.createRadialGradient(cx,65,0,cx,65,65);grad.addColorStop(0,'#f8718299');grad.addColorStop(1,'#f8718200');bl.fillStyle=grad;bl.fillRect(cx-65,0,130,130)}
face('Blush','blush',blush,328,799,12,4,true)
// The strands come from the same patch as the lids. Their tips pass over the lashes.
function fringe(side,path,x){
 const c=C(255,157),ctx=c.getContext('2d')
 ctx.save();ctx.translate(-x,-82);ctx.clip(new P(path));ctx.drawImage(patch,0,0);ctx.restore()
 let alpha=ctx.createLinearGradient(0,0,0,150)
 for(let [k,a] of [[0,0],[.16,.99],[.31,.95],[.44,.64],[.6,.44],[.7,.49],[.87,.94],[1,0]])alpha.addColorStop(k,'rgba(255,255,255,'+a+')')
 ctx.globalCompositeOperation='destination-in';ctx.fillStyle=alpha;ctx.fillRect(0,0,255,157)
 face('Fringe'+side,'hair_front',c,196+x,695,17,9)
}
fringe('R','M149 82H251Q242 118 206 150Q211 189 236 214Q213 201 197 169L182 135L149 132Z M257 82H293Q274 132 295 159Q268 142 257 82Z M302 82H311Q320 136 345 160Q317 140 302 82Z M345 82H371L410 191L405 205Q368 176 345 82Z',157)
fringe('L','M598 82H614Q620 119 646 143Q612 120 598 82Z M562 82H592Q580 145 556 165Q577 143 562 82Z M493 82H509Q500 145 469 186L460 178Q485 140 493 82Z M616 82H712L681 135L663 170Q651 201 617 228Q654 192 658 145Q630 120 616 82Z',453)

save(atlas,out+'/texture.png');save(composite,src+'/GPT.png')
fs.writeFileSync('parts.json',JSON.stringify(layers,null,2))
let thumb=C(640,1062);thumb.getContext('2d').drawImage(composite,0,0,640,1062);save(thumb,'layout.png')
let file=psd.writePsdBuffer({width:2048,height:3400,canvas:composite,children});fs.writeFileSync(src+'/GPT.psd',file);console.log(psd.readPsd(file,{skipLayerImageData:true,skipCompositeImageData:true}).children.length)
})()










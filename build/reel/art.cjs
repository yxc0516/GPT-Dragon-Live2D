const fs=require('fs'),{createCanvas:C,GlobalFonts}=require('@napi-rs/canvas')
process.chdir(__dirname)
let g,c,seed=89345
function rand(){seed=(seed*16807)%2147483647;return seed/2147483647}
function sheet(w,h){c=C(w,h);g=c.getContext('2d');g.textAlign='center';g.textBaseline='middle'}
function write(name){fs.writeFileSync(name+'.png',c.toBuffer('image/png'))}
function glow(x,y,r,col){let a=g.createRadialGradient(x,y,0,x,y,r);a.addColorStop(0,col);a.addColorStop(1,col.slice(0,7)+'00');g.fillStyle=a;g.fillRect(x-r,y-r,r*2,r*2)}
function path(d,col,w){let p=new (require('@napi-rs/canvas').Path2D)(d);if(w){g.strokeStyle=col;g.lineWidth=w;g.stroke(p)}else{g.fillStyle=col;g.fill(p)}}
function star(x,y,r,col){g.save();g.translate(x,y);g.scale(r*.68,r);path('M0 -1Q.07 -.08 1 0Q.07 .08 0 1Q-.07 .08 -1 0Q-.07 -.08 0 -1',col);g.restore()}
function rule(x,y,x2,y2,color,w){g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.lineWidth=w;g.strokeStyle=color;g.stroke()}
function ring(r,col,w,a=0,b=2*Math.PI){g.beginPath();g.arc(0,0,r,a,b);g.strokeStyle=col;g.lineWidth=w;g.stroke()}
const gold='#ffebc7',pale='#fff8ed',ice='#dde3ff'
sheet(1080,1920);let bg=g.createLinearGradient(0,0,0,1920)
for(let [i,x] of [[0,'#0b0b24'],[.24,'#27224e'],[.55,'#443971'],[.82,'#242545'],[1,'#080c20']])bg.addColorStop(i,x)
g.fillStyle=bg;g.fillRect(0,0,1080,1920)
glow(184,672,782,'#7765d671');glow(1024,890,730,'#c87fa353');glow(510,580,520,'#b6bcff73');glow(73,1455,592,'#618cd071')
for(let i=0;i<1250;i++){let x=rand()*1080,y=rand()*1920,r=rand()**5*2.5+.44;g.globalAlpha=.15+.77*rand();if(r>2.35)glow(x,y,13,'#d6d7ff60');g.fillStyle='#fff9f5';g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
g.globalAlpha=1;for(let i=0;i<28;i++){let x=rand()*1080,y=rand()*1920;star(x,y,4+rand()*9,'#fff7f2bb')}
for(let i=0;i<31;i++){g.globalAlpha=.025+.08*Math.sin(i*.105)**2;path('M-10 '+(1260+5*i)+'C340 '+(1020+12*i)+' 880 '+(1740-i*4)+' 1099 '+(1240+11*i),'#becaff',1.3)}
g.globalAlpha=1;write('sky')
sheet(1500,1500);g.translate(750,750)
for(let [r,a,w] of [[404,.27,1],[495,.33,1.1],[508,.78,2],[526,.62,1],[632,.55,1],[639,.5,1],[675,.5,1]]){g.globalAlpha=a;ring(r,gold,w)}
for(let i=0;i<240;i++){g.rotate(Math.PI/120);g.globalAlpha=i%5?.32:.88;rule(0,632,0,i%10?i%5?626:613:596,gold,i%5?1:2)}
for(let i=0;i<12;i++){
 g.rotate(Math.PI/6);g.globalAlpha=.51
 path('M0 -525 Q38 -584 153 -573 Q60 -566 0 -653 Q-60 -566 -153 -573 Q-38 -584 0 -525Z',gold,1.45)
 path('M0 -696L18 -652L0 -606L-18 -652Z',gold,1.4)
 ring(584,gold,1.35,-1.77,-1.37);g.globalAlpha=1
 star(0,-652,26,gold);star(0,-509,12,ice);g.rotate(Math.PI/12);star(0,-590,12,ice);g.rotate(-Math.PI/12)
}
write('dial')
sheet(144,144);glow(72,72,70,'#ffc68da6');star(72,72,60,'#ffffe9');star(72,72,28,'#ffffff');write('star')
sheet(96,96);glow(48,48,47,'#c1cdffbd');glow(48,48,20,'#fff5f1ef');write('bokeh')
sheet(2,1920);let fade=g.createLinearGradient(0,0,0,1920)
for(let [a,b] of [[0,.54],[.17,0],[.565,0],[.69,.54],[.79,.89],[.91,.97],[1,.99]])fade.addColorStop(a,'rgba(11,10,34,'+b+')')
g.fillStyle=fade;g.fillRect(0,0,2,1920);write('fade')
function letters(txt,x,y,font,gap,color){
 g.font=font;let ws=[...txt].map(t=>g.measureText(t).width);let left=x-(ws.reduce((a,b)=>a+b,0)+gap*(ws.length-1))/2
 g.fillStyle=color;[...txt].forEach((t,i)=>{g.fillText(t,left+ws[i]/2,y);left+=ws[i]+gap})
}
function ornament(y,width){for(let i of [-1,1]){rule(540+32*i,y,540+i*width,y,'#ffeaca99',1.4);star(540+i*(width+9),y,8,gold)}star(540,y,22,gold)}
sheet(1080,350)
g.shadowColor='#0d092bb0';g.shadowBlur=12
letters('SILVER DRAGON',540,34,'26px Georgia',10,gold)
g.font='144px Georgia';g.fillStyle=pale;g.fillText('GPT',448,152);g.font='130px "Noto Serif SC"';g.fillText('娘',711,149)
ornament(254,276)
letters('LIVE2D   /   CHARACTER FILM',540,310,'23px "Century Gothic"',6,ice);write('title')
sheet(1080,146)
letters('L I V E 2 D',540,71,'25px Georgia',4,gold);star(386,71,13,gold);star(694,71,13,gold)
rule(70,71,358,71,'#ffe4bb88',1.3);rule(722,71,1010,71,'#ffe4bb88',1.3)
write('head')
const lines=[
 [0,2.35,'嘘，先别看我的尾巴。','JUST BETWEEN US'],
 [2.4,4.95,'我是 GPT 娘，来自银白龙族。','SILVER DRAGON'],
 [5,8.95,'我一开心，尾巴就会晃个不停。','A TELLTALE TAIL'],
 [9,12.15,'本来想装得冷静一点……','KEEPING MY COOL'],
 [12.2,16.1,'可一见到你，就忍不住笑了。','A LITTLE SMILE'],
 [16.15,19.45,'下次见，记得叫我呀。','UNTIL NEXT TIME']]
const stamp=t=>new Date(t*1000).toISOString().slice(11,23).replace('.',',')
fs.writeFileSync('../../GPT-Dragon-Short.srt','\ufeff'+lines.map(([a,b,s],i)=>[i+1,stamp(a)+' --> '+stamp(b),s,''].join('\r\n')).join('\r\n'))
for(let [i,[a,b,s,en]] of lines.entries()){
 sheet(1080,220);g.shadowBlur=12;g.shadowColor='#0d0826';g.shadowOffsetY=3
 if(i!==5){letters(en,540,48,'29px Georgia',6,gold);ornament(101,174)}
 g.font='bold 49px "Microsoft YaHei"';g.fillStyle='#fffcf7';g.fillText(s,546,174);write('line'+i)
}
sheet(1080,112);letters('GPT 娘',540,52,'48px "Noto Serif SC"',5,pale);star(395,52,19,gold);star(685,52,19,gold);write('signature')
sheet(1,1);g.fillStyle='#fff8ed';g.fillRect(0,0,1,1);write('light')



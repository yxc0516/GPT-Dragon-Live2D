import sys,json,math,itertools,pathlib
sys.path.insert(0,'image2live2d-main/src')
from image2live2d.irr.schema import Rig,Meta,Part,Texture,Mesh,Parameter,Keyform
from image2live2d.backends.live2d.moc3_emit import EmitPart,EmitParam,EmitMesh,build_moc3,default_canvas
from image2live2d.backends.live2d.moc3_binary import write_moc3,read_moc3
from image2live2d.backends.live2d.cmo3.export import rig_to_cmo3
from image2live2d.backends.live2d.cmo3.caff import unpack_caff
from pathlib import Path
P=Path('../GPT-Dragon');S=Path('../Source')
def save(f,d): (P/f).write_text(json.dumps(d,indent=1,ensure_ascii=False),encoding='utf8')
data=json.load(open('parts.json'))
pnames={'AngleX':'转头','AngleY':'抬头','AngleZ':'歪头','EyeLOpen':'左眼开闭','EyeROpen':'右眼开闭','EyeBallX':'视线左右','EyeBallY':'视线上下','MouthOpenY':'开口','MouthForm':'嘴角','BodyAngleX':'身体重心','Breath':'呼吸','HairBack':'发梢','Wing':'展翼','Tail':'摆尾','Sleeve':'袖摆','Cheek':'脸红'}
pnames.update(MouthPucker='圆唇',BrowLY='左眉',BrowRY='右眉')
head=next(d for d in data if d['id']=='Head')
for side in 'LR':
 i=next(i for i,d in enumerate(data) if d['id']=='Lid'+side)
 data[i].update(nx=24,ny=5)
 # Resample the corresponding clean skin from the existing face atlas.
 eye=data[i-1]
 data.insert(data.index(head),dict(eye,id='Cover'+side,nx=30,ny=4,ax=head['ax']+(339 if side=='R' else 676),ay=head['ay']+727))
params=[];rig=Rig(meta=Meta(name='GPT Dragon'));meshes=[];parts=[]
for name in pnames:
 a=30 if name.startswith('Angle') else 10 if name=='BodyAngleX' else 1
 lo=0 if name in ['EyeLOpen','EyeROpen','Breath','MouthOpenY','Cheek','MouthPucker'] else -a
 default=int(name.endswith('Open'))
 keys=[lo,0,a] if lo else [0,1]
 if name.endswith('Open'):keys=[0,.19,.76,.94,1]
 if name=='MouthOpenY':keys=[0,.115,.46,1]
 params.append(EmitParam('Param'+name,lo,a,default,keys))
 rig.parameters.append(Parameter(id='Param'+name,min=lo,max=a,default=default,keyforms=[Keyform(value=k) for k in keys]))
clip=lambda v:max(0,min(1,v))
def move(id,x,y,u,v,p,t):
 X=x-512;Y=y-300;dx=dy=0;op=1
 if id in ('Head','EyeR','EyeL','LidR','LidL','Lips','Voice','Blush','CoverL','CoverR','FringeL','FringeR'):
  if p=='AngleX':dx=t*(3+9*clip(1-(X/106)**2)*clip((y-74)/95))-.035*X*abs(t)
  if p=='AngleY':dy=-t*(5+4*clip(1-(X/100)**2))
  if p=='AngleZ':dx=-Y*.128*t;dy=X*.128*t
  if id=='Head' and p=='HairBack':dx=4*t*clip((abs(X)-40)/30)*clip((y-225)/79)
  if id in ('Head','FringeL','FringeR'):
   if id=='Head' and p=='MouthOpenY':dy=3.0*t*clip((y-266)/34)*clip(1-(X/41)**2)
   if p in ('BrowLY','BrowRY'):
    cx=31 if p=='BrowLY' else -31
    dy=-3.7*t*math.exp(-((X-cx)/19)**2-((y-205)/8)**2)
  if id.startswith(('Eye','Lid','Cover')):
   px=(u if id[-1]=='R' else 1-u)*241
   q=clip((px-54)/170)
   arc=4*q*(1-q)
   if p=='Eye'+id[-1]+'Open':
    # Neutral eye remains fully drawn while the lid travels across it.
    shut=1-t
    edge=43+17*q+23*arc
    line=edge-t*(10+42*arc)
    if id.startswith('Cover'):
     dy=(line-2)*clip(shut/.21)*(1-v)*.252;op=1
    elif id.startswith('Lid'):
     rest=55+5*q+16*arc
     dy=(line-rest)*.252;op=clip(shut/.24)
    else:op=clip(t/.19)
   if id.startswith('Eye'):
    f=clip(1-((px-158)/72)**2)*clip(1-((v-.53)/.34)**2)
    if p=='EyeBallX':dx=2.15*t*f
    if p=='EyeBallY':dy=-1.18*t*f
    if p=='Cheek':dy=-2.15*t*arc*clip((v-.43)/.38)
   if p=='Cheek' and id.startswith(('Lid','Cover')):
    dy=-t*(.75+1.7*arc)*(1-v if id.startswith('Cover') else 1)
  if id in ('Lips','Voice'):
   lip=id=='Lips'
   r=min(1,abs(X)/(11.1 if lip else 13.8))
   a=1-r*r
   if p=='MouthOpenY':
    if lip:
     dy=-.72*t*a;dx=X*t*.04;op=1-.52*t
    else:
     # Collapse onto the closed lip curve. Understated tooth band on small vowel openings.
     rest=274.25-1.10*a
     gap=max(0,v*90-28)
     dy=(rest-y)*(1-t)+t*(-.27-1.1*a+.052*gap)
     dx=X*(-.19+.035*t+.12*t*a)
     op=clip(t/.115)
   if p=='MouthForm':dy=t*(.75-4.1*r*r);dx=X*(.27 if lip else .22)*t
   if p=='MouthPucker':dx=-X*(.46 if lip else .37)*t;dy=.5*t*a
  if id=='Blush' and p=='Cheek':op=.49*t;dy=-2.5*t

 elif id=='Neck':
  if p=='AngleX':dx=6*t*(1-v)**2
  if p=='AngleY':dy=-4*t*(1-v)**2
 elif id=='JawShade':
  if p=='AngleX':dx=t*9*(1-(X/40)**2)*clip((350-y)/45)
  if p=='AngleY':dy=-9*t*clip((339-y)/20)
  if p=='AngleZ':dy=.1*t*X
 elif id in ('LockL','LockR'):
  if p=='AngleX':dx=t*8*(1-.65*v)
  if p=='AngleY':dy=-4*t*(1-v)**2
  if p=='AngleZ':dx=-Y*.095*t;dy=.10*t*X
  if p=='HairBack':dx=t*12*v*v
  if p=='Breath':dy=-4*t*v
 elif id=='BackHair':
  if p=='AngleX':dx=6*t*(1-v)
  if p=='AngleZ':dx=-Y*.09*t*(1-v);dy=X*.08*t*(1-v)
  if p=='HairBack':dx=25*t*v*v
 elif id.startswith('Wing'):
  side=1 if id=='WingL' else -1
  q=u if side==1 else 1-u
  if p=='Wing':dx=side*24*q*t;dy=-t*q*(58+26*v)
  if p=='Breath':dy=-t*9
  if p=='BodyAngleX':dx=13*t
 elif id=='Tail':
  if p=='Tail':dx=t*53*v;dy=-t*29*v
  if p=='BodyAngleX':dx=12*t*(1-v)
 elif id=='Dress':
  if p=='Breath':
   q=math.exp(-((y-465)/145)**2);dy=-9*t*q;dx=.024*X*t*q
  if p=='BodyAngleX':dx=t*18*clip((y-374)/170)*clip((1570-y)/730)
  if p=='Sleeve':dx=t*(20*clip((abs(X)-100)/110)*clip((y-499)/350)+10*clip((y-1120)/410))
 return dx,dy,op
for i,d in enumerate(data):
 id=d['id'];nx=d['nx'];ny=d['ny'];n=nx+1
 uv=[(j/nx,k/ny) for k in range(ny+1) for j in range(n)]
 xy=[(d['x']+d['w']*u,d['y']+d['h']*v) for u,v in uv]
 tris=[tri for k in range(ny) for j in range(nx) for a in [k*n+j] for tri in [(a,a+n,a+1),(a+1,a+n,a+n+1)]]
 order=300+i*10;parts.append(EmitPart('Part'+id,order))
 cover=id.startswith('Cover')
 rig.parts.append(Part(id=id,semantic_role=d['role'],texture_id='Tex'+('Head' if cover else id),draw_order=order))
 if not cover:rig.textures.append(Texture(id='Tex'+id,width=d['tw'],height=d['th'],path='layers/'+id+'.png'))
 rig.meshes.append(Mesh(part_id=id,vertices=[((x+338)/1700,y/1700) for x,y in xy],uvs=[((d['ax']-head['ax']+u*241)/1254,(727+v*108)/1254) for u,v in uv] if cover else uv,triangles=tris))
 ids=[];axes=[]
 for j,p in enumerate(params):
  forms=[[move(id,x,y,u,v,p.id[5:],k/p.max) for (x,y),(u,v) in zip(xy,uv)] for k in p.keys]
  if all(f==forms[0] for f in forms):continue
  ids.append(j);axes.append(forms)
  for kf,f in zip(rig.parameters[j].keyforms,forms):
   if any(a or b for a,b,_ in f):kf.mesh_offsets[id]=[(a/1700,b/1700) for a,b,_ in f]
   if f[0][2]!=1:kf.opacity_overrides[id]=f[0][2]
 key=[];op=[]
 for comb in itertools.product(*axes[::-1]):
  lift=0
  if id.startswith(('Lid','Cover')):
   vals={params[j].id:params[j].keys[axes[ii].index(f)] for ii,(j,f) in enumerate(zip(ids,comb[::-1]))}
   lift=vals['ParamCheek']*(1-vals['ParamEye'+id[-1]+'Open'])**2*8.9
  def smile_arc(u,v):
   if not lift:return 0.
   q=clip(((u if id[-1]=='R' else 1-u)*241-54)/170)
   return lift*4*q*(1-q)*(1-v if cover else 1)
  key.append([((x-512+sum(f[k][0] for f in comb))/850,(y-850+sum(f[k][1] for f in comb)-smile_arc(*uv[k]))/850) for k,(x,y) in enumerate(xy)])
  op.append(math.prod(f[0][2] for f in comb))
 tex=[((d['ax']+u*d['tw'])/4096,(d['ay']+v*d['th'])/4096) for u,v in uv]
 meshes.append(EmitMesh('Art'+id,i,0,tex,tris,ids,key,op))
 print(id,len(key),len(xy))
model=build_moc3(default_canvas(1024,1700,850),params,parts,meshes)
am=model.sections['artMeshes']
idx={p['id']:i for i,p in enumerate(data)}
masks=[]
for side in ['L','R']:
 i=idx['Eye'+side]
 am['drawableMaskSourcesBeginIndices'][i]=len(masks)
 am['drawableMaskSourcesCounts'][i]=1
 masks.append(idx['Cover'+side])
model.counts['drawableMasks']=len(masks)
model.sections['drawableMasks']={'artMeshSourcesIndices':masks}
raw=write_moc3(model)
assert read_moc3(raw).counts['parameters']==len(params)
(P/'GPT.moc3').write_bytes(raw)
save('GPT.cdi3.json',dict(Version=3,Parameters=[dict(Id=p.id,GroupId='',Name=pnames[p.id[5:]]) for p in params],ParameterGroups=[],Parts=[dict(Id=p.id,Name=p.id[4:]) for p in parts]))
expressions=[]
for name,vs in [('Smile',dict(Cheek=.74,MouthForm=.88,EyeLOpen=.9,EyeROpen=.9,BrowLY=.2,BrowRY=.2)),('Wink',dict(EyeLOpen=0,EyeROpen=.93,MouthForm=.83,Cheek=.78,BrowRY=.32,BrowLY=-.15)),('Quiet',dict(EyeLOpen=0,EyeROpen=0,MouthForm=.26,Cheek=.12)),('Joy',dict(EyeLOpen=0,EyeROpen=0,MouthForm=1,Cheek=1,MouthOpenY=.4,BrowLY=.3,BrowRY=.3))]:
 f=name+'.exp3.json';expressions.append(dict(Name=name,File=f))
 save(f,dict(Type='Live2D Expression',FadeInTime=.28,FadeOutTime=.35,Parameters=[dict(Id='Param'+k,Value=v,Blend='Overwrite') for k,v in vs.items()]))
curves=[];ns=0
for name,amp,cycles,phase in [('Breath',.5,2,-.25),('AngleX',8,1,0),('AngleY',4,2,0),('AngleZ',5,1,0),('BodyAngleX',3,1,0),('Wing',.46,2,0),('HairBack',.7,2,-.08),('Tail',.57,1,-.1),('Sleeve',.42,2,-.15)]:
 vals=[round((.5 if name=='Breath' else 0)+amp*math.sin(math.tau*(cycles*i/80+phase)),5) for i in range(81)]
 seg=[0,vals[0]]
 for j in range(1,81):seg.extend([0,j/10,vals[j]])
 curves.append(dict(Target='Parameter',Id='Param'+name,Segments=seg));ns+=80
save('Idle.motion3.json',dict(Version=3,Meta=dict(Duration=8,Fps=30,Loop=True,AreBeziersRestricted=True,CurveCount=len(curves),TotalSegmentCount=ns,TotalPointCount=ns+len(curves),UserDataCount=0,TotalUserDataSize=0),Curves=curves,UserData=[]))
save('GPT.model3.json',dict(Version=3,FileReferences=dict(Moc='GPT.moc3',Textures=['texture.png'],DisplayInfo='GPT.cdi3.json',Expressions=expressions,Motions={'Idle':[dict(File='Idle.motion3.json',FadeInTime=.5,FadeOutTime=.5)]}),Groups=[dict(Target='Parameter',Name='EyeBlink',Ids=['ParamEyeLOpen','ParamEyeROpen']),dict(Target='Parameter',Name='LipSync',Ids=['ParamMouthOpenY'])]))
(S/'GPT.rig.json').write_text(rig.model_dump_json(),encoding='utf8')
from image2live2d.backends.live2d.cmo3.caff import pack_caff
from dataclasses import replace
import re,xml.etree.ElementTree as ET
entries=unpack_caff(rig_to_cmo3(rig,'.'))
for j,f in enumerate(entries):
 if f.path!='main.xml':continue
 xml=f.content.decode('utf-8')
 guids=dict(re.findall(r'<CDrawableId xs.n="id" idstr="([^"]+)" /><CDrawableGuid xs.n="guid" xs.ref="([^"]+)"',xml))
 for side in 'LR':
  start=xml.index('<CDrawableId xs.n="id" idstr="Eye'+side+'"')
  xml=xml[:start]+xml[start:].replace('<carray_list xs.n="clipGuidList" count="0" />','<carray_list xs.n="clipGuidList" count="1"><CDrawableGuid xs.ref="'+guids['Cover'+side]+'" /></carray_list>',1)
 assert len(ET.fromstring(xml).findall('.//carray_list[@xs.n="clipGuidList"][@count="1"]'))==2
 entries[j]=replace(f,content=xml.encode('utf-8'))
cmo=pack_caff(entries,key=42)
(S/'GPT.cmo3').write_bytes(cmo)
print('editor',len(cmo),len(unpack_caff(cmo)))



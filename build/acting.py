import math,json
def smooth(v):
 v=max(0.,min(1.,v));return v*v*(3-2*v)
def window(t,a,b,c,d):
 return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))
def interp(t,frames):
 for a,b in zip(frames,frames[1:]):
  if t<=b[0]:
   f=smooth((t-a[0])/(b[0]-a[0]))
   return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
 return frames[-1][1:]
def shut(t):
 return interp(t,[(0,0),(.045,.43),(.087,.99),(.117,1),(.18,.43),(.24,.1),(.31,0)])[0]
def speech(t):
 # aperture, lateral extension, lip rounding. Pauses and complete labial closures.
 return interp(t,[(0,0,0,0),(.12,.28,.24,.01),(.24,.53,.08,.03),(.33,.12,.07,0),(.41,0,0,0),(.53,.41,.01,.63),(.67,.29,0,.84),(.81,.07,.03,.1),(.9,0,0,0),(1.1,0,0,0),(1.2,.25,.38,0),(1.32,.57,.17,0),(1.48,.15,.36,0),(1.62,.03,.12,.14),(1.76,.72,.03,.16),(1.9,.39,0,.7),(2.07,.17,.1,.15),(2.16,0,.05,0),(2.3,0,0,0)])
def pose(x,y,blink,smile,wink,rest,syll,brow=0):
 gap,spread,rounding=syll
 eye=(1-blink)*(1-rest)*(1-.11*smile)
 return dict(AngleX=x*15,AngleY=y*16,AngleZ=x*6-3*wink,EyeBallX=x,EyeBallY=y,
  EyeLOpen=eye*(1-wink),EyeROpen=eye*(1-.03*wink),MouthOpenY=gap,
  MouthForm=min(1,.91*smile+.27*rest+spread*(1-smile)),MouthPucker=rounding,
  Cheek=.82*smile+.1*rest,BrowLY=brow+.16*smile-.23*wink,BrowRY=brow+.16*smile+.24*wink)
def performance(t):
 x,y=interp(t,[(0,0,0),(.68,0,0),(1.15,-.4,.08),(1.84,-.26,.12),(2.45,.05,.02),(3.16,.14,.17),(3.9,0,0),(4.4,-.21,-.16),(5.1,-.03,.07),(5.86,.26,.04),(6.58,.16,.13),(7.19,.02,0),(7.55,0,-.19),(8.15,0,.1),(8.58,.4,.13),(9.31,.12,.02),(10,0,0)])
 blink=max(shut(t-b) for b in [.83,3.5,4.87,6.91,9.42]);joy=window(t,2.48,2.67,2.94,3.21);blink=max(blink,joy)
 smile=window(t,1.42,2.31,2.92,3.83)+.78*window(t,7.46,8.28,8.92,9.81)
 wink=window(t,8.32,8.45,8.69,8.97)
 pose1=pose(x,y,blink,smile,wink,0,speech(t-4.02),.27*window(t,3.78,4.18,4.41,4.95))
 pose1["MouthOpenY"]+=joy*.36;pose1["BrowLY"]+=joy*.2;pose1["BrowRY"]+=joy*.2;pose1["Cheek"]+=joy*.14;pose1['EyeBallX']=interp(t,[(0,0),(.53,0),(.67,-.58),(1.57,-.48),(1.72,.1),(3.9,0),(4.09,-.26),(5.55,-.03),(5.68,.36),(6.65,.22),(6.89,0),(10,0)])[0]
 return pose1
def tests(i):
 return [pose(0,0,0,0,0,0,(0,0,0)),pose(0,0,.52,0,0,0,(0,0,0)),pose(0,0,1,0,0,0,(0,0,0)),pose(0,0,0,1,0,0,(0,0,0)),pose(.1,.2,0,.82,1,0,(.24,0,0)),pose(-.3,.1,0,.12,0,0,(.44,0,.88)),pose(.25,.2,0,0,0,0,(.7,.08,0)),pose(0,0,1,1,0,0,(.4,0,0),.26),pose(0,0,0,0,0,0,(.22,.5,0))][i]
if __name__=='__main__':
 from pathlib import Path
 root=Path('../GPT-Dragon')
 curve=[]
 for k in performance(0):
  seg=[0,performance(0)[k]]
  for i in range(1,301):seg.extend([0,round(i/30,6),round(performance(i/30)[k],4)])
  curve.append(dict(Target='Parameter',Id='Param'+k,Segments=seg))
 n=len(curve)
 mot=dict(Version=3,Meta=dict(Duration=10,Fps=30,Loop=False,AreBeziersRestricted=True,CurveCount=n,TotalSegmentCount=300*n,TotalPointCount=301*n,UserDataCount=0,TotalUserDataSize=0),Curves=curve,UserData=[])
 (root/'Face.motion3.json').write_text(json.dumps(mot,separators=(',',':')))
 f=root/'GPT.model3.json';d=json.loads(f.read_text());d['FileReferences']['Motions']['Face']=[dict(File='Face.motion3.json',FadeInTime=.15,FadeOutTime=.18)];f.write_text(json.dumps(d,indent=2))



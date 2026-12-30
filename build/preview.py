from acting import *
import glfw,live2d,sys,math,time,os
from OpenGL import GL as gl
os.chdir(os.path.dirname(os.path.abspath(__file__)))
test='--test' in sys.argv
assert glfw.init()
movie='--movie' in sys.argv
if movie:
 import subprocess
 encoder=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','720x1000','-r','30','-i','-','-vf','vflip','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','../GPT-Dragon.mp4'],stdin=subprocess.PIPE)
if test or movie:glfw.window_hint(glfw.VISIBLE,False)
w,h=720,1000
if not test:
 m=glfw.get_video_mode(glfw.get_primary_monitor());h=min(h,int(m.size.height*.8));w=int(h*.72)
win=glfw.create_window(w,h,'GPT Dragon   |   Mouse: Look    Space: Talk    1: Smile    2: Wink    3: Rest   4: Joy    Esc: Exit',None,None)
assert win
glfw.make_context_current(win);glfw.swap_interval(1)
live2d.init();live2d.glInit()
base=False
model=live2d.Model();model.LoadModelJson('../GPT-Dragon/GPT.model3.json')
model.Resize(w,h);model.SetAutoBreath(False);model.SetAutoBlink(False)
print('loaded',model.GetParamCount(),model.GetDrawableIds(),flush=True)
assert base or model.GetParamCount()==19 and len(model.GetDrawableIds())==21
model.StartMotion('Face' if movie else 'Idle',0,3)
def held(k):return glfw.get_key(win,k)==glfw.PRESS
def clip(x):return max(-1,min(1,x))
frame=0;start=time.monotonic();zoom=2.7;state=[0.]*7;last=talkstart=0.
def scroll(win,a,b):
 global zoom
 zoom=max(1,min(5,zoom+b*.25))
glfw.set_scroll_callback(win,scroll)
while not glfw.window_should_close(win) and not held(glfw.KEY_ESCAPE):
 glfw.poll_events();W,H=glfw.get_framebuffer_size(win)
 if not W or not H:glfw.wait_events_timeout(.1);continue
 if (W,H)!=(w,h):w,h=W,H;model.Resize(w,h)
 gl.glViewport(0,0,w,h);live2d.clearBuffer(.14,.13,.21,1.)
 t=frame/30 if test or movie else time.monotonic()-start
 x,y=glfw.get_cursor_pos(win);x=clip(2*x/w-1);y=clip(1-2*y/h)
 dt=min(.05,max(.001,t-last));last=t
 if movie:
  params={}
  zoom=3.06+1.65*window(t,.9,2.13,6.47,7.61)
 elif test:
  params=tests(frame//5);zoom=5.6
 else:
  blink=max(shut(t%12-b) for b in [1.68,5.37,7.82,11.35])
  for i,flag in enumerate([x,y,held(49) or held(50),held(50),held(51),held(32),held(52)]):
   state[i]+=(float(flag)-state[i])*(1-math.exp(-dt/[.12,.12,.145,.049,.085,.042,.11][i]))
  if not held(32) and state[5]<.04:talkstart=t
  syll=[z*state[5] for z in speech((t-talkstart)%2.3)]
  params=pose(*state[:2],blink,*state[2:5],syll)
  if state[6]>.001:
   joy=pose(state[0],state[1],1,1,0,0,(.38,0,0),.38)
   params={k:v+(joy[k]-v)*state[6] for k,v in params.items()}
  params['EyeBallX']=.65*state[0]+.35*x
  params['EyeBallY']=.65*state[1]+.35*y
 model.SetScale(zoom);model.SetOffsetY(-min(.965*(zoom-1),.727*zoom-.03))
 if not movie and model.IsMotionFinished():model.StartMotion('Face' if movie else 'Idle',0,3)
 model.Update(1/30 if test or movie else -1)
 for k,v in params.items():
  if 'Param'+k in model.GetParamIds():model.SetParamById('Param'+k,v)

 model.Draw()
 if movie:encoder.stdin.write(gl.glReadPixels(0,0,w,h,gl.GL_RGBA,gl.GL_UNSIGNED_BYTE))
 if test and frame%5==4:
  buf=gl.glReadPixels(0,0,w,h,gl.GL_RGBA,gl.GL_UNSIGNED_BYTE)
  with open(('base%d.rgba' if base else 'frame%d.rgba')%(frame//5),'wb') as f:f.write(buf)
 glfw.swap_buffers(win);frame+=1
 if test and frame==45 or movie and frame==300:break
if movie:encoder.stdin.close();assert encoder.wait()==0
del model
live2d.dispose();glfw.terminate()











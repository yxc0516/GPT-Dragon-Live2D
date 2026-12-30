import sys,os,math,random,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
sys.path.insert(0,os.getcwd())
from acting import *
from OpenGL import GL as gl
import glfw,live2d
from PIL import Image
W,H=1080,1920
assert glfw.init()
glfw.window_hint(glfw.VISIBLE,False)
win=glfw.create_window(W,H,'GPT Dragon Reel',None,None)
assert win
glfw.make_context_current(win);glfw.swap_interval(0)
print(glfw.get_framebuffer_size(win),gl.glGetString(gl.GL_VERSION),flush=True)
live2d.init();live2d.glInit()
model=live2d.Model();model.LoadModelJson('../GPT-Dragon/GPT.model3.json')
model.Resize(W,H);model.SetAutoBlink(False);model.SetAutoBreath(False)
fbo=gl.glGenFramebuffers(1)
gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,fbo)
color=gl.glGenRenderbuffers(1)
gl.glBindRenderbuffer(gl.GL_RENDERBUFFER,color)
gl.glRenderbufferStorage(gl.GL_RENDERBUFFER,gl.GL_RGBA8,W,H)
gl.glFramebufferRenderbuffer(gl.GL_FRAMEBUFFER,gl.GL_COLOR_ATTACHMENT0,gl.GL_RENDERBUFFER,color)
assert gl.glCheckFramebufferStatus(gl.GL_FRAMEBUFFER)==gl.GL_FRAMEBUFFER_COMPLETE


def canvas():
 gl.glUseProgram(0);gl.glBindVertexArray(0);gl.glActiveTexture(gl.GL_TEXTURE0)
 gl.glDisable(gl.GL_DEPTH_TEST);gl.glDisable(gl.GL_CULL_FACE);gl.glDisable(gl.GL_SCISSOR_TEST)
 gl.glEnable(gl.GL_BLEND);gl.glBlendFunc(gl.GL_SRC_ALPHA,gl.GL_ONE_MINUS_SRC_ALPHA)
 gl.glMatrixMode(gl.GL_PROJECTION);gl.glLoadIdentity();gl.glOrtho(0,W,H,0,-1,1)
 gl.glMatrixMode(gl.GL_MODELVIEW);gl.glLoadIdentity()
def snap(file):
 data=gl.glReadPixels(0,0,W,H,gl.GL_RGBA,gl.GL_UNSIGNED_BYTE)
 Image.frombytes('RGBA',(W,H),data,'raw','RGBA',0,-1).save('reel/'+file+'.png')
if '--size' in sys.argv:
 for i,(z,offset) in enumerate([(1,0),(3,-2),(4,-2.83)]):
  gl.glViewport(0,0,W,H);live2d.clearBuffer(.11,.10,.25,1)
  gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,fbo);model.SetScale(z);model.SetOffsetY(offset);model.Update(1/30);model.Draw()
  canvas();snap('size'+str(i))
 del model
 live2d.dispose();glfw.terminate();sys.exit()


from math import sin,cos,pi
tex={}
canvas()
for n in ['sky','star','bokeh','dial','head','fade','title','light','signature']+['line'+str(i) for i in range(6)]:
 im=Image.open('reel/'+n+'.png').convert('RGBA');key=gl.glGenTextures(1)
 gl.glBindTexture(gl.GL_TEXTURE_2D,key)
 for par in [gl.GL_TEXTURE_MIN_FILTER,gl.GL_TEXTURE_MAG_FILTER]:gl.glTexParameteri(gl.GL_TEXTURE_2D,par,gl.GL_LINEAR)
 for par in [gl.GL_TEXTURE_WRAP_S,gl.GL_TEXTURE_WRAP_T]:gl.glTexParameteri(gl.GL_TEXTURE_2D,par,gl.GL_CLAMP_TO_EDGE)
 gl.glTexImage2D(gl.GL_TEXTURE_2D,0,gl.GL_RGBA,im.width,im.height,0,gl.GL_RGBA,gl.GL_UNSIGNED_BYTE,im.tobytes())
 tex[n]=(key,im.width,im.height)
def layer(n,x,y,a=1,w=0,h=0,rot=0):
 if a<=0:return
 key,tw,th=tex[n];w=w or tw;h=h or w*th/tw
 gl.glEnable(gl.GL_TEXTURE_2D);gl.glBindTexture(gl.GL_TEXTURE_2D,key);gl.glColor4f(1,1,1,min(1,a))
 gl.glPushMatrix();gl.glTranslatef(x,y,0);gl.glRotatef(rot,0,0,1);gl.glScalef(w/2,h/2,1)
 gl.glBegin(gl.GL_QUADS)
 for u,v in ((0,0),(1,0),(1,1),(0,1)):
  gl.glTexCoord2f(u,v);gl.glVertex2f(u*2-1,v*2-1)
 gl.glEnd();gl.glPopMatrix()
def off():
 gl.glBindTexture(gl.GL_TEXTURE_2D,0);gl.glDisable(gl.GL_TEXTURE_2D);gl.glColor4f(1,1,1,1)
random.seed(720);dots=[(random.random()*1080,random.random()*1920,random.uniform(18,82),random.random()*pi*2) for _ in range(86)]
def dance(t):
 gaze=interp(t,[(0,-.19,-.16),(.47,0,.1),(1.5,.13,.03),(2.32,.26,-.04),(2.9,-.01,.05),(4.3,-.18,.09),(5.5,-.43,-.45),(6.7,.65,-.53),(7.75,.58,-.12),(8.63,.05,.04),(9.4,-.1,0),(10.3,-.52,.24),(11.23,-.43,-.22),(12.03,.16,.03),(12.88,0,.05),(13.82,-.21,-.16),(14.49,-.28,.27),(15.86,.16,.12),(16.52,.21,.28),(17.75,0,.03),(18.8,-.31,.22),(20,-.19,-.16)])
 x,y=gaze
 smile=.46*window(t,.28,1.2,1.69,2.45)+.75*window(t,2.5,3.68,4.5,5.1)+.85*window(t,5.91,7.1,8.26,9.1)+.96*window(t,11.9,13.2,14.75,16.1)+.78*window(t,16.25,17.2,18.72,19.94)
 joy=window(t,13.32,13.56,14.05,14.49)
 blink=max([shut(t-k) for k in [.53,2.7,4.29,6.44,8.54,10.96,12.41,15.74,18.89]]+[joy])
 wink=window(t,17.28,17.43,17.76,18.03)
 syl=[0,0,0]
 for a,b in [(.16,2.04),(2.58,4.6),(5.31,7.9),(9.25,10.97),(12.34,13.26),(14.35,15.65),(16.25,17.88)]:
  if a<t<b:syl=[k*window(t,a,a+.12,b-.16,b) for k in speech(2.3*(t-a)/(b-a))]
 syl[0]+=.43*joy
 p=pose(x,y,blink,smile,wink,0,syl,.27*window(t,0,.41,.82,1.57)+.25*joy)
 p.update(AngleX=x*23,AngleY=y*17,AngleZ=4*sin(t*1.49)-5*wink,BodyAngleX=4*sin(t*1.32),HairBack=.62*sin(t*2.62),Breath=.5-.48*cos(t*1.89),Sleeve=.6*sin(t*2.25-.8),Wing=.36*sin(t*2.13)+window(t,4.69,5.37,8.44,9.38)*.58*sin(t*4.3),Tail=(.5+.5*window(t,4.9,5.55,8.12,9))*sin(t*4.6),EyeBallX=interp(t+.16,[(0,-.1),(.36,.04),(1.5,.12),(2.18,.23),(2.6,0),(4.9,0),(5.6,-.48),(6.5,.79),(8.21,0),(9.9,0),(10.05,-.6),(11.17,-.58),(11.4,0),(20,0)])[0])
 return p
marks=[0,2.4,5,9,12.2,16.15,20]
def draw(t):
 i=max(k for k in range(6) if t>=marks[k]);local=t-marks[i];dur=marks[i+1]-marks[i];u=local/dur
 z,eye=interp(t,[(0,4.76,823),(2,4.02,810),(2.62,2.69,727),(4.42,2.5,715),(5.17,.755,305),(8.46,.805,301),(9.12,4.16,836),(11.91,4.79,785),(12.52,3.78,804),(14.14,4.11,811),(15.66,3.52,793),(16.43,2.55,642),(19.15,2.68,667),(20,2.69,670)])
 gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,fbo);gl.glViewport(0,0,W,H);live2d.clearBuffer(.06,.06,.12,1);canvas()
 layer('sky',540,960);layer('dial',540,eye+50,.88,1130+90*z,rot=-8+2.6*t)
 for j,(x,y,v,b) in enumerate(dots):
  if j>72:continue
  layer('bokeh' if j%4 else 'star',x+34*sin(b+t*.61),(y-v*t*.55)%2020-50,.42+.33*sin(b+2.5*t),v*(.56+.22*cos(t+b)),rot=9*sin(t+b))
 off()
 model.SetScale(z);model.SetOffsetY((960-eye)/903.5-.729*z)
 model.Update(1/30)
 for name,v in dance(t).items():model.SetParamById('Param'+name,v)
 model.Draw()
 gl.glBindFramebuffer(gl.GL_FRAMEBUFFER,fbo);canvas()
 for j,(x,y,v,b) in enumerate(dots[73:]):
  xx=x+26*sin(t+b);yy=(y-v*t*1.55)%2200-100
  if abs(xx-540)<310 and abs(yy-eye)<340:continue
  layer('star' if j%3==1 else 'bokeh',xx,yy,.46+.28*cos(b+t*2.6),v*1.4,rot=14*cos(t+b))
 layer('fade',540,960,1-0.21*window(t,4.6,5,8.66,9),1080,1920)
 if 4.85<t<8.92:layer('head',540,109,window(t,4.85,5.27,8.51,8.92))
 if i<5:
  a=smooth((local+.03)/.27)*smooth((dur-local)/.23)
  layer('line'+str(i),540,1405+(1-a)*34+(92 if i==2 else 0),a)
  if i==1:layer('signature',540,136,window(local,0,.3,2.14,2.4))
 else:
  a=smooth(local/.5);layer('title',540,1375+(1-a)*60,a)
  layer('line5',540,1556,.98*window(local,.23,.68,3.06,3.46),900)
 for cut in [2.36,4.94,8.96,12.13,16.08]:
  if abs(t-cut)<.18:layer('light',540,960,.32*math.exp(-((t-cut)/.072)**2),1080,1920)
 off()
if '--proof' in sys.argv:
 for i,t in enumerate([1.,3.3,6.8,10.3,13.8,17.59]):
  draw(t);snap('proof'+str(i))
  if i==5:draw(19.72);snap('poster')
else:
 enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-vf','vflip','-an','-c:v','libx264','-preset','veryfast','-threads','6','-crf','16','-pix_fmt','yuv420p','reel/visual.mp4'],stdin=subprocess.PIPE)
 for f in range(600):
  draw(f/30)
  enc.stdin.write(gl.glReadPixels(0,0,W,H,gl.GL_RGBA,gl.GL_UNSIGNED_BYTE))
  if not f%100:print(f,flush=True)
 enc.stdin.close();assert enc.wait()==0
del model
live2d.dispose();glfw.terminate()


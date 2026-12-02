import os, ctypes as C, sys, math, io
os.environ.setdefault('EGL_PLATFORM','surfaceless');os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
from numba import njit,prange
from pathlib import Path
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGL.so.1');P=C.c_void_p;I=C.c_int;U=C.c_uint;F=C.c_float;D=C.c_double
def bind(lib,name,r,*args):
 f=getattr(lib,name);f.restype=r;f.argtypes=args;return f
get=bind(E,'eglGetDisplay',P,P);init=bind(E,'eglInitialize',U,P,P,P);api=bind(E,'eglBindAPI',U,U);choose=bind(E,'eglChooseConfig',U,P,P,P,I,P);surface=bind(E,'eglCreatePbufferSurface',P,P,P,P);context=bind(E,'eglCreateContext',P,P,P,P,P);current=bind(E,'eglMakeCurrent',U,P,P,P,P)
d=get(None);assert init(d,None,None);assert api(0x30A2)
attrs=(I*15)(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038);cfg=P();n=I();assert choose(d,attrs,C.byref(cfg),1,C.byref(n)) and n.value
S=int(os.environ.get('SFNL_RENDER_SIZE','1024'));s=surface(d,cfg,(I*5)(0x3057,S,0x3056,S,0x3038));ctx=context(d,cfg,None,(I*1)(0x3038));assert current(d,s,s,ctx)
def gl(name,*args):return bind(G,'gl'+name,None,*args)
viewport=gl('Viewport',I,I,I,I);clearcolor=gl('ClearColor',F,F,F,F);clear=gl('Clear',U);enable=gl('Enable',U);matrix=gl('MatrixMode',U);identity=gl('LoadIdentity');ortho=gl('Ortho',D,D,D,D,D,D);loadmatrix=gl('LoadMatrixf',P);gen=gl('GenTextures',I,P);bindtex=gl('BindTexture',U,U);texparam=gl('TexParameteri',U,U,I);teximage=gl('TexImage2D',U,I,I,I,I,I,U,U,P);pixelstore=gl('PixelStorei',U,I);enableclient=gl('EnableClientState',U);vertex=gl('VertexPointer',I,U,I,P);uvptr=gl('TexCoordPointer',I,U,I,P);draw=gl('DrawElements',U,I,U,P);read=gl('ReadPixels',I,I,I,I,U,U,P);color=gl('Color4f',F,F,F,F)
def setup(uv,tex):
 tex=Image.open(io.BytesIO(tex)).convert('RGB');tex.thumbnail((4096,4096));tex=np.asarray(tex).copy();tid=U();gen(1,C.byref(tid));bindtex(0x0DE1,tid);texparam(0x0DE1,0x2801,0x2601);texparam(0x0DE1,0x2800,0x2601);pixelstore(0x0CF5,1);teximage(0x0DE1,0,0x1907,tex.shape[1],tex.shape[0],0,0x1907,0x1401,tex.ctypes.data)
 viewport(0,0,S,S);clearcolor(0,0,0,0);enable(0x0B71);enable(0x0DE1);enableclient(0x8074);enableclient(0x8078);uvptr(2,0x1406,0,uv.ctypes.data);color(1,1,1,1)
def render(p,f,yaw=0,pitch=0):
 yaw=math.radians(yaw);pitch=math.radians(pitch);right=np.array([math.cos(yaw),0,-math.sin(yaw)]);forward=np.array([math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)]);up=np.cross(forward,right);v=np.eye(4,dtype='f4');v[:3,:3]=[right,up,forward];v[:3,3]=-v[:3,:3]@np.array([0,.5,0]);matrix(0x1701);identity();ortho(-.65,.65,-.65,.65,-4,4);matrix(0x1700);loadmatrix(np.ascontiguousarray(v.T).ctypes.data)
 p=np.ascontiguousarray(p,dtype='f4');clear(0x4100);vertex(3,0x1406,0,p.ctypes.data);draw(0x0004,f.size,0x1405,f.ctypes.data);raw=np.empty((S,S,4),np.uint8);read(0,0,S,S,0x1908,0x1401,raw.ctypes.data);return Image.fromarray(raw[::-1].copy())
if __name__=='__main__':
 d=Path(sys.argv[1]); m=np.load(d/'mesh.npz'); p,uv,f=[m[k] for k in ('p','uv','f')]; setup(uv,(d/'diffuse.jpg').read_bytes()); sheet=Image.new('RGBA',(2048,512));
 for i,a in enumerate([0,90,180,270]):
  im=render(p,f,a);sheet.paste(im.resize((512,512)),(i*512,0)); im.save(d/f'view{a}.png')
 sheet.save(d/'views.png')

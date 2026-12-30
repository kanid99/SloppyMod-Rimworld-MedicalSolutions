"""Puts the layers together the way the game would, frame by frame."""
import numpy as np, cairosvg, io, math, subprocess, sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
L="/tmp/mri/L/"; PX=1040; C=PX/5.2; UP=.40; W=520; k=W/PX
STILLS=[float(a) for a in sys.argv[1:]]
V=("south","east","north","west"); FPS=25
DIR={"south":(0,1),"north":(0,-1),"east":(-1,0),"west":(1,0)}; TURN={"south":0,"east":90,"north":180,"west":270}
SVG='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 260" width="200" height="260">
<g stroke="#111" stroke-width="7" stroke-linejoin="round">
<path d="M58 118 Q42 122 40 160 L42 222 Q46 246 100 248 Q154 246 158 222 L160 160 Q158 122 142 118 Z" fill="#7fa9b5"/>
<path d="M100 122 L100 246" stroke="#5f8996" stroke-width="4"/><path d="M78 116 L100 142 L122 116" fill="none" stroke="#5f8996" stroke-width="5"/>
<ellipse cx="100" cy="68" rx="50" ry="52" fill="#d9a884"/>
<path d="M50 66 Q46 10 100 10 Q154 10 150 66 Q140 40 118 38 Q84 48 62 40 Q54 50 50 66 Z" fill="#5a3a26"/></g>
<g stroke="#2a1a12" stroke-width="5" stroke-linecap="round" fill="none"><path d="M72 74 Q80 80 88 74"/><path d="M112 74 Q120 80 128 74"/><path d="M91 98 L109 98"/></g></svg>'''
pawn=Image.open(io.BytesIO(cairosvg.svg2png(SVG.encode(),output_width=400,output_height=520))).convert("RGBA")
def folk(size,wide,coat,seam,skin,hair):
    t=SVG
    for a,b in(("#7fa9b5",coat),("#5f8996",seam),("#d9a884",skin),("#5a3a26",hair)): t=t.replace(a,b)
    t=t.replace('<path d="M58 118','<g transform="translate(100 0) scale(%s 1) translate(-100 0)"><path d="M58 118'%wide).replace('<ellipse cx="100" cy="68"','</g><ellipse cx="100" cy="68"')
    im=Image.open(io.BytesIO(cairosvg.svg2png(t.encode(),output_width=400,output_height=520))).convert("RGBA"); h=int(1.32*size*C*k); return im.resize((h*200//260,h),Image.LANCZOS)
PAWN={"south":folk(1,1,"#7fa9b5","#5f8996","#d9a884","#5a3a26"),"east":folk(1,1.22,"#a8644a","#874b35","#8a5a3c","#1e1a18"),"north":folk(1,1,"#7d8c5a","#616d44","#e6bd9c","#b98a4a"),"west":folk(.74,.86,"#c9a34e","#a5823a","#e6bd9c","#8c3f22")}
def load(n): return Image.open(L+n+".png").resize((W,W),Image.LANCZOS)
lay={v:{n:load(n+"_"+v) for n in("base","table","strap","cover")} for v in V}
mask={}
for v in V:
    z=np.load(L+"m_%s.npz"%v); d={}
    for n in("band","ring","scr","shell","cov"): d[n]=np.asarray(Image.fromarray((z[n]*255).astype(np.uint8)).resize((W,W),Image.LANCZOS))/255.
    d["th"]=np.asarray(Image.fromarray(z["th"]).resize((W,W),Image.NEAREST)); d["M"]=np.dstack([np.asarray(Image.fromarray(z["M"][...,i].copy()).resize((W,W),Image.NEAREST)) for i in range(3)])
    d["halo"]={n:np.asarray(Image.fromarray((np.clip(d[n],0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)))/255.*2.4*np.clip(d["shell"],0,1) for n in("band","ring")}      # the glow stays on the ring itself
    mask[v]=d
floor=Image.new("RGB",(W,W),(104,103,100)); dr=ImageDraw.Draw(floor); q=C*k; o=W/2
for i in range(-4,5):
    dr.line((o+i*q,0,o+i*q,W),fill=(94,93,90),width=2); dr.line((0,o+UP*q+i*q,W,o+UP*q+i*q),fill=(94,93,90),width=2)
yy,xx=np.mgrid[0:W,0:W]
def glow(img,m,col): return np.clip(img+m[...,None]*np.array(col,float),0,255)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
T0,T1,T2,T3,T4,END=1.0,3.2,8.2,9.0,11.2,12.2; TRAVEL=1.2
CY=(70,205,255); AM=(255,160,40); GR=(70,235,110)
def frame(v,t):
    s=ease((t-T0)/(T1-T0)) if t<T3 else 1-ease((t-T3)/(T4-T3)); scan=min(max((t-T1)/.3,0),1)*min(max((T2-t)/.3,0),1)
    done=t>=T2; dx,dy=DIR[v]; ox,oy=dx*s*TRAVEL*q,-dy*s*TRAVEL*q
    im=floor.copy(); lv=lay[v]
    if scan>0:                                  # light on the floor
        cx,cy=o,o+UP*q; g=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*(1.05*q)**2)); im=Image.fromarray(glow(np.asarray(im).astype(float),g*scan*(.22+.05*math.sin(t*5)),CY).astype(np.uint8))
    im.paste(lv["base"],(0,0),lv["base"])
    m=mask[v]; beat=.75+.25*math.sin(t*6) if scan>0 else 0
    w=np.clip(np.cos(m["th"]-t*5.5),0,1)**3+.18+np.clip(np.cos(m["th"]-t*5.5+math.pi),0,1)**3; h=w*scan
    def ring(im,part):
        if scan<=0: return im
        a=np.asarray(im).astype(float); rb=np.clip(m["ring"],0,1)*part; a=a*(1-(rb*.75*np.clip(h,0,1))[...,None]); a=glow(a,rb*h,CY); a=glow(a,m["halo"]["ring"]*part*.16*scan*beat,CY)
        return Image.fromarray(a.clip(0,255).astype(np.uint8))
    im=ring(im,1-np.clip(m["cov"],0,1))
    p=(round(ox),round(oy))
    im.paste(lv["table"],p,lv["table"])
    y,z={"west":-.02}.get(v,-.21),.80; r=math.radians(TURN[v]); X,Y=-y*math.sin(r),y*math.cos(r)
    pw=PAWN[v].rotate(TURN[v],expand=True,resample=Image.BICUBIC)
    im.paste(pw,(round(o+X*q+ox-pw.width/2),round(o-(Y+z*.577-UP)*q+oy-pw.height/2)),pw)
    im.paste(lv["strap"],p,lv["strap"]); im.paste(lv["cover"],(0,0),lv["cover"]); im=ring(im,np.clip(m["cov"],0,1))
    a=np.asarray(im).astype(float); m=mask[v]
    col=GR if done else (CY if scan>0 else AM); beat=.75+.25*math.sin(t*6) if scan>0 else (.8 if done else .55+.35*math.sin(t*5))
    b=np.clip(m["band"],0,1)[...,None]; a=a*(1-b*.85)+np.array(col,float)*b*.85*max(beat,.25)+a*b*.85*(1-max(beat,.25)); a=glow(a,m["halo"]["band"]*.22*beat,col)
    if v=="south":                              # the screen
        M=m["M"]; u=(M[...,0]-.7675)/.1475; w=(M[...,2]-1.185)/.155; sc=np.clip(m["scr"],0,1)
        if scan>0: st=int(t*8)/8; line=np.exp(-((w-.55*np.sin(u*7+st*9)*np.exp(-((u*1.3)**2)))/.14)**2); bar=(w<-.78)*(u<-1+2*(t-T1)/(T2-T1)); pic=np.maximum(line,bar); c=CY
        elif done: pic=((np.abs(w-(.9*u-.25))<.17)&(u>-.15)&(u<.7))|((np.abs(w+(u+.62)*1.0)<.19)&(u>-.6)&(u<.0)); pic=pic.astype(float); c=GR
        else: pic=None
        if pic is not None: a=a*(1-sc[...,None])+(np.array([16,24,28.])+pic[...,None]*np.array(c,float)).clip(0,255)*sc[...,None]
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
F=ImageFont.load_default(22)
def sheet(t):
    s=Image.new("RGB",(W*len(V),W+44),(28,29,31)); d=ImageDraw.Draw(s)
    for i,v in enumerate(V): s.paste(frame(v,t),(i*W,44)); d.text((i*W+W/2,10),v.capitalize(),fill=(190,190,190),font=F,anchor="ma")
    return s
if STILLS:
    a=Image.new("RGB",(W*len(V),(W+44)*len(STILLS)))
    for i,t in enumerate(STILLS): a.paste(sheet(t),(0,i*(W+44)))
    a.save(L+"v.png")
else:
    O="/tmp/mri/mri_animation"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(W*len(V),W+44),"-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",O+".mp4"],stdin=subprocess.PIPE)
    for f in range(int(END*FPS)): p.stdin.write(sheet(f/FPS).tobytes())
    p.stdin.close(); print(p.wait())

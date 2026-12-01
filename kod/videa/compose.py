import sys,json,cv2,numpy as np,subprocess
sys.path.insert(0,'.')
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FP='/usr/share/texmf/fonts/opentype/public/lm/lmroman10-regular.otf'
BG,TPL,OUT,CFG=sys.argv[1],sys.argv[2],sys.argv[3],json.loads(sys.argv[4])
X0,Y0,X1,Y1=CFG.get('box',[397,97,796,806]);R=CFG.get('r',42)
LINES=CFG.get('lines',["VIDEO IS","SPED UP"])
def pill(fill,bord,txt):
    S=4;capH=27*S
    bb=ImageFont.truetype(FP,100).getbbox('H');sz=int(100*capH/(bb[3]-bb[1]));f=ImageFont.truetype(FP,sz);sp=int(capH*0.08)
    tw=lambda t:int(sum(f.getlength(c) for c in t)+sp*(len(t)-1))
    W_=max(tw(t) for t in LINES);padx=24*S;pady=18*S;gap=14*S
    h=2*pady+len(LINES)*capH+(len(LINES)-1)*gap;w=W_+2*padx;m=12*S
    img=Image.new('RGBA',(w+2*m,h+2*m),(0,0,0,0))
    sh=Image.new('L',img.size,0);ImageDraw.Draw(sh).rounded_rectangle((m,m+3*S,m+w,m+h+3*S),radius=26*S,fill=110)
    s=Image.new('RGBA',img.size,(0,0,0,0));s.putalpha(sh.filter(ImageFilter.GaussianBlur(4*S)));img=Image.alpha_composite(img,s)
    d=ImageDraw.Draw(img);d.rounded_rectangle((m,m,m+w,m+h),radius=26*S,fill=tuple(fill)+(255,),outline=tuple(bord)+(255,),width=2*S)
    b2=f.getbbox('H');y=m+pady
    for t in LINES:
        x=m+(w-tw(t))//2
        for c in t:d.text((x,y-b2[1]),c,font=f,fill=tuple(txt)+(255,));x+=f.getlength(c)+sp
        y+=capH+gap
    return np.array(img.resize((img.width//S,img.height//S),Image.LANCZOS)).astype(np.float32)
P=pill(CFG['fill'],CFG['bord'],CFG['txt']);ph,pw=P.shape[:2];cx,cy=CFG.get('pc',[168,598])
py0=cy-ph//2;px0=cx-pw//2;PA=P[...,3:4]/255;PC=P[...,:3][...,::-1]
mk=Image.new('L',((X1-X0)*4,(Y1-Y0)*4),0);ImageDraw.Draw(mk).rounded_rectangle((0,0,mk.width-1,mk.height-1),radius=R*4,fill=255)
MK=(np.array(mk.resize((X1-X0,Y1-Y0),Image.LANCZOS)).astype(np.float32)/255)[...,None]
bg=cv2.VideoCapture(BG);tp=cv2.VideoCapture(TPL)
nt=int(tp.get(7));N=CFG.get('frames',450)
T=[]
while True:
    ok,f=tp.read()
    if not ok:break
    T.append(cv2.resize(f,(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA))
nt=len(T)
W,H=1280,948
ok,f0=bg.read();g0=cv2.cvtColor(f0,cv2.COLOR_BGR2GRAY)
cb=CFG.get("cap",[570,630,15,320]);reg=g0[cb[0]:cb[1],cb[2]:cb[3]];d=cv2.absdiff(reg,cv2.medianBlur(reg,21))>14
LM=np.zeros((H,W),np.uint8);LM[cb[0]:cb[1],cb[2]:cb[3]]=d*255;LM=cv2.dilate(LM,np.ones((7,7),np.uint8))
bg.set(1,0)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-an',OUT],stdin=subprocess.PIPE)
nb=int(bg.get(7));last=None
for i in range(N):
    ok,f=bg.read()
    if not ok:f=last.copy()
    last=f.copy()
    f=cv2.inpaint(f,LM,5,cv2.INPAINT_TELEA).astype(np.float32)
    t=T[min(nt-1,int(i*nt/N))].astype(np.float32)
    sl=f[Y0:Y1,X0:X1];f[Y0:Y1,X0:X1]=sl*(1-MK)+t*MK
    sl=f[py0:py0+ph,px0:px0+pw];f[py0:py0+ph,px0:px0+pw]=sl*(1-PA)+PC*PA
    f=f.clip(0,255).astype(np.uint8)
    if i in CFG.get('tests',[]):cv2.imwrite(OUT.replace('.mp4',f'_f{i}.png'),f)
    ff.stdin.write(f.tobytes())
ff.stdin.close();ff.wait();print('ok',N,nt)

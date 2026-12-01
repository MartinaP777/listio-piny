import sys,json
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from abylib import fix_aby
FP='/usr/share/texmf/fonts/opentype/public/lm/lmroman10-regular.otf'
IN,OUT,CFG=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
TESTS=set(CFG.get('tests',[]))
FILL,BORD,TXT=[tuple(CFG[k]) for k in('fill','bord','txt')]
LINES=["ZRYCHLENÉ","VIDEO"];CAPH=22;PCX,PCY=CFG.get('pc',[168,540])
THR=CFG.get('thr',200);RA=CFG['ref_a'];RD=CFG['ref_d']
font=ImageFont.truetype(FP,400)
tmp=Image.new('L',(800,800),0);ImageDraw.Draw(tmp).text((100,100),'7',font=font,fill=255)
H7=CFG.get('h7',48);g7=tmp.crop(tmp.getbbox());g7=g7.resize((round(g7.width*H7/g7.height),H7),Image.LANCZOS)
A7=cv2.GaussianBlur(np.array(g7).astype(np.float32)/255,(0,0),CFG.get('blur',0.6))
if CFG.get('bold'):A7=cv2.GaussianBlur(cv2.dilate(np.array(g7),np.ones((2,2),np.uint8)).astype(np.float32)/255,(0,0),0.6)
x7=740;y7=494+CFG.get('dy',0)
def make_pill():
    S=4;capH=CAPH*S
    bb=ImageFont.truetype(FP,100).getbbox('H');sz=int(100*capH/(bb[3]-bb[1]));f=ImageFont.truetype(FP,sz)
    sp=int(capH*0.08)
    def tw(t):return int(sum(f.getlength(c) for c in t)+sp*(len(t)-1))
    W_=max(tw(t) for t in LINES);padx=int(22*S);pady=int(17*S);gap=int(13*S)
    h=2*pady+len(LINES)*capH+(len(LINES)-1)*gap;w=W_+2*padx;m=12*S
    img=Image.new('RGBA',(w+2*m,h+2*m),(0,0,0,0))
    sh=Image.new('L',img.size,0);ImageDraw.Draw(sh).rounded_rectangle((m,m+3*S,m+w,m+h+3*S),radius=26*S,fill=110)
    shadow=Image.new('RGBA',img.size,(0,0,0,0));shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(4*S)))
    img=Image.alpha_composite(img,shadow);d=ImageDraw.Draw(img)
    d.rounded_rectangle((m,m,m+w,m+h),radius=26*S,fill=FILL+(255,),outline=BORD+(255,),width=2*S)
    b2=f.getbbox('H');y=m+pady
    for t in LINES:
        x=m+(w-tw(t))//2
        for c in t:
            d.text((x,y-b2[1]),c,font=f,fill=TXT+(255,));x+=f.getlength(c)+sp
        y+=capH+gap
    img=img.resize((img.width//S,img.height//S),Image.LANCZOS)
    return np.array(img).astype(np.float32)
PILL=make_pill()
ph,pw=PILL.shape[:2];py0=PCY-ph//2;px0=PCX-pw//2
PAL=PILL[...,3:4]/255.0;PRGB=PILL[...,:3][...,::-1]
cap=cv2.VideoCapture(IN);W,H=1280,948
def lc(gray,box,th=18,k=31):
    y0,y1,x0,x1=box;pad=40
    reg=gray[max(y0-pad,0):y1+pad,max(x0-pad,0):x1+pad]
    d=cv2.absdiff(reg,cv2.medianBlur(reg,k))
    return (d[y0-max(y0-pad,0):y1-max(y0-pad,0),x0-max(x0-pad,0):x1-max(x0-pad,0)]>th)
AY0,AY1,AX0,AX1=685,745,450,760
DB=(487,549,420,775)
def rd(n):
    cap.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=cap.read();return f
fa=rd(RA);ga=cv2.cvtColor(fa,cv2.COLOR_BGR2GRAY);REFA=(ga[AY0:AY1,AX0:AX1]<THR)
fd=rd(RD);gd=cv2.cvtColor(fd,cv2.COLOR_BGR2GRAY);REFD=lc(gd,DB,25,31)

def date_col(f,gray,m2):
    rows=[]
    for k in range(H7):
        rw=f[y7+k,705:733].astype(np.float32);mk=m2[k]
        if mk.sum()>=2:
            px=rw[mk]
            if CFG.get('mode')=='dev':
                bgc=np.median(rw[~mk],0) if (~mk).sum()>=2 else np.array([255,255,255],np.float32)
                dev=np.abs(px-bgc).sum(1);sel=px[dev>=np.percentile(dev,60)]
            else:
                sat=px.max(1)-px.min(1);sel=px[sat>=np.percentile(sat,65)]
            rows.append(np.median(sel,0))
        else:rows.append(None)
    last=None
    for k in range(len(rows)):
        if rows[k] is None:rows[k]=last
        else:last=rows[k]
    nxt=None
    for k in range(len(rows)-1,-1,-1):
        if rows[k] is None:rows[k]=nxt
        else:nxt=rows[k]
    col=np.array(rows,np.float32)
    for k in range(3):col[:,k]=cv2.GaussianBlur(col[:,k:k+1],(1,0),sigmaX=0.1,sigmaY=3)[:,0]
    if CFG.get('mode')=='light':
        pxa=f[y7:y7+H7,705:733][m2].astype(np.float32);brr=pxa.sum(1);col[:]=np.median(pxa[brr>=np.percentile(brr,80)],0)
    if CFG.get('mode')=='solid':
        pxa=f[y7:y7+H7,705:733][m2].astype(np.float32);brr=pxa.sum(1);col[:]=np.median(pxa[brr<=np.percentile(brr,20)],0)
    return col
EXT={}
if CFG.get('fade') and not CFG.get('gold'):
    ious={};ms={}
    capp=cv2.VideoCapture(IN);j=0
    while True:
        ok,ff_=capp.read()
        if not ok:break
        gg=cv2.cvtColor(ff_,cv2.COLOR_BGR2GRAY);mm=lc(gg,DB,25,31);uu=(mm|REFD).sum()
        ious[j]=(mm&REFD).sum()/uu if uu else 0;ms[j]=int(mm.sum());j+=1
    strict=[k for k in ious if ious[k]>CFG.get('dthr',0.5)]
    if strict:
        s0,s1=min(strict),max(strict)
        def colat(n):
            fr=rd(n);g_=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY);return date_col(fr,g_,lc(g_,(y7,y7+H7,705,733),25,31))
        C0,C1=colat(s0+8),colat(s1-8)
        refm=max(1,int(REFD.sum()))
        for k in range(1,6):
            if ious.get(s0-k,0)>0.1:EXT[s0-k]=(C0,min(1.0,ms[s0-k]/refm))
            if ious.get(s1+k,0)>0.1:EXT[s1+k]=(C1,min(1.0,ms[s1+k]/refm))
LM=None
if CFG.get('caption'):
    g0=cv2.cvtColor(rd(300),cv2.COLOR_BGR2GRAY)
    LM=np.zeros((H,W),np.uint8);LM[620:662,18:320]=lc(g0,(620,662,18,320),14,21).astype(np.uint8)*255
    LM=cv2.dilate(LM,np.ones((7,7),np.uint8))
cap.set(cv2.CAP_PROP_POS_FRAMES,0)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-an',OUT],stdin=subprocess.PIPE)
i=0;test={};fd_=[];fa_=[]
while True:
    ok,f=cap.read()
    if not ok:break
    if LM is not None:f=cv2.inpaint(f,LM,5,cv2.INPAINT_TELEA)
    gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    cur=(gray[AY0:AY1,AX0:AX1]<THR)
    uni=(cur|REFA).sum()
    if uni>0 and (cur&REFA).sum()/uni>0.55:
        fa_.append(i);f,okk=fix_aby(f,gray,THR);gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    dm=lc(gray,DB,25,31);u2=(dm|REFD).sum()
    if u2>0 and (dm&REFD).sum()/u2>CFG.get('dthr',0.5):
        m2=lc(gray,(y7,y7+H7,705,733),25,31)
        if m2.sum()>100:
            fd_.append(i)
            # per-row colour from the preceding '2' : pixels deviating most from local background
            rows=[]
            for k in range(H7):
                rw=f[y7+k,705:733].astype(np.float32);mk=m2[k]
                if mk.sum()>=2:
                    px=rw[mk]
                    if CFG.get('mode')=='dev':
                        bgc=np.median(rw[~mk],0) if (~mk).sum()>=2 else np.array([255,255,255],np.float32)
                        dev=np.abs(px-bgc).sum(1);sel=px[dev>=np.percentile(dev,60)]
                    else:
                        sat=px.max(1)-px.min(1);sel=px[sat>=np.percentile(sat,65)]
                    rows.append(np.median(sel,0))
                else:rows.append(None)
            last=None
            for k in range(len(rows)):
                if rows[k] is None:rows[k]=last
                else:last=rows[k]
            nxt=None
            for k in range(len(rows)-1,-1,-1):
                if rows[k] is None:rows[k]=nxt
                else:nxt=rows[k]
            col=np.array(rows,np.float32)
            if CFG.get('mode')=='light':
                pxa=f[y7:y7+H7,705:733][m2].astype(np.float32);brr=pxa.sum(1)
                col[:]=np.median(pxa[brr>=np.percentile(brr,80)],0)
            if CFG.get('mode')=='solid':
                pxa=f[y7:y7+H7,705:733][m2].astype(np.float32);brr=pxa.sum(1)
                col[:]=np.median(pxa[brr<=np.percentile(brr,20)],0)
            for k in range(3):col[:,k]=cv2.GaussianBlur(col[:,k:k+1],(1,0),sigmaX=0.1,sigmaY=3)[:,0]
            m=np.zeros(gray.shape,np.uint8);m[487:549,738:775]=255
            inp=cv2.inpaint(f,m,6,cv2.INPAINT_TELEA)
            out=inp.astype(np.float32)
            if CFG.get('gold'):
                px=f[y7:y7+H7,705:733][m2]
                bgt=px.astype(np.float32);sat=bgt.max(1)-bgt.min(1);br=bgt.sum(1)
                good=bgt[(sat>=np.percentile(sat,60))&(br>=np.percentile(br,50))]
                base=np.median(good,0)
                hh=A7.shape
                # dark outline / drop edge (1px right+down), like the original digits
                SHa=np.zeros(gray.shape,np.float32);SHa[y7+1:y7+1+hh[0],x7+1:x7+1+hh[1]]=A7
                # soft dark drop shadow (2px right+down), like the neighbouring digits
                SHd=np.zeros(gray.shape,np.float32);SHd[y7+2:y7+2+hh[0],x7+2:x7+2+hh[1]]=A7
                SHd=cv2.GaussianBlur(SHd,(0,0),1.0)*0.75
                out=out*(1-SHd[...,None])+np.array([20,40,60],np.float32)*SHd[...,None]
                SHa=cv2.GaussianBlur(SHa,(0,0),0.5)*1.0
                out=out*(1-SHa[...,None])+np.array([30,70,95],np.float32)*SHa[...,None]
                for k in range(H7):
                    t=k/(H7-1)
                    gl=1.0+0.30*np.exp(-((t-0.25)/0.13)**2)+0.10*np.exp(-((t-0.62)/0.06)**2)-0.22*t
                    # diagonal sheen: brighter band moving left->right
                    xs=np.arange(A7.shape[1])
                    sheen=1.0+0.24*np.exp(-(((xs/A7.shape[1])-(0.55-0.5*t))/0.18)**2)
                    c_=np.clip(base[None,:]*gl*sheen[:,None],0,255)
                    sl=out[y7+k,x7:x7+hh[1]]
                    out[y7+k,x7:x7+hh[1]]=sl*(1-A7[k][:,None])+c_*A7[k][:,None]
            else:
              for k in range(H7):
                sl=out[y7+k,x7:x7+A7.shape[1]]
                out[y7+k,x7:x7+A7.shape[1]]=sl*(1-A7[k][:,None])+col[k]*A7[k][:,None]
            f=out.clip(0,255).astype(np.uint8)
    if i in EXT and i not in fd_:
        col,alp=EXT[i];alp=max(alp,0.25)
        m=np.zeros(gray.shape,np.uint8);m[487:549,738:775]=255
        inp=cv2.inpaint(f,m,6,cv2.INPAINT_TELEA);out=inp.astype(np.float32)
        for k in range(H7):
            sl=out[y7+k,x7:x7+A7.shape[1]]
            out[y7+k,x7:x7+A7.shape[1]]=sl*(1-alp*A7[k][:,None])+col[k]*alp*A7[k][:,None]
        f=out.clip(0,255).astype(np.uint8);fd_.append(i)
    o=f.astype(np.float32);sl=o[py0:py0+ph,px0:px0+pw];o[py0:py0+ph,px0:px0+pw]=sl*(1-PAL)+PRGB*PAL
    f=o.clip(0,255).astype(np.uint8)
    if i in TESTS:cv2.imwrite(OUT.replace('.mp4',f'_f{i}.png'),f)
    ff.stdin.write(f.tobytes());i+=1
ff.stdin.close();ff.wait()
print(IN,'frames',i,'date',(fd_[0],fd_[-1],len(fd_)) if fd_ else None,'aby',(fa_[0],fa_[-1],len(fa_)) if fa_ else None)

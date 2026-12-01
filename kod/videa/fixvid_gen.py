import sys
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
FP='/usr/share/texmf/fonts/opentype/public/lm/lmroman10-regular.otf'
font=ImageFont.truetype(FP,400)
tmp=Image.new('L',(800,800),0);ImageDraw.Draw(tmp).text((100,100),'7',font=font,fill=255)
g7=tmp.crop(tmp.getbbox());H7=48;g7=g7.resize((round(g7.width*H7/g7.height),H7),Image.LANCZOS)
A7=cv2.GaussianBlur(cv2.dilate(np.array(g7),np.ones((3,3),np.uint8)).astype(np.float32)/255,(0,0),0.7)
x7=740;y7=508

def make_pill(lines,fill,border,txtc):
    from PIL import ImageFilter
    S=4;capH=27*S
    bb=ImageFont.truetype(FP,100).getbbox('H');sz=int(100*capH/(bb[3]-bb[1]));f=ImageFont.truetype(FP,sz)
    sp=int(capH*0.08)
    def tw(t):return int(sum(f.getlength(c) for c in t)+sp*(len(t)-1))
    W_=max(tw(t) for t in lines);padx=24*S;pady=18*S;gap=14*S
    h=2*pady+len(lines)*capH+(len(lines)-1)*gap;w=W_+2*padx;m=12*S
    img=Image.new('RGBA',(w+2*m,h+2*m),(0,0,0,0))
    sh=Image.new('L',img.size,0);ImageDraw.Draw(sh).rounded_rectangle((m,m+3*S,m+w,m+h+3*S),radius=26*S,fill=110)
    shadow=Image.new('RGBA',img.size,(0,0,0,0));shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(4*S)))
    img=Image.alpha_composite(img,shadow);d=ImageDraw.Draw(img)
    d.rounded_rectangle((m,m,m+w,m+h),radius=26*S,fill=fill,outline=border,width=2*S)
    b2=f.getbbox('H');y=m+pady
    for t in lines:
        x=m+(w-tw(t))//2
        for c in t:
            d.text((x,y-b2[1]),c,font=f,fill=txtc);x+=f.getlength(c)+sp
        y+=capH+gap
    img=img.resize((img.width//S,img.height//S),Image.LANCZOS)
    return np.array(img).astype(np.float32)
PILL=make_pill(["VIDEO IS","SPED UP"],tuple(map(int,sys.argv[3].split(",")))+(255,),tuple(map(int,sys.argv[4].split(",")))+(255,),tuple(map(int,sys.argv[5].split(",")))+(255,))
ph,pw=PILL.shape[:2];py0=598-ph//2;px0=168-pw//2
PAL=PILL[...,3:4]/255.0;PRGB=PILL[...,:3][...,::-1]

IN,OUT=sys.argv[1],sys.argv[2];F0,F1=int(sys.argv[6]),int(sys.argv[7]);TESTS=set(map(int,sys.argv[8].split(',')))
cap=cv2.VideoCapture(IN);W,H=1280,948
def lc(gray,box,th=18,k=31):
    y0,y1,x0,x1=box
    pad=40
    reg=gray[max(y0-pad,0):y1+pad,max(x0-pad,0):x1+pad]
    med=cv2.medianBlur(reg,k)
    d=cv2.absdiff(reg,med)
    return (d[y0-max(y0-pad,0):y1-max(y0-pad,0),x0-max(x0-pad,0):x1-max(x0-pad,0)]>th)
cap.set(cv2.CAP_PROP_POS_FRAMES,300);ok,f0=cap.read();cap.set(cv2.CAP_PROP_POS_FRAMES,0)
g0=cv2.cvtColor(f0,cv2.COLOR_BGR2GRAY)
LM=np.zeros((H,W),np.uint8);LM[575:625,20:310]=lc(g0,(575,625,20,310),14,21).astype(np.uint8)*255
LM=cv2.dilate(LM,np.ones((7,7),np.uint8))
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-an',OUT],stdin=subprocess.PIPE)
i=0;test={};fixed=[]
while True:
    ok,f=cap.read()
    if not ok:break
    f=cv2.inpaint(f,LM,5,cv2.INPAINT_TELEA)
    if F0<=i<=F1:
        gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        m2=lc(gray,(y7,y7+H7,705,733));m6=lc(gray,(498,568,734,778))
        if m2.sum()>150 and m6.sum()>400:
            fixed.append(i)
            rows=[]
            for k in range(H7):
                sel=f[y7+k,705:733][m2[k]]
                if len(sel)>=2:
                    sl_=sel.sum(1);sel=sel[sl_>=np.percentile(sl_,50)]
                rows.append(np.median(sel,0) if len(sel)>=1 else None)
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
            core=f[y7:y7+H7,705:733][gray[y7:y7+H7,705:733]>215]
            if len(core)>20:col[:]=np.median(core,0)
            m=np.zeros(gray.shape,np.uint8)
            m[501:563,738:773]=255
            inp=cv2.inpaint(f,m,6,cv2.INPAINT_TELEA)
            out=inp.astype(np.float32)
            AF=np.zeros(gray.shape,np.float32);AF[y7:y7+H7,x7:x7+A7.shape[1]]=A7
            SH=cv2.GaussianBlur(np.roll(np.roll(AF,2,0),2,1),(0,0),1.6)*0.5
            out*= (1-SH)[...,None]
            for k in range(H7):
                sl=out[y7+k,x7:x7+A7.shape[1]]
                out[y7+k,x7:x7+A7.shape[1]]=sl*(1-A7[k][:,None])+col[k]*A7[k][:,None]
            f=out.clip(0,255).astype(np.uint8)
    if i in TESTS:test[i]=f[470:640,380:800].copy()
    o=f.astype(np.float32);sl=o[py0:py0+ph,px0:px0+pw];o[py0:py0+ph,px0:px0+pw]=sl*(1-PAL)+PRGB*PAL
    f=o.clip(0,255).astype(np.uint8)
    ff.stdin.write(f.tobytes());i+=1
ff.stdin.close();ff.wait()
cv2.imwrite(OUT.replace('.mp4','_test.png'),np.vstack([test[k] for k in sorted(test)]))
print(IN,'frames',i,'fixed',(fixed[0],fixed[-1],len(fixed)) if fixed else None)

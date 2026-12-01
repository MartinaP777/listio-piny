import cv2,numpy as np,sys
sys.path.insert(0,'cz-in')
def am(g):
    reg=g[685:745,450:760];bg=cv2.medianBlur(reg,41);return (bg.astype(int)-reg.astype(int))>60
def dm(g):
    y0,y1,x0,x1=487,549,420,775;p=40
    reg=g[y0-p:y1+p,x0-p:x1+p];d=cv2.absdiff(reg,cv2.medianBlur(reg,31));return d[p:-p,p:-p]>25
def rd(v,n):
    c=cv2.VideoCapture(v);c.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=c.read();return cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
TA=am(rd('cz-in/4475462423.mp4',140));TD=dm(rd('cz-in/4475462423.mp4',230))
def iou(a,b):
    u=(a|b).sum();return (a&b).sum()/u if u else 0
def rng(l):
    if not l:return []
    r=[];s=p=l[0]
    for x in l[1:]:
        if x==p+1:p=x
        else:r.append((s,p));s=p=x
    r.append((s,p));return r
for o,n in [a.split('=') for a in sys.argv[1:]]:
    co=cv2.VideoCapture(o);cn=cv2.VideoCapture(n);i=0;md=[];ma=[]
    while True:
        a,fo=co.read();b,fn=cn.read()
        if not a or not b:break
        g=cv2.cvtColor(fo,cv2.COLOR_BGR2GRAY)
        if iou(dm(g),TD)>0.3:
            d=np.abs(fo[487:549,738:775].astype(int)-fn[487:549,738:775].astype(int)).mean()
            if d<4:md.append(i)
        if iou(am(g),TA)>0.3:
            d=np.abs(fo[690:735,500:560].astype(int)-fn[690:735,500:560].astype(int)).mean()
            if d<1.0:ma.append(i)
        i+=1
    print(o,'missed date',rng(md),'missed aby',rng(ma),flush=True)

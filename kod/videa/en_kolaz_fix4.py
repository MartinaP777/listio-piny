import cv2,sys,os,re,multiprocessing as mp
W='L-work/'
def match(g,sg,ws,region=None):
    x0,y0=0,0
    if region: x0,y0,x1,y1=region; g=g[y0:y1,x0:x1]
    best=None
    for w in ws:
        h=int(round(w*1920/1080))
        if h>g.shape[0] or w>g.shape[1]: continue
        r=cv2.matchTemplate(g,cv2.resize(sg,(w,h),interpolation=cv2.INTER_AREA),cv2.TM_CCOEFF_NORMED)
        _,mx,_,l=cv2.minMaxLoc(r)
        if best is None or mx>best[0]: best=(mx,x0+l[0],y0+l[1],w,h)
    return best
def proc(n):
    v=re.search(r'm-(v\d+)-',n).group(1)
    img=cv2.imread(W+n+'.jpg');g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    s4=cv2.imread(W+f's-{v}-p4.png');s8=cv2.imread(W+f's-{v}-p8.png')
    g4=cv2.cvtColor(s4,cv2.COLOR_BGR2GRAY);g8=cv2.cvtColor(s8,cv2.COLOR_BGR2GRAY)
    sm=cv2.resize(g,None,fx=0.25,fy=0.25,interpolation=cv2.INTER_AREA)
    c=match(sm,g4,range(60,280,4));_,x,y,w,h=c;x,y,w=x*4,y*4,w*4
    d=match(g,g4,range(w-10,w+11,2),(max(0,x-20),max(0,y-20),x+w+60,y+int(w*1.78)+60))
    _,x,y,w,h=d
    r=match(g,g8,range(w-14,w+15,2),(0,y+int(h*0.85),g.shape[1],min(g.shape[0],y+2*h+200)))
    out=[]
    for s,m in ((s4,d),(s8,r)):
        if m is None: continue
        sc,xx,yy,ww,hh=m
        t=cv2.resize(s,(ww,hh),interpolation=cv2.INTER_AREA)
        x1,x2=int(ww*.06),int(ww*.94);y1,y2=int(hh*.12),int(hh*.88)
        img[yy+y1:yy+y2,xx+x1:xx+x2]=t[y1:y2,x1:x2];out.append((round(sc,3),xx,yy,ww))
    cv2.imwrite('L-EN/'+n+'.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,95])
    return n,out
if __name__=='__main__':
    with mp.Pool(4) as P:
        for r in P.imap_unordered(proc,sys.argv[1].split(',')): print(r,flush=True)

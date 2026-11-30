import cv2, numpy as np, sys
SRC='/mnt/user-data/uploads/Downloads/L-EN/'
def load(n): return cv2.imread(SRC+n)
def tmask(img, box, thr=14, k=17):
    x0,y0,x1,y1=box
    c=img[y0:y1,x0:x1]; g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    return bh
def bbox(m,thr):
    b=(m>thr).astype(np.uint8)
    j=cv2.dilate(b,cv2.getStructuringElement(cv2.MORPH_RECT,(41,5)))
    n,lab,st,_=cv2.connectedComponentsWithStats(j)
    best=max(range(1,n),key=lambda i:st[i,4])
    comp=(lab==best)&(b>0)
    ys,xs=np.where(comp)
    return xs.min(),ys.min(),xs.max(),ys.max()
def replace(tgt, don, tbox, dbox, thr_t=14, thr_d=14, align='center', dcols=None, k=17):
    """tgt/don full images; tbox/dbox search bands (x0,y0,x1,y1). Remove text in tgt band, paste donor text, centered."""
    mt=tmask(tgt,tbox,k=k); md=tmask(don,dbox,k=k)
    if dcols: md[:,:dcols[0]]=0; md[:,dcols[1]:]=0
    bt=bbox(mt,thr_t); bd=bbox(md,thr_d)
    # old text mask dilated
    old=(mt>thr_t*0.6).astype(np.uint8)*255
    ko=np.zeros_like(old); ko[max(bt[1]-6,0):bt[3]+7,max(bt[0]-6,0):bt[2]+7]=1; old=old*ko
    old=cv2.dilate(old,np.ones((5,5),np.uint8),iterations=2)
    x0,y0,x1,y1=tbox
    crop=tgt[y0:y1,x0:x1].copy()
    inp=cv2.inpaint(crop,old,5,cv2.INPAINT_TELEA)
    # donor soft alpha
    a=np.clip((md.astype(np.float32)-thr_d*0.5)/(thr_d*2.0),0,1)
    keep=np.zeros_like(a); keep[max(bd[1]-4,0):bd[3]+5,max(bd[0]-4,0):bd[2]+5]=1; a=a*keep
    dx0,dy0,dx1,dy1=dbox
    dcrop=don[dy0:dy1,dx0:dx1]
    # shift donor so bbox centres coincide
    cxt=(bt[0]+bt[2])/2; cyt=(bt[1]+bt[3])/2
    cxd=(bd[0]+bd[2])/2; cyd=(bd[1]+bd[3])/2
    M=np.float32([[1,0,cxt-cxd],[0,1,cyt-cyd]])
    h,w=inp.shape[:2]
    a2=cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_CUBIC,borderValue=0)
    d2=cv2.warpAffine(dcrop,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    out=inp.astype(np.float32)*(1-a2[...,None])+d2.astype(np.float32)*a2[...,None]
    res=tgt.copy(); res[y0:y1,x0:x1]=np.clip(out,0,255).astype(np.uint8)
    return res,bt,bd

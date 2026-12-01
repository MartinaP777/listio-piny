import cv2,numpy as np
AY0,AY1,AX0,AX1=685,745,450,760
SPLIT=519;SHL=6;SHR=-6
def fix_aby(f,gray,thr=175):
    H,W=gray.shape
    sub=(gray[AY0:AY1,AX0:AX1]<thr).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(sub,connectivity=8)
    # component containing j: the one with bbox x range covering 505..540 and starting near x=501
    jl=None;yl=None
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if a<20:continue
        if abs(x+AX0-501)<=3 and h>=30 and w>=40:jl=k
        if abs(x+AX0-484)<=3 and h>=20 and w<=30 and x+w+AX0<=512:yl=k
    if jl is None:return f,False
    J=np.zeros_like(sub)
    ys,xs=np.where(lab==jl)
    for y,x in zip(ys,xs):
        ay=y+AY0;ax=x+AX0
        lim=523.0-0.68*(ay-705)
        if ax<=lim or (ay>=719 and ax<=531):J[y,x]=1
    # dot of j (small comp near x 521-526,y 699-703)
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if a<=12 and 519<=x+AX0<=527 and 697<=y+AY0<=704:J[lab==k]=1
    J=cv2.dilate(J,np.ones((3,3),np.uint8))
    if yl is not None:
        Y=cv2.dilate((lab==yl).astype(np.uint8),np.ones((3,3),np.uint8))
        J[Y>0]=0
    dm=cv2.dilate((gray[AY0:AY1,AX0:AX1]<215).astype(np.uint8),np.ones((5,5),np.uint8))
    full=np.zeros((H,W),np.uint8);full[AY0:AY1,AX0:AX1]=dm
    bg=cv2.inpaint(f,full,7,cv2.INPAINT_TELEA)
    R=np.minimum((f.astype(np.float32)+1)/(bg.astype(np.float32)+1),1.0)
    Jf=np.zeros((H,W),np.uint8);Jf[AY0:AY1,AX0:AX1]=J
    R[Jf>0]=1.0
    R2=np.ones_like(R)
    for x in range(AX0,AX1):
        nx=x+(SHL if x<SPLIT else SHR)
        R2[AY0:AY1,nx]=np.minimum(R2[AY0:AY1,nx],R[AY0:AY1,x])
    return (bg.astype(np.float32)*R2).clip(0,255).astype(np.uint8),True

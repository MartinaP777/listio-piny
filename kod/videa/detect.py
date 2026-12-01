import sys,cv2,numpy as np
def lc(gray,box,th=18,k=31):
    y0,y1,x0,x1=box;pad=40
    reg=gray[max(y0-pad,0):y1+pad,max(x0-pad,0):x1+pad]
    d=cv2.absdiff(reg,cv2.medianBlur(reg,k))
    return d[y0-max(y0-pad,0):y1-max(y0-pad,0),x0-max(x0-pad,0):x1-max(x0-pad,0)]>th
cap=cv2.VideoCapture(sys.argv[1]);i=0;hits=[]
while True:
    ok,f=cap.read()
    if not ok:break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    a=lc(g,(508,556,705,733)).sum();b=lc(g,(498,568,734,778)).sum()
    if a>150 and b>400:hits.append(i)
    i+=1
# ranges
r=[];s=None;p=None
for h in hits:
    if s is None:s=p=h
    elif h==p+1:p=h
    else:r.append((s,p));s=p=h
if s is not None:r.append((s,p))
print(sys.argv[1],i,r)

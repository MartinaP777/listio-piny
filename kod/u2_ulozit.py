# python3 kod/u2_ulozit.py <bundle.bin> <slozka>  – rozdělí balík (strany mockupu 1–7) na foto2–7 + foto8-ruka
import sys,os
d=open(sys.argv[1],'rb').read();i=d.index(b'\n');L=[int(x) for x in d[:i].split(b',')];p=i+1;o=sys.argv[2];os.makedirs(o,exist_ok=True)
names=['foto8-ruka','foto2','foto3','foto4','foto5','foto6','foto7']
for n,l in zip(names,L): open(f'{o}/{n}.jpg','wb').write(d[p:p+l]);p+=l

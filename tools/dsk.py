import sys,struct,os
d=open(sys.argv[1],'rb').read(); out=sys.argv[2]
T=3253; print('size',len(d),'tracks',len(d)/T)
secs={}
for t in range(len(d)//T):
    b=d[t*T:(t+1)*T]; i=0; cur=None
    while i<len(b)-6:
        if b[i]==0xfe and b[i+4]==1 and (i<1 or b[i-1]==0): cur=(b[i+1],b[i+2],b[i+3]); i+=7; continue
        if b[i] in(0xfb,0xf8) and cur and b[i-1]==0:
            secs.setdefault((t//40,)+cur,b[i+1:i+257]); cur=None; i+=259; continue
        i+=1
print('sectors',len(secs))
ks=sorted(secs); print(ks[:12],ks[-3:])
img={}
for (ph,tr,sd,s),v in secs.items():
    n=(tr*9+s) if ph==0 else (360+(39-tr)*9+s)
    img.setdefault(n,v)
v=img[0]; print('vol',v[:10],'total',struct.unpack('>H',v[10:12])[0],v[12:20].hex())
g=lambda n:img.get(n) or b'\0'*256
open(out+'/sectors.dsk','wb').write(b''.join(g(n) for n in range(max(img)+1)))
for k in range(0,256,2):
    p=struct.unpack('>H',g(1)[k:k+2])[0]
    if not p: break
    f=g(p); name=f[:10].decode('latin1').strip(); fl=f[12]; n=struct.unpack('>H',f[14:16])[0]; eof=f[16]; rl=f[17]
    L=[];last=-1
    for c in range(28,256,3):
        a,b2,c2=f[c:c+3]; st=a|((b2&15)<<8); of=(b2>>4)|(c2<<4)
        if not(a or b2 or c2): break
        for q in range(of-last): L.append(st+q)
        last=of
    data=b''.join(g(x) for x in L); miss=[x for x in L if x not in img]
    if fl&1 and eof: data=data[:-256+eof]
    typ='PROGRAM' if fl&1 else ('INT' if fl&2 else 'DIS')+('/VAR' if fl&0x80 else '/FIX')+str(rl)
    print(f'{name:11}{typ:12} fl={fl:02x} sectors={n} got={len(L)} bytes={len(data)} missing={miss[:5]} head={data[:16].hex(" ")}')
    open(out+'/'+name.replace('/','_'),'wb').write(data)

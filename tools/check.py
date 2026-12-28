"""Show how build/ (made by build.bat) differs from the original 2.12 and write a PC99-format disk, build/XBII-pc99.dsk.
Differences are normal after 2.12. With --exact any difference is an error."""
import os,sys,struct
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..'); T=3253
rd=lambda *p:open(os.path.join(R,*p),'rb').read()
def disk(f):
    img=bytearray(rd('base','XBII212.DSK')); pos={}
    for t in range(len(img)//T):
        i=t*T; e=i+T; cur=None
        while i<e-6:
            if img[i]==0xFE and img[i+4]==1 and img[i-1]==0: cur=(img[i+1],img[i+3]); i+=7; continue
            if img[i]==0xFB and cur and img[i-1]==0:
                tr,s=cur; pos[tr*9+s if t<40 else 360+(39-tr)*9+s]=i+1; cur=None; i+=259; continue
            i+=1
    get=lambda n:img[pos[n]:pos[n]+256]; done=set()
    for p in struct.unpack('>127H',bytes(get(1)[:254])):
        if not p: break
        fd=get(p); name=fd[:10].decode('latin1').strip()
        if name not in f: continue
        d=f[name]; secs=[]; last=-1
        for c in range(28,256,3):
            a,b,g=fd[c:c+3]
            if not(a or b or g): break
            st=a|(b&15)<<8; of=b>>4|g<<4; secs+=[st+q for q in range(of-last)]; last=of
        for i,s in enumerate(secs):
            n=d[i*256:i*256+256]; q=pos[s]
            if img[q:q+len(n)]!=n: img[q:q+len(n)]=n; img[q+256:q+258]=b'\xf7\xf7'
        done.add(name)
    if done!=set(f): sys.exit('not on disk: %s'%(set(f)-done))
    return bytes(img)
if __name__=='__main__':
    ok=True; f={n:rd('build',n) for n in ['128KOS']+['XBII%d'%i for i in range(1,8)]}
    for n,d in f.items():
        o=rd('files-2.12',n); ok&=o==d
        print('%-7s %5d bytes  %s'%(n,len(d),'IDENTICAL' if o==d else '%d bytes differ'%sum(x!=y for x,y in zip(o,d))))
    img=disk(f); open(os.path.join(R,'build','XBII-pc99.dsk'),'wb').write(img); same=img==rd('base','XBII212.DSK'); ok&=same
    print('PC99 disk image ','IDENTICAL' if same else 'differs'); sys.exit('--exact' in sys.argv and not ok)

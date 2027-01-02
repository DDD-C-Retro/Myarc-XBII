"""Boot original and rebuilt disks in MAME (hidden), type a BASIC program, compare screens.
A difference inside one character cell is the blinking cursor and is accepted. Usage: boottest.py [other.dsk ...]
The SAMS version is tested, too, if "build.bat sams" has made it."""
import subprocess,sys,os,shutil,glob,zlib,struct
H=os.path.dirname(os.path.abspath(__file__)); MAME=os.environ.get('MAME','D:/Mame/mame.exe')
D={'original':H+'/../base/XBII212.DSK','rebuilt':H+'/../build/XBII.dsk'}
for p in sys.argv[1:]: D[os.path.splitext(os.path.basename(p))[0]]=p
S=H+'/../build/sams/XBSAMS.dsk'
if os.path.exists(S): D['sams']=S
P={}
for n,p in D.items():
    o=H+'/run/'+n; os.makedirs(o,exist_ok=True)
    for f in glob.glob(o+'/ti99_4a/*.png'): os.remove(f)
    # the version number on the title line is the only difference that is expected, so the original gets the new one, too
    open(o+'/disk.dsk','wb').write(open(p,'rb').read().replace(b'MYARC BASIC V2.12',b'MYARC BASIC V3.02').replace(b'V3.02 SAMS ED',b'V3.02        '))
    a=[MAME,'ti99_4a','-rompath',H+'/roms','-cfg_directory',o,'-nvram_directory',o,'-snapshot_directory',o,'-video','none','-sound','none','-nothrottle','-skip_gameinfo','-natural','-ioport','peb','-ioport:peb:slot2','samsmem' if n=='sams' else 'myarcmem','-ioport:peb:slot8','tifdc','-cart',H+('/superspace-ram.rpk' if n=='sams' else '/supersp2myxbii.rpk'),'-flop1',o+'/disk.dsk','-autoboot_script',H+'/boot.lua','-autoboot_delay','0']
    P[n]=subprocess.Popen(a,env=dict(os.environ,BT_SAMS='1' if n=='sams' else ''),cwd=os.path.dirname(MAME),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def png(p):
    """Decode an 8-bit PNG: width, height, bytes per pixel, rows."""
    d=open(p,'rb').read(); i=8; z=b''
    while i<len(d):
        n,=struct.unpack('>I',d[i:i+4]); t=d[i+4:i+8]; c=d[i+8:i+8+n]; i+=12+n
        if t==b'IHDR': w,h,_,ct=struct.unpack('>IIBB',c[:10])
        if t==b'IDAT': z+=c
    z=zlib.decompress(z); q={2:3,6:4,3:1,0:1}[ct]; s=w*q; prev=bytes(s); R=[]
    for y in range(h):
        f=z[y*(s+1)]; r=bytearray(z[y*(s+1)+1:(y+1)*(s+1)])
        for x in range(s):
            a=r[x-q] if x>=q else 0; b=prev[x]; c=prev[x-q] if x>=q else 0; e=a+b-c
            r[x]=(r[x]+[0,a,b,(a+b)//2,min((a,b,c),key=lambda v:abs(e-v))][f])&255
        R.append(r); prev=r
    return w,h,q,R
def compare(f,g):
    a,b=png(f),png(g)
    if a[:3]!=b[:3]: return 'different size'
    P=[(x//a[2],y) for y in range(a[1]) for x in range(a[0]*a[2]) if a[3][y][x]!=b[3][y][x]]
    if not P: return 'same'
    X=[p[0] for p in P]; Y=[p[1] for p in P]
    return 'same except cursor' if max(X)-min(X)<8 and max(Y)-min(Y)<8 else 'DIFFERENT in x %d-%d, y %d-%d'%(min(X),max(X),min(Y),max(Y))
F={}
for n,p in P.items(): p.wait(110); F[n]=sorted(glob.glob(H+'/run/'+n+'/ti99_4a/*.png'))
ok=len(F['original'])==4
for n in F:
    if n=='original': continue
    r=[compare(a,b) for a,b in zip(F['original'],F[n])]; print(n,r); ok&=len(F[n])==4 and all(x.startswith('same') for x in r)
print('PASS' if ok else 'FAIL'); sys.exit(not ok)

"""Run BASIC feature scripts on the original 2.12 disk and on the new build, and compare the screens.
Usage: featuretest.py [--sams] [--redo] [--show] [names...]   (two MAMEs at a time; original results are kept in run/)
--compare runs nothing: it only compares the results that are in run/. --redo runs the original again, --accept records the new screens as NAME.expect, only for scripts that already have
that file: those test things that work differently from 2.12 on purpose, and are compared with it instead.
 Scripts with a line #speech run with a speech synthesizer. The words and the data it is told to speak are compared, too.
 MAME sometimes (about 1 of 15,000 reads) gives the status of the synthesizer (>60) instead of a byte of its ROM. A word
 then becomes UHOH or is spelled. If only that is different, look whether it still happens after another small change.
 A line "#disk locked NAME" puts a write-protected DISPLAY VARIABLE 80 file with two records on the disk, and
 "#disk free N" leaves only N free sectors.
 Scripts with a line #serial run with a TI RS232 card. serialpeer.py is the device on RS232/1, a second one that only
 listens is on RS232/2, and PIO writes to a file. What the three get is compared, too.
--sams tests the SAMS version instead ("build.bat sams"): with a SAMS card, a cartridge that has only RAM, and started
from TI BASIC. Its files are on the disk in drive 2; that in drive 1 is the same as for the Myarc version.
 serbreak has a file of its own for the SAMS version (NAME.sams.expect): CLEAR is held down, and it repeats a little faster there.
 --show prints the new build's last screen of every script."""
import subprocess,sys,os,shutil,glob,atexit,time
from serialpeer import Peer,show
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); MAME=os.environ.get('MAME','D:/Mame/mame.exe')
a=sys.argv[1:]; names=[x for x in a if x[0]!='-'] or sorted(os.path.basename(f)[:-4] for f in glob.glob(H+'/features/*.bas'))
D={'original':H+'/../base/XBII212.DSK','new':H+'/../build/XBII.dsk'}; P=[]; PEER={}; SAMS='--sams' in a; NEW='sams' if SAMS else 'new'; D['sams']=D['new']; atexit.register(lambda:[p.kill() for p,*_ in P if p.poll() is None])
# SAVE pads the last sector of a program with whatever cartridge RAM holds, so that sector buffer may differ
# and the disk controller saves its caller's return address at >3EE9, which changes when cartridge code moves
IGNORE={'save':range(0x3900,0x3A00),'asm':range(0x3EE9,0x3EEB)}
def prepare(disk,script):
    L=[l.split() for l in script.split('\n') if l.startswith('#disk ')]
    if not L: return
    d=bytearray(open(disk,'rb').read()); total=d[10]*256+d[11]
    free=lambda:[s for s in range(2,total) if not d[0x38+s//8]>>(s%8)&1]
    def take(s): d[0x38+s//8]|=1<<(s%8); return s
    for l in L:
        if l[1]=='locked':
            f=take(free()[0]); s=take(free()[-1]); n=l[2].ljust(10).encode(); h=bytearray(256)
            h[:10]=n; h[12]=0x88; h[13]=3; h[15]=1; h[17]=80; h[18]=1; h[28]=s&255; h[29]=s>>8
            x=b''.join(bytes([len(r)])+r for r in (b'LOCKED ONE',b'LOCKED TWO')); h[16]=len(x); d[f*256:f*256+256]=h; d[s*256:s*256+256]=(x+b'\xff').ljust(256,b'\0')
            I=[int.from_bytes(d[256+i:258+i],'big') for i in range(0,256,2)]; I=sorted([i for i in I if i]+[f],key=lambda i:bytes(d[i*256:i*256+10]))
            d[256:512]=b''.join(i.to_bytes(2,'big') for i in I).ljust(256,b'\0')
        if l[1]=='free':
            for s in free()[int(l[2]):]: take(s)
    open(disk,'wb').write(d)
R=lambda v,n:H+'/run/ft-%s-%s'%(v,n)
def start(v,n):
    o=R(v,n); os.makedirs(o,exist_ok=True); shutil.copy(D[v],o+'/disk.dsk')
    # only an image of plain sectors can be prepared; that of 2.12 has whole tracks
    if v=='original' and '\n#disk ' in '\n'+open(H+'/features/'+n+'.bas').read(): shutil.copyfile(H+'/../base/XBII212-sectors.dsk',o+'/disk.dsk')
    if os.path.exists(o+'/out.txt'): os.remove(o+'/out.txt')
    env=dict(os.environ,FT_OUT=o+'/out.txt',FT_BAS=H+'/features/'+n+'.bas'); shutil.copy(env['FT_BAS'],o+'/script.bas'); prepare(o+'/disk.dsk',open(env['FT_BAS']).read())
    peb=['-ioport','peb','-ioport:peb:slot2','samsmem' if v=='sams' else 'myarcmem','-ioport:peb:slot8','tifdc']
    if v=='sams': env['FT_SAMS']=H+'/../build/sams'; shutil.copy(H+'/../build/sams/XBSAMS.dsk',o+'/sams.dsk')
    if '#speech' in open(env['FT_BAS']).read(): env['FT_SPEECH']='1'; peb=['-ioport','speechsyn']+[x.replace('-ioport','-ioport:speechsyn:extport') for x in peb]
    ser=[]
    if '#serial' in open(env['FT_BAS']).read().split('\n'):
        PEER[v,n]=[Peer(open(env['FT_BAS']).read(),i==0) for i in range(4)]; open(o+'/pio.txt','wb').close(); peb+=['-ioport:peb:slot6','tirs232']
        ser=['-serl1','socket.localhost:%d'%PEER[v,n][0].port,'-serl2','socket.localhost:%d'%PEER[v,n][1].port,'-parl',o+'/pio.txt']
        if '#serial 2' in open(env['FT_BAS']).read().split('\n'):
            # a second card, with its switch at CRU address >1500: RS232/3 and RS232/4
            peb+=['-ioport:peb:slot7','tirs232']; ser[ser.index('-parl')]='-parl1'; ser+=['-parl2',o+'/pio2.txt','-serl3','socket.localhost:%d'%PEER[v,n][2].port,'-serl4','socket.localhost:%d'%PEER[v,n][3].port]
            open(o+'/pio2.txt','wb').close(); open(o+'/ti99_4a.cfg','w').write('<?xml version="1.0"?><mameconfig version="10"><system name="ti99_4a"><input><port tag=":ioport:peb:slot7:tirs232:CRURS232" type="DIPSWITCH" mask="1" defvalue="0" value="1"/></input></system></mameconfig>')
    p=subprocess.Popen([MAME,'ti99_4a','-rompath',H+'/roms','-cfg_directory',o,'-nvram_directory',o,'-snapshot_directory',o,'-video','none','-sound','none','-nothrottle','-skip_gameinfo','-natural',*peb,'-cart',H+('/superspace-ram.rpk' if v=='sams' else '/supersp2myxbii.rpk'),*(['-flop2',o+'/sams.dsk'] if v=='sams' else []),'-flop1',o+'/disk.dsk',*ser,'-autoboot_script',H+'/feature.lua','-autoboot_delay','0'],cwd=os.path.dirname(MAME),env=env,stdout=open(o+'/log.txt','w'),stderr=subprocess.STDOUT)
    P.append((p,v,n,time.time()))
same=lambda n:os.path.exists(R('original',n)+'/out.txt') and os.path.getsize(R('original',n)+'/out.txt') and open(R('original',n)+'/script.bas').read()==open(H+'/features/'+n+'.bas').read()
# NAME.sams.expect is for the SAMS version, where its speed changes the screens
X=lambda n:H+'/features/'+n+('.sams.expect' if SAMS and os.path.exists(H+'/features/'+n+'.sams.expect') else '.expect')
jobs=[('original',n) for n in names if not os.path.exists(X(n)) and ('--redo' in a or not same(n))]+[(NEW,n) for n in names]
if '--compare' in a: jobs=[]
LATE=set()  # runs that were stopped: their screens are not complete
while jobs or any(p.poll() is None for p,*_ in P):
    for p,v,n,t in P:
        # stopped only when it saves no new screen for 400 seconds: a busy PC may just be slow
        try: t=max(t,os.path.getmtime(R(v,n)+'/out.txt'))
        except OSError: pass
        if p.poll() is None and time.time()-t>400: p.kill(); p.wait(); print(v,n,'TIMEOUT'); LATE.add((v,n))
    while jobs and sum(p.poll() is None for p,*_ in P)<2: start(*jobs.pop(0))
    time.sleep(.3)
for (v,n),q in PEER.items():
    pio=open(R(v,n)+'/pio.txt','rb').read(); p2=R(v,n)+'/pio2.txt'; pio2=open(p2,'rb').read() if os.path.exists(p2) else b''; open(R(v,n)+'/serial.txt','w',newline='\n').write(''.join('RS232/%d\n%s\n'%(i+1,show(p.data)) for i,p in enumerate(q) if i<2 or p.data)+'PIO\n%s\n'%show(pio)+('PIO/2\n%s\n'%show(pio2) if pio2 else ''))
    open(R(v,n)+'/settings.txt','w').write('\n'.join(q[0].log))
# the title line of the original says V2.12, that of the new build V3.01: that is no difference (text on the screen has 96 added)
TITLE=[(b'BASIC V2.12',b'BASIC V3.01')]; TITLE+=[tuple(bytes(c+96 for c in t) for t in TITLE[0])]
def title(x):
    for a,b in TITLE: x=x.replace(a,b)
    return x
def plain(x):
    # the title line of the SAMS version says so; that is no difference
    for i in (0,96): x=x.replace(bytes(c+i for c in b'V3.01 SAMS ED'),bytes(c+i for c in b'V3.01        '))
    return x
def load(v,n):
    r=[]
    for l in open(R(v,n)+'/out.txt'):
        if '\t' in l and l[:5]!='SAID\t': k,x=l.rstrip('\n').split('\t'); r.append((k,title(bytes.fromhex(x)) if v=='original' else plain(bytes.fromhex(x))))
    return r
def said(v,n): return ''.join(' '.join(e.split(' ')[1:])+'\n' for l in open(R(v,n)+'/out.txt') if l[:5]=='SAID\t' for e in l[5:].rstrip('\n').split(',') if 'RESET' not in e)
def serial(v,n):
    f=R(v,n)+'/serial.txt'; return open(f).read() if '#serial' in open(H+'/features/'+n+'.bas').read().split('\n') and os.path.exists(f) else ''
def text(x,w=32): return '\n'.join(''.join(chr(c-96) if 128<=c<224 else '_' if c in(30,126) else chr(c) if 32<=c<127 else '.' for c in x[i:i+w]).rstrip() for i in range(0,768,w))
# variables between the code of bank 3, each written on purpose: by ACCEPT, the screen reader, FOR, INPUT, a line error, a system call
VARS=['SCREENTEXT_DATA_C280','SCREENTEXT_DATA_C282','PARSE_SKIPPED_FOR_COUNT','PARSE_FOR_STACK_TOP','FILEIO_DATA_200C','EDITOR_DATA_C4F8',
  'SUBPROGRAM_DATA_DEB4','SUBPROGRAM_DATA_DEB6']
def changed(n):
    l=[l for l in open(R(NEW,n)+'/out.txt') if l[:5]=='CODE ']
    if not l: return 'no result'
    if 'same' in l[0]: return ''
    ok=set()
    for x in open(H+'/../build/sams/xbii.lst',errors='replace'):
        w=x.split()
        if len(w)>1 and w[0].rstrip('.') in VARS and w[1][0]=='>': v=int(w[1][1:],16); ok|={v,v+1}
    b=l[0].split(': ')[1].split(); return '' if len(b)<20 and all(int(x,16) in ok for x in b) else l[0].strip()
bad=0
for n in names:
    # feature.lua compares the code of the interpreter in the SAMS version with the files; only these variables may differ
    if SAMS and (n0:=changed(n)): print('%-9s THE CODE OF THE INTERPRETER HAS CHANGED, or was not checked: %s'%(n,n0)); bad+=1
    if ('original',n) in LATE or (NEW,n) in LATE:
        print('%-9s NOT FINISHED'%n); bad+=1
        if ('original',n) in LATE: open(R('original',n)+'/script.bas','w').close()  # so that it runs again next time
        continue
    if os.path.exists(X(n)):
        q='\n'.join('== %s\n%s'%(k,text(y)) for k,y in load(NEW,n))+'\n'+said(NEW,n)+serial(NEW,n)
        if '--accept' in a: open(X(n),'w',newline='\n').write(q)
        nc=lambda t:[l.rstrip('_') for l in t.split('\n')]; ok=nc(q)==nc(open(X(n)).read());  # a blinking cursor may be on or off
        bad+=not ok; print('%-9s %s'%(n,'as expected' if ok else 'NOT AS EXPECTED: compare with --show'))
        if '--show' in a: print(q)
        continue
    o,q=load('original',n),load(NEW,n); d=[]
    if said('original',n)!=said(NEW,n): d+=['spoken by 2.12:',said('original',n),'spoken now:',said(NEW,n)]
    if serial('original',n)!=serial(NEW,n): d+=['sent by 2.12:']+serial('original',n).split('\n')+['sent now:']+serial(NEW,n).split('\n')
    if len(o)!=len(q): d.append('different number of screens %d %d'%(len(o),len(q)))
    # the loader leaves the XB II files themselves in video memory; those bytes may differ
    x0,y0=o[0][1],q[0][1]; F=[i for i in range(960,0x4000) if x0[i]!=y0[i]]
    for (k,x),(_,y) in zip(o,q):
        left={i for i in F if x[i]==x0[i] and y[i]==y0[i]}
        e=[i for i in range(0x4000) if x[i]!=y[i] and i not in left and i not in IGNORE.get(n,()) and not(i<960 and {x[i],y[i]} in ({30,32},{126,128}))]
        s=[i for i in e if i<960]
        if s: d.append('after %r: screen differs at %s'%(k,['%04X'%i for i in s[:6]])); d+=[text(x),'-- new --',text(y)] if len(d)<3 else []
        elif e: d.append('after %r: video memory differs in %d bytes from %04X to %04X'%(k,len(e),e[0],e[-1]))
    print('%-9s %2d screens  %s'%(n,len(o),'DIFFERENT' if d else 'same')); bad+=bool(d)
    for l in d[:12]: print('  ',l)
    if '--show' in a: print('\n'.join('== %s\n%s'%(k,text(y)) for k,y in q)+'\n'+serial(NEW,n))
print('FAIL' if bad else 'PASS'); sys.exit(bad>0)

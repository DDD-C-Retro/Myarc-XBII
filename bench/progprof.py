"""Self time per routine from program.py --profile on the current build. Usage: progprof.py TAG [kroak]
NAMEFIND runs in bank 1 while the current-bank word still says 3, so its addresses are looked up in bank 1. A program
that opens files has a little FILEIO time counted there, too."""
import sys,os,re,bisect,collections
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/..'
SK={'bank1':1,'bank2':2,'bank3lo':3,'bank3hi':3,'cart':0,'loader':0}; MOD={}; seg=0
for l in open(A+'/src/main.a99'):
    m=re.match(r'\* --- Segment (\w+)',l); c=re.match(r'\s+COPY "(.+?)"',l)
    if m: seg=SK[m[1]]
    if c: MOD[c[1]]=seg
R={0:[],1:[],2:[],3:[]}; k=None; mod=''; pend=None; names=set()
for f in MOD:
    for l in open(A+'/src/'+f):
        m=re.match(r'\* --- (\w+)',l)
        if m: names.add(m[1])
for l in open(A+'/build/xbii.lst',errors='replace'):
    m=re.match(r'\s+\*{4} \*{4}\s+> (\S+\.a99)',l)
    if m: k=MOD.get(m[1]); mod=m[1]; continue
    m=re.match(r'\d{4}\s+([A-Z]\w+)\s*$',l)
    if m and m[1] in names: pend=m[1]
    m=re.match(r'\d{4} ([0-9A-F]{4}) ',l)
    if m and pend and k is not None: R[k].append((int(m[1],16),pend)); pend=None
for r in R.values(): r.sort()
NF=[a for a,n in R[1] if n.startswith('NAMEFIND')]; NF=(min(NF),[a for a,n in R[1] if a>max(NF)][0])   # address range of the name search
def where(a):
    b=a>>16; a&=0xffff
    if a<0x2000: return 'console ROM %04X'%(a&0xff00)
    if b==3 and NF[0]<=a<NF[1]: b=1
    r=R[b if a<0x4000 else 0 if a<0x8000 else 3]; i=bisect.bisect(r,(a,'~'))-1
    return r[i][1] if i>=0 else '%X'%a
D={}; g=0
for l in open(H+'/run/program-%s/result.txt'%sys.argv[1]):
    p=l.split()
    if p[0]=='SECTION': g=int(p[1]); D[g]=collections.Counter()
    elif p[0]!='LINE': D[g][where(int(p[0],16))]+=float(p[1])
T=['','logo','sine wave','moving lines + sprites','graphs','text screens','bitmap, sprites, sound','scrolling numbers','','pauses']
if 'kroak' in sys.argv: T=['','set-up','waiting for joystick','jump','GAME OVER, out of bounds','line 490, counter','shot','hit','turn and hop','']
al=collections.Counter()
for g in D:
    if g!=9 and not(g==1 and 'kroak' in sys.argv): al.update(D[g])
def show(n,c,k):
    t=sum(c.values()); print('\n%s: %.1f s'%(n,t))
    for a,x in c.most_common(k): print('  %5.1f%% %7.2f s  %s'%(100*x/t,x,a))
show('ALL without pauses',al,28)
for g in sorted(D): show(T[g],D[g],8)

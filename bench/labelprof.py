"""Time per routine of the current build. Usage: labelprof.py BENCH SECTION [N]   (first run: bench.py --profile BENCH)
Routine = the last label at or before an address in build/xbii.lst. SECTION is the CALL SCREEN number - 1; of several sections with that number the longest counts."""
import bisect,collections,os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/..'; b,want=sys.argv[1],int(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 30
SK={'bank1':1,'bank2':2,'bank3lo':3,'bank3hi':3,'cart':0,'loader':None}; MOD={}; seg=None
for l in open(A+'/src/main.a99'):
    m=re.match(r'\* --- Segment (\w+)',l); c=re.match(r'\s+COPY "(.+?)\.a99"',l)
    if m: seg=SK[m[1]]
    if c: MOD[c[1]]=seg
mod=lab=None; E=set()
for l in open(A+'/build/xbii.lst',errors='replace'):
    m=re.match(r'\s+\*{4} \*{4}\s+> (\S+)\.a99',l)
    if m: mod=m[1]; lab=None; continue
    m=re.match(r'\d{4}\s+([A-Z]\w+)\s*$',l)
    if m: lab=m[1]; continue
    m=re.match(r'\d{4} ([0-9A-F]{4}) ',l)
    if m and lab and MOD.get(mod) is not None:
        a=int(m[1],16); E.add((a+MOD[mod]*0x10000 if 0x2000<=a<0x4000 else a,lab)); lab=None
E=sorted(E); K=[a for a,_ in E]; S=[]
for l in open(H+'/run/%s-profile/result.txt'%b):
    p=l.split()
    if p[0]=='SECTION': S.append((int(p[1]),float(p[2]),[]))
    else: S[-1][2].append((int(p[0],16),float(p[1]),int(p[2])))
_,t,L=max((s for s in S if s[0]==want),key=lambda s:s[1]); T=collections.Counter(); C=collections.Counter()
for a,x,n in L:
    i=bisect.bisect(K,a)-1; r='console ROM' if a<0x2000 else E[i][1] if i>=0 else hex(a); T[r]+=x; C[r]=max(C[r],n)
print('section %d: %.4f s, accounted %.0f%%'%(want,t,100*sum(T.values())/t))
for r,x in T.most_common(N): print('%5.1f%% %6d %s'%(100*x/t,C[r],r))

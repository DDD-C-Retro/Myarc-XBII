"""Show a module's listing with the share of time spent on each instruction. Usage: annotate.py TAG MODULE [FIRST_LABEL [LAST_LABEL]]
TAG is a program.py --profile run of the current build; group 1 (set-up) and the pause group 9 are left out."""
import collections,re,sys,os
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/..'; tag,mod=sys.argv[1:3]; first,last=(sys.argv[3:]+['',''])[:2]
D=collections.Counter()
for l in open(H+'/run/program-%s/result.txt'%tag):
    p=l.split()
    if p[0]=='SECTION': g=int(p[1])
    elif p[0]!='LINE' and g not in(1,9): D[int(p[0],16)]+=float(p[1])
t=sum(D.values()); SK={'bank1':1,'bank2':2,'bank3lo':3,'bank3hi':3,'cart':0,'loader':None}; bank=seg=None
for l in open(A+'/src/main.a99'):
    m=re.match(r'\* --- Segment (\w+)',l); c=re.match(r'\s+COPY "(.+?)\.a99"',l)
    if m: seg=SK[m[1]]
    if c and c[1]==mod: bank=seg
here=False; on=not first
for l in open(A+'/build/xbii.lst',errors='replace'):
    m=re.match(r'\s+\*{4} \*{4}\s+> (\S+\.a99)',l)
    if m: here=m[1]==mod+'.a99'; continue
    if not here: continue
    m=re.match(r'\d{4}\s+([A-Z]\w+)\s*$',l)
    if m and m[1]==first: on=True
    if m and last and m[1]==last: break
    if not on or re.match(r'\d{4}\s+\*',l): continue
    m=re.match(r'\d{4} ([0-9A-F]{4}) ',l); x=0
    if m: a=int(m[1],16); x=D.get(a+bank*0x10000 if a<0x4000 else a,0)
    print(('%6.2f%% '%(100*x/t) if x else ' '*8)+l.rstrip()[5:125])

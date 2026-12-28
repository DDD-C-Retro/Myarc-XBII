"""Compare two runs of program.py. Usage: progreport.py TAG1 TAG2"""
import sys,os,collections
H=os.path.dirname(os.path.abspath(__file__))
def rd(t): return {int(p[1]):(float(p[2]),int(p[3])) for p in (l.split() for l in open(H+'/run/program-%s/result.txt'%t)) if p[0]=='LINE'}
a,b=rd(sys.argv[1]),rd(sys.argv[2])
P={320,390,410,560,790,880,10780,10790,10800}
G=[(0,'check before RUN'),(1,'pause loops'),(90,'logo'),(340,'sine wave'),(420,'moving lines + sprites'),(580,'graphs'),(10000,'text screens'),(10140,'bitmap, sprites, sound'),(10710,'scrolling numbers')]
g=lambda l:1 if l in P else [i for i,(x,_) in enumerate(G) if l>=x][-1]
A,B=collections.Counter(),collections.Counter()
for l,(t,_) in a.items(): A[g(l)]+=t
for l,(t,_) in b.items(): B[g(l)]+=t
for i,(_,n) in enumerate(G): print('%-26s %8.2f %8.2f  %3.0f%%'%(n,A[i],B[i],100-100*B[i]/max(A[i],1e-9)))
s=lambda X:sum(v for k,v in X.items() if k!=1)
print('%-26s %8.2f %8.2f  %3.0f%%'%('all without pauses',s(A),s(B),100-100*s(B)/s(A)))
print('all with pauses', sum(A.values()),sum(B.values()))
print('\nslowest lines now: line, count 2.12/new, seconds 2.12, new')
for l,(t,c) in sorted(b.items(),key=lambda x:-x[1][0])[:32]: print('%6d %6d/%-6d %8.2f %8.2f %4.0f%%'%(l,a.get(l,(0,0))[1],c,a.get(l,(0,0))[0],t,100-100*t/a[l][0] if l in a else 0),'pause' if l in P else '')

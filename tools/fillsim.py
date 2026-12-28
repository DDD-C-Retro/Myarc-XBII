"""How many points CALL FILL must remember for difficult pictures: stack (as now) or queue, and what 257 entries miss."""
import random
W,H=256,192
def fill(g,x,y,lim=None):
    g=[bytearray(r) for r in g]; st=[(x,y)]; mx=1; lost=0
    while st:
        x,y=st.pop()
        if g[y][x]: continue
        a=x
        while a and not g[y][a-1]: a-=1
        b=x
        while b<W-1 and not g[y][b+1]: b+=1
        g[y][a:b+1]=b'\1'*(b-a+1)
        for q in(y-1,y+1):
            if 0<=q<H:
                r=g[q]; p=1
                for c in range(a,b+1):
                    if not r[c] and p:
                        if lim is None or len(st)<lim: st.append((c,q))
                        else: lost+=1
                    p=r[c]
        mx=max(mx,len(st))
    return mx,lost,sum(r.count(0) for r in g)
E0=lambda:[bytearray(W) for _ in range(H)]
def comb(n):
    g=E0()
    bands=[round((i+1)*H/(n+1)) for i in range(n)]
    for y in range(H):
        if y not in bands:
            for x in range(0,W,2): g[y][x]=1
    return g,bands
g=E0()
for y in range(H):
    if y+1 not in(40,90,140):
        for x in range(0,W,2): g[y][x]=1
print('test comb',fill(g,99,89),'with 257:',fill(g,99,89,257))
for n in(1,2,3,5,8,12,20,40,64,95):
    g,b=comb(n); print('comb, bands',n,max(fill(g,99,b[len(b)//2])[0],fill(g,99,b[0])[0]))
g=E0()
for y in range(0,H,2):
    for x in range(0,W,2): g[y][x]=1
print('dots every 2nd pixel',fill(g,1,1)[0])
g=E0()
for y in range(H):
    for x in range(W):
        if x%4==0 and y%4==0: g[y][x]=1
print('dots every 4th pixel',fill(g,1,1)[0])
for d in(.02,.05,.1,.2,.3):
    m=0
    for s in range(4):
        random.seed(s); g=[bytearray(int(random.random()<d) for _ in range(W)) for _ in range(H)]; g[90][90]=0; m=max(m,fill(g,90,90)[0])
    print('random dots',d,m)
print('---- holes with 257, queue size needed')
from collections import deque
def fifo(g,x,y):
    g=[bytearray(r) for r in g]; st=deque([(x,y)]); mx=1
    while st:
        x,y=st.popleft()
        if g[y][x]: continue
        a=x
        while a and not g[y][a-1]: a-=1
        b=x
        while b<W-1 and not g[y][b+1]: b+=1
        g[y][a:b+1]=b'\1'*(b-a+1)
        for q in(y-1,y+1):
            if 0<=q<H:
                r=g[q]; p=1
                for c in range(a,b+1):
                    if not r[c] and p: st.append((c,q))
                    p=r[c]
        mx=max(mx,len(st))
    return mx,sum(r.count(0) for r in g)
def rep(n,g,x,y):
    s=fill(g,x,y); l=fill(g,x,y,257); q=fifo(g,x,y); assert q[1]==s[2]; print('%-24s stack %5d  queue %5d  pixels missed with 257: %d'%(n,s[0],q[0],l[2]-s[2]))
for n in(1,2,3,5,8,12,20,40,95):
    g,b=comb(n); rep('comb %d'%n,g,99,b[len(b)//2])
def P(f): return [bytearray(int(f(x,y)) for x in range(W)) for y in range(H)]
rep('dots every 2',P(lambda x,y:x%2==0 and y%2==0),1,1)
rep('dots every 4',P(lambda x,y:x%4==0 and y%4==0),1,1)
rep('dots every 4 middle',P(lambda x,y:x%4==0 and y%4==0),129,97)
rep('dots every 8',P(lambda x,y:x%8==0 and y%8==0),1,1)
for d in(.01,.02,.05,.1,.2,.3):
    for s in range(2):
        random.seed(s); g=P(lambda x,y:random.random()<d); g[90][90]=0; rep('random %.2f'%d,g,90,90)

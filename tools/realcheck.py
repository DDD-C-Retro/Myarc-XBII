"""Compare the fast real multiply and divide (src/realmath.a99) with the console ROM, digit by digit, in a small TMS9900 simulator.
Usage: realcheck.py CONSOLE_ROM_FILE (8K, starts with 83 E0) [NUMBER [SEED]]      Needs build/xbii.lst, so run build.bat first."""
import sys,re,random,os
H=os.path.dirname(os.path.abspath(__file__)); ROM=open(sys.argv[1],'rb').read(); N=int(sys.argv[2]) if len(sys.argv)>2 else 3000
random.seed(int(sys.argv[3]) if len(sys.argv)>3 else 1)
SK={'bank1':1,'bank2':2,'bank3lo':3,'bank3hi':3,'cart':0,'loader':None}; MOD={}; seg=None
for l in open(H+'/../src/main.a99'):
    m=re.match(r'\* --- Segment (\w+)',l); c=re.match(r'\s+COPY "(.+?)"',l)
    if m: seg=SK[m[1]]
    if c: MOD[c[1]]=seg
MEM={}; k=None; SYM={}; pend=[]
for l in open(H+'/../build/xbii.lst',errors='replace'):
    m=re.match(r'\s+\*{4} \*{4}\s+> (\S+\.a99)',l)
    if m: k=MOD.get(m[1]); continue
    m=re.match(r'\d{4}\s+([A-Z]\w+)\s*$',l)
    if m: pend.append(m[1]); continue
    m=re.match(r'(?:\d{4}|\s{4}) ([0-9A-F]{4}) ([0-9A-F]{4}|\s)',l)
    if m and k is not None:
        a=int(m[1],16)
        for p in pend: SYM[p]=a
        pend=[]
        if m[2].strip(): MEM[(0 if 0x6000<=a<0x8000 else k,a)]=int(m[2],16)
class Cpu:
    def __init__(s): s.pad=bytearray(256); s.work={}; s.bank=3; s.wp=0x83e0; s.L=s.A=s.E=s.C=s.O=0; s.cy=0
    def rd(s,a):
        a&=0xfffe
        if a<0x2000: return ROM[a]<<8|ROM[a+1]
        if 0x8300<=a<0x8400: return s.pad[a-0x8300]<<8|s.pad[a-0x82ff]
        s.cy+=4
        if a in EXTRA: return EXTRA[a]
        if s.bank==2 and WORK<=a<WORK+34: return s.work.get(a,0xdead)
        return MEM[(0 if 0x6000<=a<0x8000 else s.bank,a)]
    def wr(s,a,v):
        a&=0xfffe
        if s.bank==2 and WORK<=a<WORK+34: s.cy+=8; s.work[a]=v&0xffff; return
        assert 0x8300<=a<0x8400,hex(a); s.pad[a-0x8300]=v>>8&255; s.pad[a-0x82ff]=v&255
    def ea(s,f,b):
        t=f>>4&3; r=s.wp+2*(f&15)
        if t==0: return r
        if t==1: s.cy+=4; return s.rd(r)
        if t==3: a=s.rd(r); s.wr(r,a+(1 if b else 2)); s.cy+=6 if b else 8; return a
        v=s.rd(s.pc); s.pc+=2; s.cy+=8
        return (v+(s.rd(r) if f&15 else 0))&0xffff
    def get(s,a,b): v=s.rd(a); return v if not b else (v<<8&0xff00 if a&1 else v&0xff00)
    def put(s,a,v,b):
        if b: o=s.rd(a); v=(o&0xff00|v>>8) if a&1 else (o&255|v&0xff00)
        s.wr(a,v)
    def cmp(s,x,y): sg=lambda v:v-65536 if v&0x8000 else v; s.L=x>y; s.A=sg(x)>sg(y); s.E=x==y
    def run(s,pc,stop):
        s.pc=pc; n=0
        while s.pc not in stop:
            n+=1; assert n<20000,'endless loop'
            o=s.rd(s.pc); s.pc=s.pc+2&0xffff; op=o>>12
            if op>=4:
                b=op&1; x=s.get(s.ea(o&63,b),b); d=s.ea(o>>6&63,b); y=s.get(d,b) if op not in(12,13) else 0; q=op>>1; s.cy+=14
                if q==4: s.cmp(x,y); continue
                if q==2: z=y&~x
                elif q==3: z=y-x; s.C=y>=x; z&=0xffff
                elif q==5: z=x+y; s.C=z>0xffff; z&=0xffff
                elif q==6: z=x
                else: z=x|y
                s.cmp(z,0); s.put(d,z,b)
            elif op==1:
                j=o>>8&15; t=[1,not s.A and not s.E,not s.L or s.E,s.E,s.L or s.E,s.A,not s.E,not s.C,s.C,not s.O,not s.L and not s.E,s.L and not s.E][j]; s.cy+=10 if t else 8
                if t: v=o&255; s.pc=s.pc+2*(v-256 if v&128 else v)&0xffff
            elif op>=2:
                f=o>>10; r=s.wp+2*(o>>6&15)
                if f==12: s.bank={0xfffd:1,0xfffe:2,0xffff:3}[s.ea(o&63,1)^0x8002] if 0 else {0x7ffd:1,0x7ffe:2,0x7fff:3}[s.ea(o&63,1)]; s.cy+=20; continue
                x=s.rd(s.ea(o&63,0))
                if f==14: z=x*s.rd(r); s.wr(r,z>>16); s.wr(r+2,z&0xffff); s.cy+=52
                elif f==15:
                    z=s.rd(r)<<16|s.rd(r+2); assert x>z>>16,'division overflow'; s.wr(r,z//x); s.wr(r+2,z%x); s.cy+=108
                elif f==10: z=x^s.rd(r); s.wr(r,z); s.cmp(z,0); s.cy+=14
                elif f in(8,9): y=s.rd(r); s.E=(x&~y&0xffff)==0 if f==8 else x&y==0; s.cy+=14
                else: raise Exception(hex(o))
            elif o>=0x800:
                r=s.wp+2*(o&15); c=o>>4&15 or s.rd(s.wp)&15 or 16; v=s.rd(r); s.cy+=12+2*c; q=o>>8
                if q==8: s.C=v>>(c-1)&1; v=((v-65536 if v&0x8000 else v)>>c)&0xffff
                elif q==9: s.C=v>>(c-1)&1; v>>=c
                elif q==10: s.C=v<<c>>16&1; v=v<<c&0xffff
                else: raise Exception(hex(o))
                s.wr(r,v); s.cmp(v,0)
            elif o>=0x400:
                f=(o-0x400)>>6; a=s.ea(o&63,0); s.cy+=10
                if f==1: s.pc=a; continue
                if f==10: s.wr(s.wp+22,s.pc); s.pc=a; continue
                v=s.rd(a); z={3:0,4:-v,5:~v,6:v+1,7:v+2,8:v-1,9:v-2,11:v<<8|v>>8,12:0xffff,13:v if v<0x8000 else -v}[f]&0xffff
                s.wr(a,z)
                if f not in(3,11,12): s.cmp(z if f!=13 else v,0)
            else:
                f=(o-0x200)>>5; r=s.wp+2*(o&15); s.cy+=14
                if f in(5,6) : s.wr(r,0); continue
                v=s.rd(s.pc); s.pc+=2
                if f==0: z=v
                elif f==1: z=v+s.rd(r)&0xffff
                elif f==2: z=v&s.rd(r)
                elif f==3: z=v|s.rd(r)
                elif f==4: s.cmp(s.rd(r),v); continue
                else: raise Exception(hex(o))
                s.wr(r,z); s.cmp(z,0)
EXTRA={0x7ffa:0x1000}; WORK=SYM['GFXDATA_WORK_AREA']
def number(d,z=None):
    w=[random.choice((1,2,9,50,99,random.randint(1,99),random.randint(1,99)))]+[random.choice((0,0,99,49,50)) if random.random()<.15 else random.randint(0,99) for _ in range(d-1)]+[0]*(7-d)
    e=random.choice((random.randint(1,127),random.randint(0x3c,0x44),0x40,0x3f)); v=[e]+w
    if random.random()<.4: x=0x10000-(v[0]<<8|v[1]); v[0:2]=[x>>8,x&255]
    return bytes(v)
END=SYM['ARITH_CALL_63F4']
def run(pc,f,a):
    c=Cpu(); c.pad[0x4a:0x52]=f; c.pad[0x5c:0x64]=a; c.pad[0xe0+22:0xe0+24]=END.to_bytes(2,'big'); c.run(pc,(END,)); assert c.bank==3
    return bytes(c.pad[0x4a:0x52]),c.pad[0x54],c.cy
def compare(name,rom,new):
    bad=0; T=[0,0,0]; S=[0,0,0]; slow=0
    for i in range(N):
        d=(7,7) if i%2 else (random.randint(1,7),random.randint(1,7)); f,a=number(d[0]),number(d[1])
        if i%97==0: f=b'\0\0'+f[2:]
        if i%101==0: a=b'\0\0'+a[2:]
        if i%7==0: a=run(0x0e88,f,number(random.randint(1,4)))[0]     # a product: divides without a rest, or nearly so
        if i%49==0: a=a[:7]+bytes([(a[7]+1)%100])
        if i%53==0: a=f
        if i%11==0: a=run(0x0e88,f,bytes([0x40,random.randint(1,99)]+[random.choice((0,99,99,random.randint(0,99))) for _ in range(6)]))[0]   # results with many digits 0 or 99
        r=run(rom,f,a); m=run(SYM[new],f,a)
        if r[:2]!=m[:2]: bad+=1; print('DIFFERENT',f.hex(),a.hex(),r[0].hex(),m[0].hex())
        k=T if d==(7,7) else S; k[0]+=1; k[1]+=r[2]; k[2]+=m[2]; slow+=m[2]>r[2]*1.15
        if bad>5: break
    print(N,name+',',bad,'different,',slow,'slower by more than 15%')
    for n,k in(('full numbers',T),('mixed lengths',S)): print('  %s: ROM %.2f ms, new %.2f ms (approximate)'%(n,k[1]/k[0]/3000,k[2]/k[0]/3000))
    return bad
if __name__=='__main__': sys.exit(compare('multiplications',0x0e88,'MATHTOOL_MULTIPLY')+compare('divisions',0x0ff4,'MATHTOOL_DIVIDE')>0)

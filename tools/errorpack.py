"""Pack the error messages in tools/errormsg.txt into src/errormsg.a99. Usage: errorpack.py [--check]
Needed only if a message is changed; the build uses src/errormsg.a99 as it is. One line per internal error number, from 0 on:
the number that CALL ERR gives, a blank, and the text. --check unpacks src/errormsg.a99 again and compares it with the list."""
import collections,os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/../src/errormsg.a99'
M=[(int(l[:3]),l[4:].rstrip('\n')) for l in open(H+'/errormsg.txt') if l.strip()]
MAXLEN=26  # CARTVARS_MESSAGE in src/cartvars.a99 has room for this many
def pack():
    # replace the most frequent pair of codes by a new code from 128 on, as long as that saves space
    Q=[[ord(c) for c in t] for _,t in M]; D=[]
    while len(D)<128:
        n=collections.Counter()
        for q in Q:
            i=0
            while i<len(q)-1: n[q[i],q[i+1]]+=1; i+=2 if q[i:i+2]==q[i+1:i+3] else 1
        p,k=max(n.items(),key=lambda x:(x[1],x[0]))
        if k<3: break
        for q in Q:
            i=0
            while i<len(q)-1:
                if (q[i],q[i+1])==p: q[i:i+2]=[128+len(D)]
                i+=1
        D.append(p)
    return Q,D
def text(c,D): return chr(c) if c<128 else text(D[c-128][0],D)+text(D[c-128][1],D)
def data(b,note):
    r=''
    for i in range(0,len(b),8): r+=('       BYTE '+','.join('>%02X'%x for x in b[i:i+8])).ljust(53)+'; '+(note if i==0 else '')+'\n'
    return r.replace('; \n','\n').replace(' '*8+'\n','\n')
HEAD='''* ======================================================================
* Module ERRORMSG - Error messages, packed
* Not in Myarc Extended BASIC II v2.12 in this form.  Segment bank3hi: bank 3, from >A000
*
* MADE BY A PROGRAM: do not edit. To change a message, edit
* tools/errormsg.txt and run  python tools/errorpack.py . The whole story, with
* an example, is in ERRORMESSAGES.md.
*
* ERRORMSG_TEXT has one entry for each internal error number, from >00 on:
*   byte 1    the number that CALL ERR gives
*   byte 2    N, the number of codes that follow (not of characters)
*   N bytes   the codes
* The entries have different lengths, so ERROR_FIND_MESSAGE steps through them.
* A code below >80 is a character. A code C from >80 on stands for two codes, the
* word at ERRORMSG_PAIRS + 2 * (C - >80), high byte first. Each of them can be a
* pair again, always one with a lower number. ERROR_UNPACK_MESSAGE takes them
* apart.
*
* Routines:
*   ERRORMSG_TEXT
*   ERRORMSG_PAIRS
* ======================================================================
'''
def waiting(c,D):
    # words that ERROR_UNPACK_MESSAGE needs on the return stack for code c: the second code waits while the first is done
    return 0 if c<128 else max(1+waiting(D[c-128][0],D),waiting(D[c-128][1],D))
def main():
    # CARTVARS_MESSAGE holds a length byte and MAXLEN characters; codes from 128 on are pairs, so only plain ASCII will do
    for i,(c,t) in enumerate(M):
        if not t or len(t)>MAXLEN or not t.isascii() or not 0<=c<=255: sys.exit('message >%02X cannot be used (1 to %d ASCII characters): %r'%(i,MAXLEN,t))
    Q,D=pack(); s=HEAD
    s+='*\n* --- ERRORMSG_TEXT\n* One entry for each internal error number: the number that CALL ERR gives,\n* the number of codes, and the codes.\nERRORMSG_TEXT\n'
    for i,(q,(c,t)) in enumerate(zip(Q,M)): s+=data([c,len(q)]+q,'>%02X %s'%(i,t))
    s+='       EVEN'.ljust(53)+'; the pairs start at an even address\n*\n* --- ERRORMSG_PAIRS\nERRORMSG_PAIRS\n'
    for i,p in enumerate(D): s+=('       DATA >%02X%02X'%p).ljust(53)+'; >%02X = "%s"\n'%(128+i,text(128+i,D))
    s+='''*
* Constants used by other modules.
ERRORMSG_IN
       BYTE 2                                        ; length of the text
       TEXT 'IN'                                     ; printed before a line number
ERRORMSG_WARNING
       BYTE 9                                        ; length of the text; also the row of the error in CALL ERR
       TEXT '* WARNING'                              ; printed before a warning
ERRORMSG_IO_ERROR
       BYTE 130                                      ; number that CALL ERR gives for I/O ERROR
ERRORMSG_KEY_6B
       BYTE >6B                                      ; for STACKCLEAN_CLEAN_UP
ERRORMSG_CONST_0018
       DATA >0018                                    ; for STACKCLEAN_CLEAN_UP
'''
    open(OUT,'w',newline='\n').write(s); n=sum(len(q)+2 for q in Q); print('messages',n,'pairs',2*len(D),'together',n+2*len(D),'longest',max(len(t) for _,t in M),'return stack words',max(waiting(c,D) for q in Q for c in q))
def check():
    b=[]; D=[]; part=0
    for l in open(OUT):
        if l.startswith('ERRORMSG_PAIRS'): part=1
        if l.startswith('ERRORMSG_IN'): break
        l=l.split(';')[0]
        if part==0 and 'BYTE' in l: b+=[int(x[1:],16) for x in l.split()[1].split(',')]
        if part==1 and 'DATA' in l: v=int(l.split('>')[1],16); D.append((v>>8,v&255))
    r=[]
    while b: r.append((b[0],''.join(text(c,D) for c in b[2:2+b[1]]))); b=b[2+b[1]:]
    ok=r==M; print('messages','same' if ok else 'DIFFERENT'); return not ok
if __name__=='__main__': sys.exit(check() if '--check' in sys.argv else main() or check())

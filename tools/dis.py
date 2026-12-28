import sys
def dis(d,base,start,end):
    w=lambda a:(d[a-base]<<8|d[a-base+1]) if 0<=a-base<len(d)-1 else 0
    F1={4:'SZC',5:'SZCB',6:'S',7:'SB',8:'C',9:'CB',10:'A',11:'AB',12:'MOV',13:'MOVB',14:'SOC',15:'SOCB'}
    F3={8:'COC',9:'CZC',10:'XOR',11:'XOP',12:'LDCR',13:'STCR',14:'MPY',15:'DIV'}
    F6=['BLWP','B','X','CLR','NEG','INV','INC','INCT','DEC','DECT','BL','SWPB','SETO','ABS']
    J=['JMP','JLT','JLE','JEQ','JHE','JGT','JNE','JNC','JOC','JNO','JL','JH','JOP','SBO','SBZ','TB']
    I=['LI','AI','ANDI','ORI','CI','STWP','STST','LWPI','LIMI']
    a=start
    while a<end:
        s=a;o=w(a);a+=2
        def ea(f):
            nonlocal a
            t=f>>4&3;r=f&15
            if t==0:return f'R{r}'
            if t==1:return f'*R{r}'
            if t==3:return f'*R{r}+'
            v=w(a);a+=2
            return f'@>{v:04X}'+(f'(R{r})' if r else '')
        op=o>>12
        if op>=4: x=ea(o&63);t=f'{F1[op]:5}{x},{ea(o>>6&63)}'
        elif o>=0x2000:
            n=F3[o>>10];r=o>>6&15;x=ea(o&63);t=f'{n:5}{x},'+(str(r or 16) if n in('LDCR','STCR') else str(r) if n=='XOP' else f'R{r}')
        elif o>=0x1000:
            n=J[(o>>8)-16];v=(o&255)-(256 if o&128 else 0);t=f'{n:5}'+(str(v) if n in('SBO','SBZ','TB') else f'>{s+2+2*v:04X}')
        elif 0x800<=o<0xC00:t=f'{["SRA","SRL","SLA","SRC"][(o>>8)-8]:5}R{o&15},{o>>4&15}'
        elif 0x400<=o<0x780:t=f'{F6[(o-0x400)>>6]:5}{ea(o&63)}'
        elif 0x200<=o<0x320 and not o&0x10:
            n=I[(o-0x200)>>5]
            if n in('STWP','STST'):t=f'{n:5}R{o&15}'
            else:
                v=w(a);a+=2;t=f'{n:5}'+('' if n in('LWPI','LIMI') else f'R{o&15},')+f'>{v:04X}'
        elif o==0x380:t='RTWP'
        else:t=f'DATA >{o:04X}'
        raw=' '.join(f'{w(q):04X}' for q in range(s,a,2)); asc=''.join(chr(c) if 32<=c<127 else '.' for c in d[s-base:a-base])
        print(f'{s:04X}  {raw:15} {t:32} {asc}')
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()[int(sys.argv[5],16) if len(sys.argv)>5 else 0:]
    dis(d,int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4],16))

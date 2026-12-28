"""The device at the other end of the serial cable, for scripts with a line #serial (used by featuretest.py).
MAME connects the serial port of the TI RS232 card to a socket; this end of it writes down what the card sends, and answers:
 - After a record that ends with ?n it sends the next n of the script's "#send TEXT" lines, each after a short silence. \\r, \\n
   and other Python escapes are allowed in TEXT; a carriage return is added, except after a \\ at the end.
 - SAVE "RS232..." sends blocks and waits for answers. "#keep" in the script accepts them and gives them back to OLD.
MAME puts ESC, a length and that number of bytes before changes of the control lines or settings, such as the baud rate.
The card sends its settings when a file is opened, and at the start of SAVE and OLD."""
import socket,threading,time,re
class Peer:
    def __init__(self,script,answers=True):
        L=script.split('\n'); self.keep='#keep' in L and answers; self.log=[]; self.data=bytearray(); self.want=0; self.saved=None
        self.lines=[l[6:] for l in L if l.startswith('#send ')] if answers else []
        self.s=socket.socket(); self.s.bind(('127.0.0.1',0)); self.s.listen(1); self.port=self.s.getsockname()[1]
        threading.Thread(target=self.run,daemon=True).start()
    def raw(self,b): self.c.sendall(b.replace(b'\x1b',b'\x1b\x1b'))
    def run(self):
        try:
            self.c,_=self.s.accept(); self.c.settimeout(.05); g=self.bytes(); start=False; line=bytearray(); load=None; quiet=0
            for x in g:
                quiet=quiet+1 if x is None else 0
                if x is None:                                        # nothing came for 0.05 seconds
                    m=quiet==4 and re.search(rb'\?(\d)[ \r\n]*$',line)
                    if m: self.want+=int(m[1]); line.clear()
                    if self.want and self.lines and quiet==4: quiet=0; self.want-=1; self.answer(self.lines.pop(0))
                    elif start and self.keep and not self.want and not load and self.saved is None: start=False; self.receive(g)
                elif isinstance(x,bytes): start=True; line.clear()      # settings: an operation begins
                else:
                    start=False; self.data.append(x)
                    if self.keep and x==0x16 and self.saved: load=list(self.saved)
                    if load and x in(0x16,6): self.raw(load.pop(0)); continue
                    line.append(x)
        except OSError: pass
    def answer(self,t):
        end='' if t.endswith('\\') else '\r'; t=t[:-1] if t.endswith('\\') else t
        self.raw((t.encode().decode('unicode_escape')+end).encode('latin1'))
    def receive(self,g):
        """Take the blocks of SAVE: length and check word, then blocks of up to 256 bytes with check words."""
        self.raw(b'\x16'); self.data+=b'<SAVE>'; B=[]
        def take(n):
            b=bytearray(); idle=0
            while len(b)<n:
                x=next(g)
                if isinstance(x,int): b.append(x); idle=0
                elif x is None: idle+=1
                if idle>200: raise OSError
            return bytes(b)
        B.append(take(4)); n=B[0][0]*256+B[0][1]; self.raw(b'\x06')
        while n>0: k=min(n,256); B.append(take(k+2)); n-=k; self.raw(b'\x06')
        self.saved=B; self.data+=b''.join(b.hex().encode()+b'\n' for b in B)
    def bytes(self):
        """Data bytes as numbers, settings as bytes, None when nothing comes."""
        def one():
            while True:
                try: b=self.c.recv(1)
                except socket.timeout: yield None; continue
                if not b: raise OSError
                yield b[0]
        def need(o):
            for x in o:
                if x is not None: return x
        o=one()
        for x in o:
            if x!=0x1b: yield x; continue
            n=need(o)
            if n==0x1b: yield 0x1b; continue
            c=bytes(need(o) for _ in range(n)); self.log.append(c.hex())
            if c[0]&0x80: yield c
def show(b): return re.sub(r'\n(?=.)','\n',''.join(chr(c) if 32<=c<127 else '\\r' if c==13 else '\\n\n' if c==10 else '\\x%02x'%c for c in b))

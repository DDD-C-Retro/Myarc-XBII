"""Time a complete BASIC program (the Myarc / TI-99/8 sales demo) line by line in MAME.
Usage: program.py [--sams] [--profile] [--kroak] DISK TAG   DISK is a 90K sector image; --sams runs the SAMS version from drive 2; results go to bench/run/program-TAG/result.txt
demotime.bin is DEMO3M from the 2.12 disk with RANDOMIZE turned into REM, so that every run draws the same.
--kroak runs the game KROAK instead, played by kroak.lua, until the first game is over. kroaktime.bin is KROAK without RANDOMIZE."""
import subprocess,sys,os,shutil
LIMIT=int(os.environ.get('LIMIT','900'))   # seconds of real time
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); A=H+'/..'; MAME=os.environ.get('MAME','D:/Mame/mame.exe')
prof='--profile' in sys.argv; sams='--sams' in sys.argv; game='--kroak' in sys.argv; NAME,FILE,STOP=('KROAKT','kroaktime.bin',440) if game else ('DEMOTIME','demotime.bin',10770); dsk,tag=[a for a in sys.argv[1:] if a[0]!='-']
o=H+'/run/program-'+tag; shutil.rmtree(o,ignore_errors=True); os.makedirs(o); shutil.copy(dsk,o+'/disk.dsk')
if sams: shutil.copy(A+'/build/sams/XBSAMS.dsk',o+'/sams.dsk')
subprocess.check_call([sys.executable,os.environ['XDT99']+'/xdm99.py',o+'/disk.dsk','-a',H+'/'+FILE,'-n',NAME,'-f','PROGRAM'])
d=open(H+'/'+FILE,'rb').read(); w=lambda p:d[p]<<8|d[p+1]; L=sorted(w(8+4*i) for i in range((w(2)-w(4)+1)//4))
PAUSE={320,390,410,560,790,880,10780,10790,10800}
G=[(90,1),(340,2),(420,3),(580,4),(10000,5),(10140,6),(10710,7)]   # first line of each part; 9 = pause loops
if game: PAUSE=set(); G=[(10,1),(340,2),(360,3),(430,4),(490,5),(500,4),(510,6),(560,7),(680,8)]
grp=lambda l:9 if l in PAUSE else [g for a,g in G if a<=l][-1]
env=dict(os.environ,BENCH_OUT=o+'/result.txt',BENCH_PROFILE='1' if prof else '0',BENCH_LINES=' '.join(map(str,L)),BENCH_GROUPS=' '.join('%d=%d'%(l,grp(l)) for l in L),BENCH_STOP=str(STOP),BENCH_NAME=NAME)
if sams: env['BENCH_SAMS']='1'
if game: env['BENCH_PLAY']=H+'/kroak.lua'
p=subprocess.Popen([MAME,'ti99_4a','-rompath',A+'/mame/roms','-cfg_directory',o,'-nvram_directory',o,'-snapshot_directory',o,'-video','none','-sound','none','-nothrottle','-skip_gameinfo','-natural','-ioport','peb','-ioport:peb:slot2','samsmem' if sams else 'myarcmem','-ioport:peb:slot8','tifdc','-cart',A+('/mame/superspace-ram.rpk' if sams else '/mame/supersp2myxbii.rpk'),*(['-flop2',o+'/sams.dsk'] if sams else []),'-flop1',o+'/disk.dsk','-autoboot_script',H+'/program.lua','-autoboot_delay','0'],cwd=os.path.dirname(MAME),env=env,stdout=open(o+'/log.txt','w'),stderr=subprocess.STDOUT)
try: p.wait(LIMIT)
except subprocess.TimeoutExpired: print(tag,'TIMEOUT')
finally:
    if p.poll() is None: p.kill()

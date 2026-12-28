"""Run the benchmarks in MAME. Usage: bench.py [--sams] [--profile] [--disk FILE] [--tag NAME] [ints flow calls scroll clear vars math strings draw defs math2 charset sprites drawcall hchar] (two at a time)   --sams times the SAMS version, with its files in drive 2. Raw results go to bench/run/; --tag keeps two builds apart when both are timed at once."""
import subprocess,sys,os,shutil
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); A=H+'/..'; MAME=os.environ.get('MAME','D:/Mame/mame.exe')
args=sys.argv[1:]; prof='--profile' in args; sams='--sams' in args; dsk=args[args.index('--disk')+1] if '--disk' in args else A+'/build/XBII.dsk'; names=[a for a in args if a in('ints','flow','calls','scroll','clear','vars','math','strings','draw','defs','math2','charset','sprites','drawcall','hchar')] or ['ints','flow','calls','scroll','clear','vars','math','strings','draw','defs','math2','charset','sprites','drawcall','hchar']
tag=args[args.index('--tag')+1] if '--tag' in args else ''
P=[]
import atexit; atexit.register(lambda:[p.kill() for _,_,p in P if p.poll() is None])
def launch(b):
    o=H+'/run/'+b+tag+('-profile' if prof else ''); shutil.rmtree(o,ignore_errors=True); os.makedirs(o); shutil.copy(dsk,o+'/disk.dsk')
    if sams: shutil.copy(A+'/build/sams/XBSAMS.dsk',o+'/sams.dsk')
    env=dict(os.environ,BENCH_BAS=H+'/'+b+'.bas',BENCH_OUT=o+'/result.txt',BENCH_PROFILE='1' if prof else '0',BENCH_SAMS='1' if sams else '')
    P.append((b,o,subprocess.Popen([MAME,'ti99_4a','-rompath',A+'/mame/roms','-cfg_directory',o,'-nvram_directory',o,'-snapshot_directory',o,'-video','none','-sound','none','-nothrottle','-skip_gameinfo','-natural','-ioport','peb','-ioport:peb:slot2','samsmem' if sams else 'myarcmem','-ioport:peb:slot8','tifdc','-cart',A+('/mame/superspace-ram.rpk' if sams else '/mame/supersp2myxbii.rpk'),*(['-flop2',o+'/sams.dsk'] if sams else []),'-flop1',o+'/disk.dsk','-autoboot_script',H+'/profile.lua','-autoboot_delay','0'],cwd=os.path.dirname(MAME),env=env,stdout=open(o+'/log.txt','w'),stderr=subprocess.STDOUT)))
def collect(b,o,p):
    try: p.wait(95)
    except subprocess.TimeoutExpired: p.kill(); p.wait(); print(b,'TIMEOUT')
    print(b,[l.strip() for l in open(o+'/result.txt') if l[0]=='S'] if os.path.exists(o+'/result.txt') else open(o+'/log.txt').read()[-600:])
for i in range(0,len(names),2):
    del P[:]
    for b in names[i:i+2]: launch(b)
    for x in P: collect(*x)

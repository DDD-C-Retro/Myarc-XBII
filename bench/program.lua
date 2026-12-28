-- Runs a program from disk and records the time spent on every BASIC line (writes to PAD_LINE_PTR), and with
-- BENCH_PROFILE=1 also the time per code address, for each group of lines.
local out=os.getenv('BENCH_OUT'); local prof=os.getenv('BENCH_PROFILE')=='1'; local LP=0x832E
local lines={}; for x in os.getenv('BENCH_LINES'):gmatch('%d+') do lines[#lines+1]=tonumber(x) end
local group={}; for a,g in os.getenv('BENCH_GROUPS'):gmatch('(%d+)=(%d+)') do group[tonumber(a)]=tonumber(g) end
local stop=tonumber(os.getenv('BENCH_STOP'))
local m=manager.machine; local cpu=m.devices[':maincpu']; local sp=cpu.spaces['program']; local pc=cpu.state['PC']
local n,step,idle=0,1,0; local plan={{240,' '},{420,'3'},{3300,'RUN "DSK1.'..(os.getenv('BENCH_NAME') or 'DEMOTIME')..'"\n'}}
if os.getenv('BENCH_SAMS')=='1' then plan={{240,' '},{420,'1'},{660,'OLD DSK2.XBSAMS\n'},{1500,'RUN\n'},{4700,plan[3][2]}} end   -- the SAMS version starts from TI BASIC
started,seen,c0=false,false,nil; taps={}   -- global: a local one is garbage collected, and the taps with it
local play=os.getenv('BENCH_PLAY'); if play then play=dofile(play) end   -- scripted player for a game
local first,line,t0,done; local T,C={}, {}; local acc={}; local cur,ct,bank=nil,0,3; local shots=0
local function now() return m.time:as_double() end
local function hit(o)
  if not line or done or pc.value~=o then return end
  local t=now(); local g=group[line] or 0; local a=acc[g]; if not a then a={}; acc[g]=a end
  if cur then a[cur]=(a[cur] or 0)+t-ct end
  cur=(o<0x4000 and o>=0x2000) and o+bank*0x10000 or o; ct=t end
local function finish()
  local f=io.open(out,'w')
  for l,t in pairs(T) do f:write(string.format('LINE %d %.6f %d\n',l,t,C[l])) end
  for g,a in pairs(acc) do f:write(string.format('SECTION %d 0\n',g)); for x,t in pairs(a) do f:write(string.format('%X %.9f 0\n',x,t)) end end
  f:close() end
taps[1]=sp:install_write_tap(0x60dc,0x60dd,'bank',function(o,d,k) bank=d&3 end)
taps[2]=sp:install_write_tap(LP,LP+1,'line',function(o,d,k)
  if step<=#plan or done or k~=0xffff then return end
  if not first then if d<0x100 then return end
    first=d end
  local i=(first-d)/4+1; if i~=math.floor(i) or not lines[i] or lines[i]==line then return end
  if not started then  -- the check before RUN goes through all lines once
    if not c0 then c0=now() end
    if lines[i]==stop then seen=true end
    if seen and d==first then started=true; T[0]=now()-c0; C[0]=1 else return end end
  local t=now(); if line then T[line]=(T[line] or 0)+t-t0 end
  line=lines[i]; t0=t; C[line]=(C[line] or 0)+1; if play then play(line) end
  if line==stop then done=n+20 end end)
if prof then for i,r in ipairs({{0,0x3fff},{0x6000,0x7fff},{0xa000,0xffff}}) do taps[#taps+1]=sp:install_read_tap(r[1],r[2],'p'..i,function(o,d,k) hit(o) end) end end
emu.register_frame_done(function() n=n+1
  if m.natkeyboard.empty then idle=idle+1 else idle=0 end
  if plan[step] and n>=plan[step][1] and (step<#plan or idle>=60) then m.natkeyboard:post(plan[step][2]); step=step+1 end
  if n%600==0 then m.video:snapshot(); local f=io.open(out..'.txt','a'); f:write(n,' ',tostring(first),' ',tostring(line),' ',step,'\n'); f:close() end
  if done and n>=done or n>60000 then finish(); m.video:snapshot(); m:exit() end end)

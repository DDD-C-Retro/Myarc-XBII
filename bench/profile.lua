-- Types a BASIC program, then records time per address between CALL SCREEN markers (VDP register 7 writes).
local out=os.getenv('BENCH_OUT'); local prof=os.getenv('BENCH_PROFILE')=='1'
local L={}; for l in io.lines(os.getenv('BENCH_BAS')) do l=l:gsub('\r',''); if #l>0 then L[#L+1]=l..'\n' end end
L[#L+1]='RUN\n'
local m=manager.machine; local cpu=m.devices[':maincpu']; local sp=cpu.spaces['program']; local pc=cpu.state['PC']
local n,step,run=0,1,false; local plan={{240,' '},{420,'3'}}; local ready=3300
if os.getenv('BENCH_SAMS')=='1' then plan={{240,' '},{420,'1'},{660,'OLD DSK2.XBSAMS\n'},{1500,'RUN\n'}}; ready=4700 end   -- the SAMS version starts from TI BASIC
local boot=#plan
for i,s in ipairs(L) do plan[#plan+1]={ready,s} end
local idle=0
local bank,lastb,marks,taps=3,0,{},{}; local acc,cnt={}, {}; local cur,ct=nil,0; local t0=0; local done=nil
local function now() return m.time:as_double() end
local function hit(o)
  if done or pc.value~=o then return end
  local t=now(); if cur then acc[cur]=(acc[cur] or 0)+t-ct end
  cur=(o<0x4000 and o>=0x2000) and o+bank*0x10000 or o; cnt[cur]=(cnt[cur] or 0)+1; ct=t end
local function mark(v)
  local t=now(); if #marks>0 then marks[#marks].t1=t; marks[#marks].acc=acc; marks[#marks].cnt=cnt end
  acc,cnt={}, {}; marks[#marks+1]={v=v,t0=t}; if v==15 then done=n+20; run=false; prof=false end end
taps[1]=sp:install_write_tap(0x60dc,0x60dd,'bank',function(o,d,k) if run then bank=d&3 end end)
taps[2]=sp:install_write_tap(0x8c02,0x8c03,'vdp',function(o,d,k) local b=(d>>8)&255
  if run then if b==0x87 then mark(lastb&15) end end; lastb=b end)
local function finish()
  local f=io.open(out,'w')
  for _,s in ipairs(marks) do if s.t1 then f:write(string.format('SECTION %d %.9f\n',s.v,s.t1-s.t0))
    for a,t in pairs(s.acc) do f:write(string.format('%X %.9f %d\n',a,t,s.cnt[a] or 0)) end end end
  f:close() end
emu.register_frame_done(function() n=n+1
  if m.natkeyboard.empty then idle=idle+1 else idle=0 end
  if plan[step] and n>=plan[step][1] and (step<=boot+1 or idle>=60) then
    idle=0
    if step==#plan then run=true
      if prof then for i,r in ipairs({{0,0x3fff},{0x6000,0x7fff},{0xa000,0xffff}}) do taps[#taps+1]=sp:install_read_tap(r[1],r[2],'p'..i,function(o,d,k) hit(o) end) end end end
    m.natkeyboard:post(plan[step][2]); step=step+1 end
  if done and n>=done or n>14000 then finish(); m.video:snapshot(); m:exit() end end)

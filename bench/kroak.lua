-- Scripted player for the game KROAK, used by program.lua (BENCH_PLAY). It is told every BASIC line that starts and
-- moves joystick 1. It goes by lines, not by time, so that a faster interpreter gets the same kind of play:
-- wait 8 rounds, jump, shoot once going up and once coming down; after every third jump turn round and hop twice.
local F,up={},{}
for tag,p in pairs(manager.machine.ioport.ports) do for name,f in pairs(p.fields) do
  if name:match('^P1 ') then F[name:lower()]=f end end end
local function find(x) for n,f in pairs(F) do if n:find(x) then return f end end; error('no joystick field '..x) end
local J={up=find('up'),left=find('left'),right=find('right'),fire=find('button')}
local function press(x) for n,f in pairs(J) do f:set_value(n==x and 1 or 0) end end
local rounds,jumps,hops,shots,dir=0,0,0,0,'right'
return function(l)
  if l==340 then rounds=rounds+1
    if rounds>=8 then if jumps==3 then press(dir) else press('up') end end
  elseif l==360 then press(nil); rounds=0; jumps=jumps+1; shots=0
  elseif l==690 then press(nil); rounds=4                              -- turned round
  elseif l==710 then press(nil); rounds=4; hops=hops+1
    if hops==2 then hops=0; jumps=0; dir=dir=='right' and 'left' or 'right' end
  elseif l==380 or l==410 then shots=shots+1; press(shots==3 and 'fire' or nil)
  elseif l==400 then shots=0; press(nil) elseif l==420 and shots>3 then press(nil) end end

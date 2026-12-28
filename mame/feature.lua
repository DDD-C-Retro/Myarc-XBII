-- #break N H presses FCTN 4 (CLEAR) N frames after the command above it, for H frames (15 if H is not given).
-- #disk lines prepare the disk before the test starts (done by featuretest.py).
-- #serial, #send and #keep connect the RS232 card (done by featuretest.py, see serialpeer.py).
-- #enter in a script presses only ENTER. #speech connects a speech synthesizer (done by featuretest.py).
-- NEW may use the disk for more than three seconds, and keys typed in that time are lost, so it waits longer.
-- Types a BASIC script and saves video memory after each command. Used by featuretest.py.
local out=os.getenv('FT_OUT'); local L={}
for l in io.lines(os.getenv('FT_BAS')) do l=l:gsub('\r','')
  local w=l:match('^#wait (%d+)'); local s=l:match('^#snap (%d+)'); local b,h=l:match('^#break (%d+) ?(%d*)'); if l=='#speech' or l:match('^#serial') or l=='#keep' or l:match('^#send ') or l:match('^#disk ') then l='' elseif l=='#enter' then l='' L[#L+1]={t='\n',w=150} end
  if w then L[#L].w=tonumber(w) elseif s then L[#L].s=tonumber(s) elseif b then L[#L].b=tonumber(b) L[#L].h=tonumber(h) or 15 elseif #l>0 then L[#L+1]={t=l..'\n',w=(l:match('^%d') and 6 or l=='NEW' and 300 or 150)} end end
local m=manager.machine; local v=m.devices[':vdp'].spaces['vram']; local f=io.open(out,'w')
local n,i,idle,state=0,0,0,'boot'; local plan={{240,' '},{420,'3'}}; local p=1; local ready=3300
-- The SAMS version (FT_SAMS) starts from TI BASIC, from drive 2.
if os.getenv('FT_SAMS') then plan={{240,' '},{420,'1'},{660,'OLD DSK2.XBSAMS\n'},{1500,'RUN\n'}}; ready=4700 end
local function dump(name) local t={}; for a=0,0x3fff do t[#t+1]=string.format('%02X',v:read_u8(a)) end; f:write(name,'\t',table.concat(t),'\n'); f:flush() end
-- With a speech synthesizer connected (FT_SPEECH) it writes down what the synthesizer is told: "S address" for every
-- word spoken from its ROM and "X bytes" for speech data sent to it, with the frame number.
local said={}
-- #break N presses FCTN 4 (CLEAR) for a quarter of a second, N frames after the line above was typed.
local clear={}
for _,port in pairs(m.ioport.ports) do for name,field in pairs(port.fields) do
  if name:match('^4 ') or name:match('FCTN') then clear[#clear+1]=field end end end
local function press(on) for _,k in ipairs(clear) do if on then k:set_value(1) else k:clear_value() end end end
if os.getenv('FT_SPEECH') then
  local addr,data=0,nil
  -- true when the speech data has reached its stop frame: energy 15. Bits come lowest first. A frame is energy (4 bits),
  -- repeat (1), pitch (6), four filter values (18 bits) and, if pitch is not 0, six more (21); 4 bits when silent, 11 when repeated.
  local function finished(d) local p,e=0,#d*8
    local function get(c) local v=0; for i=1,c do v=v*2+((tonumber(d[(p>>3)+1],16)>>(p&7))&1); p=p+1 end; return v end
    while true do
      if p+4>e then return false end; local g=get(4); if g==15 then return true end
      if g~=0 then if p+7>e then return false end
        local r=get(1); local h=get(6); if r==0 then p=p+(h==0 and 18 or 39) end end end end
  ENDDATA=function(least) if data and #data>=(least or 0) then said[#said+1]=data.n..' X '..table.concat(data); data=nil end end
  SPEECH_TAP=m.devices[':maincpu'].spaces['program']:install_write_tap(0x9400,0x97ff,'speech',function(a,d,mask)
    if a%2==1 or mask&0xff00==0 then return end
    local b=(d>>8)&255
    if data then data[#data+1]=string.format('%02X',b); if finished(data) then ENDDATA() end
    elseif b&0x70==0x40 then addr=(addr>>4)|((b&15)<<16)               -- four bits of the address, lowest first
    elseif b&0x70==0x10 then addr=addr+1
    elseif b&0x70==0x50 then said[#said+1]=string.format('%d S %04X',n,addr&0xffff)
    elseif b&0x70==0x60 then data={n=n}
    elseif b&0x70==0x70 then said[#said+1]=n..' RESET' end end)
end
if os.getenv('FT_SPEECH') then                                          -- data without a stop frame: it ends when the synthesizer is silent
  SPEECH_TAP2=m.devices[':maincpu'].spaces['program']:install_read_tap(0x9000,0x93ff,'speechread',function(a,d,mask)
    if a%2==0 and mask&0xff00~=0 and d&0x8000==0 then ENDDATA(16) end end) end
local plain=dump
dump=function(name) plain(name); if ENDDATA then ENDDATA() end; if #said>0 then f:write('SAID\t',table.concat(said,','),'\n'); f:flush(); said={} end end
-- SAMS version: a routine that forgets a page writes into the code of the interpreter, and may even read the same wrong
-- place back. So at the end its code (bank 3: page >32 and the high pages) must be the same as in the files, in folder FT_SAMS.
-- It reads the memory chip of the card: reading through the processor's addresses gives wrong bytes and can disturb the program.
local sams=os.getenv('FT_SAMS')
local function code() local r={}; local chip; for k,d in pairs(m.devices) do if k:match(':samsmem:ram_u13$') then chip=emu.item(d.items['0/m_pointer']) end end
  for _,x in ipairs({{0x32,'3',0},{0x3a,'4',0},{0x3b,'4',4096},{0x3c,'5',0},{0x3d,'5',4096},{0x3e,'6',0},{0x3f,'6',4096}}) do
    local g=io.open(sams..'/XBSAM'..x[2],'rb'); g:seek('set',x[3]); local d=g:read(4096); g:close()
    for a=0,4095 do if chip:read(x[1]*4096+a)~=d:byte(a+1) then r[#r+1]=string.format('%X%03X',x[1]&15,a) end end end
  return #r==0 and 'CODE same\n' or 'CODE CHANGED in '..#r..' bytes: '..table.concat(r,' ',1,math.min(#r,20))..'\n' end
emu.register_frame_done(function() n=n+1
  if plan[p] and n>=plan[p][1] then m.natkeyboard:post(plan[p][2]); p=p+1 end
  if n<ready then return end
  if m.natkeyboard.empty then idle=idle+1 else idle=0 end
  if i==0 then dump('START'); i=1; m.natkeyboard:post(L[1].t); idle=0; return end
  if L[i].b and idle==L[i].b then press(true) elseif L[i].b and idle==L[i].b+L[i].h then press(false) end
  if L[i].s and idle==L[i].s then dump('SNAP '..L[i].t:sub(1,-2)) end
  if idle>L[i].w and idle>(L[i].s or 0) then
    if not L[i].t:match('^%d') or L[i].w>6 then dump(L[i].t:sub(1,-2)) end
    i=i+1; idle=0
    if L[i] then m.natkeyboard:post(L[i].t)
    else if sams then f:write(code()) end; f:close(); m:exit() end end end)

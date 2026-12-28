local m=manager.machine; local n=0; local step=1
local L={'100 DEFINT I\n','110 DIM A(9)\n','120 FOR I=1 TO 9\n','130 A(I)=SQR(I)*SIN(I)\n','140 NEXT I\n','150 GOSUB 200\n','160 PRINT USING "###.##":A(5)\n','170 PRINT SEG$("HELLO",2,3)&STR$(LEN("ABC"))\n','180 CALL HCHAR(1,1,42,9)\n','190 END\n','200 PRINT A(3);EXP(1);INT(-2.5)\n','210 RETURN\n','RUN\n','LIST 100,150\n','PRINT 7/0\n','PRINT VAL("12")+MAX(3,4)\n'}
local plan={ {240,' '}, {420,'3'} }; local ready=3300
-- the SAMS version starts from TI BASIC
if os.getenv('BT_SAMS')=='1' then plan={ {240,' '}, {420,'1'}, {660,'OLD DSK1.XBSAMS\n'}, {1500,'RUN\n'} }; ready=4700 end
for i,s in ipairs(L) do plan[#plan+1]={ready+(i-1)*260,s} end
local shots={[ready-50]=1,[ready+12*260]=1,[ready+13*260]=1,[ready+16*260+100]=1}
emu.register_frame_done(function() n=n+1
 if plan[step] and n>=plan[step][1] then m.natkeyboard:post(plan[step][2]); step=step+1 end
 if shots[n] then m.video:snapshot() end
 if n==ready+16*260+110 then m:exit() end end)

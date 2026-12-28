100 DIM B$(9)
110 A$="ABCDE"::B$(3)="THREE"
120 PRINT B$(3)&A$
130 A$=A$::PRINT A$::A$=A$&A$::PRINT A$::B$(1)=B$(3)::B$(3)=B$(1)&A$::PRINT B$(1);B$(3)
140 CALL T(A$,B$(),"LIT"&A$)::PRINT A$;B$(2)
150 A$,D$=A$::PRINT A$;D$::A$=""::D$=A$::PRINT LEN(D$)
160 IF (SEG$(B$(3),1,2)&"X")="THX" THEN PRINT "OK" ELSE PRINT "BAD"
170 PRINT MAX(3,9);MIN(3,9);"A"&("B"&("C"&"D"))
180 END
200 SUB T(P$,Q$(),R$)::P$=P$&"+"&SEG$(R$,1,4)::Q$(2)=R$&Q$(3)::SUBEND
RUN

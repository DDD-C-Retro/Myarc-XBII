100 X$="GLOB"::A$="ABC"::DEF H$(X$)="<"&X$&">"
110 PRINT H$(X$)::PRINT H$(X$&"A")::PRINT H$("A"&X$);X$
120 PRINT H$(H$(X$));X$::PRINT H$(X$&H$(X$));X$::PRINT H$(H$(X$)&X$);X$
130 PRINT H$(X$)&H$(A$)&X$::X$=H$(X$)::PRINT X$
140 X$=""::PRINT H$(X$);LEN(X$)
RUN
NEW
100 DEF I$(X$)=X$::DEF N(X)=X
110 X$="GLOB"::A$="ABC"::X=7
120 PRINT I$(A$);X$;A$::PRINT I$(X$);X$::PRINT I$("LIT");X$::PRINT I$("L"&X$);X$
130 PRINT I$(I$(A$)&I$(X$));X$::B$=I$(A$)::PRINT B$;A$;X$::PRINT N(3);X;N(X);N(X+1);X
140 X$=""::PRINT I$(A$);LEN(X$)::PRINT I$(X$);LEN(X$)
150 DIM S$(120)::X$="GLOBAL"
160 FOR I=1 TO 110::S$(I)=RPT$("S",200)::NEXT I
170 FOR I=1 TO 150::T$=I$(I$(A$&X$)&I$(X$))::IF (T$<>"ABCGLOBALGLOBAL")AND(E=0)THEN E=I::PRINT T$
180 IF (X$<>"GLOBAL")OR(A$<>"ABC")THEN PRINT "BAD";I
190 NEXT I::PRINT T$;X$;A$
RUN
#wait 6000

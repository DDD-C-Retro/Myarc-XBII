# Speed baseline: unmodified XB II 2.12
MAME 0.283, TI-99/4A + Myarc memory card, emulated time. Milliseconds per pass, including the FOR/NEXT loop itself
(3.65 ms integer, 4.58 ms real). Loops of 100 passes. Not yet checked on real hardware.

| Test | ms/pass | Call/bank switch | Token fetch | ROM math + glue | Variable lookup | Screen copy |
|---|---|---|---|---|---|---|
| Empty loop, integer | 3.65 | 24% | 10% | 19% | 9% | - |
| J=K+1 (integer) | 11.15 | 23% | 8% | 21% | 12% | - |
| Empty loop, real | 4.58 | 13% | 8% | 28% | 20% | - |
| A=B+C (real) | 11.50 | 22% | 6% | 15% | 24% | - |
| A=B*C (real) | 11.91 | 21% | 6% | 18% | 23% | - |
| GOSUB/RETURN | 7.15 | 29% | 13% | 10% | 5% | - |
| I=I+1, IF..THEN (no FOR) | 14.01 | 25% | 9% | 20% | 7% | - |
| D(5)=C | 11.06 | 23% | 9% | 13% | 16% | - |
| A$="AB"&"CD" | 16.05 | 41% | 7% | 5% | 8% | - |
| A=SIN(1) | 76.65 | 2% | 2% | 86% | 1% | - |
| A=SQR(2) | 61.60 | 3% | 2% | 82% | 2% | - |
| PRINT I (scrolling) | 59.98 | 5% | 1% | 2% | 1% | 64% |
| CALL HCHAR(1,1,42) | 14.44 | 21% | 13% | 19% | 5% | - |
| CALL T(I) | 16.32 | 39% | 8% | 6% | 6% | - |

Address groups: call/bank >6200->6268 and >628E->62BA; token >626A; ROM >0000->1FFF plus >6368->63FE;
lookup bank 1 >2306 plus >6334; screen copy >690A->6952.

`python bench.py` = timings of the new build; compare in `RESULTS.md`. Breakdown by routine, original disk only:
`python bench.py --profile --disk ../../XBII212.DSK` then `python report.py`.

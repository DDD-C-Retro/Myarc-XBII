# Speed after each change
One table of 2.12 against 3.00: `SUMMARY.md`. This file has every step in between.

Same method as `BASELINE.md`: milliseconds per pass, MAME, emulated time. Not yet checked on real hardware.

| Test | 2.12 | Faster bank calls | Time saved |
|---|---|---|---|
| Empty loop, integer | 3.65 | 3.27 | 11% |
| J=K+1 (integer) | 11.15 | 9.94 | 11% |
| Empty loop, real | 4.58 | 4.31 | 6% |
| A=B+C (real) | 11.50 | 10.45 | 9% |
| A=B*C (real) | 11.91 | 10.85 | 9% |
| GOSUB/RETURN | 7.15 | 5.94 | 17% |
| I=I+1, IF..THEN (no FOR) | 14.01 | 12.01 | 14% |
| D(5)=C | 11.06 | 9.73 | 12% |
| A$="AB"&"CD" | 16.05 | 12.53 | 22% |
| A=SIN(1) | 76.65 | 75.72 | 1% |
| A=SQR(2) | 61.60 | 60.71 | 1% |
| PRINT I (scrolling) | 59.98 | 58.21 | 3% |
| CALL HCHAR(1,1,42) | 14.44 | 12.54 | 13% |
| CALL T(I) | 16.32 | 12.21 | 25% |

## Faster scrolling
Measured with `python bench.py scroll`, screen already full, FOR/NEXT loop included. Statements that do not scroll are unchanged.

| Test | 2.12 | Faster bank calls | + faster scrolling | Time saved since 2.12 |
|---|---|---|---|---|
| PRINT (empty line) | 52.59 | 51.77 | 29.11 | 45% |
| PRINT I | 59.98 | 58.21 | 35.54 | 41% |
| PRINT, 27 characters of text | 57.82 | 56.09 | 33.39 | 42% |
| PRINT (empty line), 40 columns | 62.31 | 61.48 | 34.23 | 45% |

## Faster screen clearing
Measured with `python bench.py clear`, FOR/NEXT loop included.

| Test | 2.12 | Before this change | Now | Time saved since 2.12 |
|---|---|---|---|---|
| CALL CLEAR | 32.80 | 31.56 | 15.96 | 51% |
| CALL CLEAR, 40 columns | 37.66 | 36.43 | 18.37 | 51% |
| DISPLAY ERASE ALL | 76.53 | 52.89 | 40.01 | 48% |
| PRINT TAB(10);"X" (scrolls) | 62.94 | 38.09 | 38.09 | 39% |

## Faster variables
Includes all earlier changes. FOR/NEXT loop included. "Many" = 36 other variables come first in the list.

| Test | 2.12 | Before this change | Now | Time saved since 2.12 |
|---|---|---|---|---|
| Empty loop, integer | 3.65 | 3.27 | 2.90 | 21% |
| J=K+1 (integer) | 11.15 | 9.94 | 8.63 | 23% |
| Empty loop, real | 4.58 | 4.31 | 3.62 | 21% |
| A=B+C (real) | 11.50 | 10.45 | 8.01 | 30% |
| A=B*C (real) | 11.91 | 10.85 | 8.42 | 29% |
| GOSUB/RETURN | 7.15 | 5.94 | 5.57 | 22% |
| I=I+1, IF..THEN (no FOR) | 14.01 | 12.01 | 11.00 | 22% |
| D(5)=C | 11.06 | 9.74 | 8.17 | 26% |
| A$="AB"&"CD" | 16.05 | 12.53 | 11.46 | 29% |
| CALL T(I) | 16.32 | 12.21 | 11.29 | 31% |
| A=B, many variables | 11.56 | - | 6.75 | 42% |
| J=K, many variables | 7.78 | - | 5.52 | 29% |
| LAST=D6, many variables | 15.33 | - | 8.26 | 46% |
| TOTALSCORE=TOTALSCORE+LAST, many | 22.42 | - | 12.15 | 46% |
| R$=Q$, many variables | 16.32 | - | 9.57 | 41% |

## Faster numbers, NEXT and value stack
Includes all earlier changes. FOR/NEXT loop included, so every test with an integer loop also gains about 1.1 from the faster NEXT.

| Test | 2.12 | Before this change | Now | Time saved since 2.12 |
|---|---|---|---|---|
| Empty loop, integer | 3.65 | 2.90 | 1.82 | 50% |
| J=K+1 (integer) | 11.15 | 8.63 | 6.91 | 38% |
| Empty loop, real | 4.58 | 3.62 | 3.57 | 22% |
| A=B+C (real) | 11.50 | 8.01 | 6.76 | 41% |
| A=B*C (real) | 11.91 | 8.42 | 7.17 | 40% |
| GOSUB/RETURN | 7.15 | 5.57 | 4.50 | 37% |
| I=I+1, IF..THEN (no FOR) | 14.01 | 11.00 | 9.58 | 32% |
| D(5)=C | 11.06 | 8.17 | 6.50 | 41% |
| A$="AB"&"CD" | 16.05 | 11.46 | 10.31 | 36% |
| CALL T(I) | 16.32 | 11.29 | 10.11 | 38% |
| A=B, many variables | 11.56 | 6.75 | 5.56 | 52% |
| J=K, many variables | 7.78 | 5.52 | 4.33 | 44% |
| LAST=D6, many variables | 15.33 | 8.26 | 7.07 | 54% |
| TOTALSCORE=TOTALSCORE+LAST, many | 22.42 | 12.15 | 10.90 | 51% |
| R$=Q$, many variables | 16.32 | 9.57 | 8.39 | 49% |

What changed:
- `OPERATOR_UNQUOTED_NUMBER`: whole numbers of 1 to 4 digits are converted directly; 2.12 called the console ROM every time the number was used.
- `FORNEXT_NEXT_STATEMENT`: an integer loop variable is stepped and compared in place.
- `VALUE_POP_TO_FAC` and `VALUE_POP_TO_ARG` share one shorter routine; `VALUE_PUSH_FAC` and `VALUE_EXPECT_TOKEN` are shorter.
- `VARIABLE_GET_VALUE_ADDRESS`: plain numeric variables skip the tests for special names.

## Faster integer math and strings
Includes all earlier changes, FOR/NEXT loop included. Measured with `python bench.py math strings ints flow vars calls`.

| Test | 2.12 | Before this change | Now | Time saved since 2.12 |
|---|---|---|---|---|
| Empty loop, integer | 3.65 | 1.82 | 1.68 | 54% |
| J=K+L (integer) | 10.17 | 5.86 | 5.26 | 48% |
| J=K*L (integer) | 10.27 | 5.96 | 5.32 | 48% |
| IF K=L (integer) | 9.60 | 5.55 | 5.02 | 48% |
| J=K+1 (integer) | 11.15 | 6.92 | 6.58 | 41% |
| Empty loop, real | 4.58 | 3.57 | 3.43 | 25% |
| A=B+C (real) | 11.50 | 6.76 | 6.47 | 44% |
| A=B*C (real) | 11.91 | 7.17 | 6.87 | 42% |
| GOSUB/RETURN | 7.15 | 4.50 | 4.18 | 42% |
| D(5)=C | 11.06 | 6.50 | 6.17 | 44% |
| C$=A$ | 12.46 | 7.37 | 5.56 | 55% |
| IF A$=B$ | 11.47 | 7.00 | 5.79 | 50% |
| C$=A$&B$ | 15.67 | 9.60 | 8.03 | 49% |
| C$=SEG$(A$,2,3) | 17.61 | 10.98 | 9.55 | 46% |
| J=LEN(A$) | 9.22 | 5.57 | 4.88 | 47% |
| C$=CHR$(65) | 12.72 | 7.86 | 6.38 | 50% |
| J=POS(A$,"L",1) | 15.32 | 9.90 | 8.90 | 42% |
| C$=STR$(K) | 15.22 | 10.18 | 9.10 | 40% |
| A$="AB"&"CD" | 16.05 | 10.31 | 8.39 | 48% |
| CALL T(I) | 16.32 | 10.11 | 9.50 | 42% |
| A=B, many variables | 11.56 | 5.56 | 5.25 | 55% |
| R$=Q$, many variables | 16.32 | 8.39 | 6.60 | 60% |

What changed:
- `OPERATOR_TEST_INTEGERS`: +, -, * and comparisons of two integers are done in place; a result that does not fit still goes through the old code and its warning.
- `CONVERT_FAC_TO_INTEGER`: whole numbers from 0 to 99 no longer need the console ROM.
- `FETCHVAL_TO_FAC`, `STRINGMEM_ALLOCATE` and `SOUND_POLL_INTERRUPTS` are called directly instead of through two bank calls.
- `BANKCOPY_COMPARE_BYTES_BANK_2` compares whole strings; 2.12 made two bank calls for every character.
- `BANKCOPY_COPY_STRING_BANK_2` copies strings a word at a time.
- `VARIABLE_FIND` and `VARIABLE_FIND_VALUE` handle plain variables themselves.

## Freeing memory
All sections of `math strings ints flow vars calls` were measured again after the space work: no change (within 0.3%).

## Drawing (bitmap mode)
`draw.a99` was written anew to free 616 bytes in bank 2. Seconds in MAME, whole BASIC statements:

| Test | 2.12 | before | now | less time than 2.12 |
|---|---|---|---|---|
| 20 lines | 1.85 | 1.68 | 1.59 | 14% |
| 10 circles | 1.50 | 1.40 | 1.26 | 16% |
| filled rectangle 141 x 61 | 2.48 | 2.47 | 2.29 | 8% |
| rectangle and FILL | 1.73 | 1.60 | 1.35, with the new FILL 0.32 | 81% |
| 100 x GCHAR in bitmap mode | 1.46 | 0.91 | 0.91 | 37% |

## DEF functions
The repair of errors inside `DEF` functions (BUGS.md 16 and 17) costs each call a little. Seconds in MAME for 100 times (`bench.py defs`):

| Test | 2.12 | before | now | less time than 2.12 |
|---|---|---|---|---|
| A=P (no parameter) | 1.16 | 0.62 | 0.63 | 46% |
| A=F(2) | 1.64 | 0.94 | 0.95 | 42% |
| A=H(2), H calls F | 2.46 | 1.47 | 1.47 | 40% |
| A=L("ABC"), string | 2.29 | 1.20 | 1.21 | 47% |

## A whole program: the TI-99/8 sales demo
`DEMO3M` from the XB II disk, one round, seconds in MAME (`program.py`, `progreport.py 212 fill`; `program.py --profile` and `progprof.py` show the routines). `RANDOMIZE` is taken out so that both draw the same.

`CALL FILL` was the slowest part by far: it read the screen again for every single pixel, about three times. It now looks at and fills 8 pixels together, and the pictures are the same as on 2.12, except that nothing stays empty any more in dotted areas and combs (BUGS.md 19). That last change cost no speed: 14.7 seconds instead of 14.5 for the lines with `CALL FILL`, 124.0 in total.

| | 2.12 | before the new FILL | now |
|---|---|---|---|
| lines with CALL FILL | 108.3 | 84.4 | 14.5 |
| all without pause loops | 247.6 | 193.8 | 124.0 |

```
check before RUN               1.82     1.72    6%
pause loops                   56.52    42.18   25%
logo                          29.77     3.92   87%
sine wave                     30.38    15.94   48%
moving lines + sprites        62.46    43.63   30%
graphs                        21.89     6.43   71%
text screens                   5.97     4.13   31%
bitmap, sprites, sound        88.83    44.01   50%
scrolling numbers              6.46     4.22   35%
all without pauses           247.59   124.01   50%
all with pauses 304.10172199999994 166.186672

slowest lines now: line, count 2.12/new, seconds 2.12, new
 10800   2700/2700      24.21    17.08   29% pause
   370    124/124       13.80    12.81    7% 
   490    300/300       14.13    11.49   19% 
   560      3/3         12.48     9.72   22% pause
   480    300/300       13.37     8.30   38% 
 10220     51/51         8.77     7.84   11% 
   530    300/300        8.21     5.39   34% 
   520    300/300        7.95     5.21   34% 
   510    300/300        7.76     5.21   33% 
   500    300/300        7.55     5.13   32% 
 10330     46/46         4.81     4.54    6% 
 10240     32/32         3.91     3.89    1% 
 10320     46/46         4.13     3.71   10% 
 10750    200/200        5.19     3.30   36% 
   880      1/1          4.28     3.27   23% pause
   790      1/1          4.28     3.27   23% pause
   390      1/1          4.16     3.24   22% pause
   320      1/1          4.16     3.24   22% pause
 10560      5/5         25.10     3.22   87% 
 10440      7/7         22.03     3.09   86% 
   280      1/1         28.45     2.86   90% 
 10470     32/32         2.83     2.50   12% 
 10250     32/32         2.80     2.47   12% 
   400      1/1         15.67     2.39   85% 
 10340     46/46         2.57     2.14   17% 
 10410     20/20         2.21     2.05    7% 
 10350     46/46         2.05     1.80   12% 
     0      1/1          1.82     1.72    6% 
 10040     32/32         2.11     1.69   20% 
   410      1/1          2.14     1.64   23% pause
 10530     12/12         1.39     1.29    7% 
   540    300/300        1.63     1.17   28% 
```

## Real multiply and the math functions
Milliseconds for one FOR/NEXT round in MAME, loop included (`bench.py math2`):

| Test | 2.12 | before | now | less time than 2.12 |
|---|---|---|---|---|
| SIN(1.23456789) | 80.2 | 76.2 | 39.9 | 50% |
| LOG(9.87654321) | 109.7 | 105.6 | 68.6 | 37% |
| EXP(1.23456789) | 85.0 | 81.1 | 51.5 | 39% |
| SQR(2) | 62.4 | 58.3 | 57.6 | 8% |
| A*D, 5 digit pairs each | 13.5 | 8.8 | 8.9 | 34% |
| A/D | 18.3 | 13.6 | 13.6 | 25% |

The console ROM multiply took 73% of a SIN. `realmath.a99` works with four decimal digits at a time: about 2.2 ms instead of 5.4 for two full numbers. Short numbers still go to the ROM. All digits are the same: 18000 random products (`tools/realcheck.py`) and `mame/features/mathdig.bas`.

SQR spends 32 of its 58 ms in the ROM divide, LOG 19 ms and EXP 10 ms. See the next section for dividing.

Sales demo: the sine wave takes 11.6 s (before 16.0, 2.12 30.4), everything without pauses 116.4 s (before 124.0, 2.12 247.6).

## Real divide
Milliseconds for one FOR/NEXT round in MAME, loop included (`bench.py math2`):

| Test | 2.12 | before | now | less time than 2.12 |
|---|---|---|---|---|
| F/E, 7 digit pairs each | 20.7 | not measured | 10.0 | 52% |
| F*E, 7 digit pairs each | 16.7 | not measured | 8.2 | 51% |
| SQR(2) | 62.4 | 57.6 | 39.5 | 37% |
| LOG(9.87654321) | 109.7 | 68.6 | 57.2 | 48% |
| EXP(1.23456789) | 85.0 | 51.5 | 45.4 | 47% |
| SIN(1.23456789) | 80.2 | 39.9 | 40.1 | 50% |
| 1.23456789/9.87654321 | 18.3 | 13.6 | 16.8 | 8% |

The fast divide takes about 4.1 ms instead of 8.7 for two full numbers (`tools/realcheck.py`). Divisors with one or two digit pairs still go to the ROM. The last line is a rare case: when the rest is 0 or very small, the ROM has to repeat the division to be sure of the last digit. That costs about 3 ms; it is expected for about 3 in 10000 random numbers, and always when a long division comes out even.

The room came from packing the character shapes. CALL GRAPHICS, CALL CHARSET and NEW need longer to unpack them: CALL GRAPHICS(1) takes 164 ms instead of 92, CALL CHARSET 41 instead of 18 (`bench.py charset`). Sales demo: the sine wave takes 10.9 s (before 11.6), all without pauses 116.3 s (before 116.4).

## Character shapes unpacked faster, 25 December 2026

`CHARCOLOR_WRITE_SHAPES` now does three rows for each word without counting or testing single rows. ms per call (`bench.py charset`):

| | Before packing | Packed, before | Now |
|---|---|---|---|
| CALL GRAPHICS(1) | 92 | 164 | 109 |
| CALL CHARSET | 18 | 41 | 23 |

CALL CHARSET could not be timed on 2.12 itself. Sales demo: all without pauses 115.8 s (before 116.3).

## The game KROAK, 25 December 2026

A second real program: KROAK from `dsdd2880.dsk` (in `My-XBIIc.zip`), a game with sprites, joystick and sound. `kroaktime.bin` is the game without RANDOMIZE. `kroak.lua` plays it by joystick, going by the BASIC line that runs. One game is 400 rounds of its counter. No shot hits in this run, so lines 530 to 670 are not measured.

    python bench/program.py --kroak DISK TAG              time per line
    python bench/program.py --kroak --profile DISK TAG    time per address, then: python bench/progprof.py TAG kroak
    python bench/annotate.py TAG MODULE [LABEL]           listing of a module with the share of time per instruction

Seconds for the same amount of play: ms per line times how often 2.12 ran it.

| Part | 2.12 | Now | Saved |
|---|---|---|---|
| Line 490, counter and butterfly wings (401 times) | 34.5 | 22.9 | 34% |
| Jump, lines 360-430 | 31.1 | 19.0 | 39% |
| Waiting for the joystick | 3.3 | 1.9 | 40% |
| Set-up | 2.6 | 1.8 | 34% |
| Shots | 2.6 | 1.8 | 33% |
| Turn and hop | 1.8 | 1.1 | 43% |
| Check before RUN | 2.2 | 2.1 | 4% |
| All, without the CALL SAY lines | 78.1 | 50.5 | 35% |

The CALL SAY lines (90, 320, 500) take 18.3 and 17.5 s. No speech synthesizer was connected.

Where the time goes during play, new build: sprite motion interrupt 20%, fetching tokens 11%, finding names 11%, numbers in the program text 5%, evaluating expressions 4%. The motion interrupt works through all sprites up to the highest number set moving, here 14, although only 2 or 3 move.

## Sprite motion and name search, 25 December 2026

The motion interrupt passes over sprites that stand still: 1.1 ms instead of 4.1 for KROAK (2 of 14 sprites move), 8.2 instead of 8.1 if all 28 move (simulated). A variable that is used moves to the second place of the list, so names in use are found quickly.

KROAK, seconds for the same amount of play:

| Part | 2.12 | Before | Now | Saved from 2.12 |
|---|---|---|---|---|
| Line 490, counter and butterfly wings | 34.5 | 22.9 | 18.9 | 45% |
| Jump | 31.1 | 19.0 | 15.1 | 51% |
| Waiting for the joystick | 3.3 | 1.9 | 1.5 | 54% |
| Set-up | 2.6 | 1.8 | 1.8 | 33% |
| Shots | 2.6 | 1.8 | 1.4 | 45% |
| Turn and hop | 1.8 | 1.1 | 0.9 | 54% |
| All, without the CALL SAY lines | 78.1 | 50.5 | 41.6 | 47% |

Finding variables (`bench vars`): the group with the shortest lists takes 7% longer (0.428 s instead of 0.402), the other four are 16 to 33% faster.

## IF, token fetch, whole numbers and interrupt check, 26 December 2026

- `IF` looks for its `ELSE` or the end of the line in one loop that stays in bank 0 (`PROGREAD_FIND_ELSE`). Before, every token passed over cost two bank switches.
- `TOKEN_FETCH_NEXT` always goes back to bank 3. Bank 1 has its own entry.
- Whole numbers of 1 to 4 digits are converted while they are read (`PROGREAD_WHOLE_NUMBER`), without copying them first. Numbers below 100 need no division.
- `SOUND_POLL_INTERRUPTS`, called at every statement, first looks whether an interrupt is waiting.

KROAK, seconds for the same amount of play:

| Part | 2.12 | Before | Now | Saved from 2.12 |
|---|---|---|---|---|
| Line 490, counter and butterfly wings | 34.5 | 18.9 | 17.3 | 50% |
| Jump, lines 360-430 | 31.1 | 15.1 | 12.6 | 59% |
| Check before RUN | 2.2 | 2.1 | 2.2 | 0% |
| Everything else | 10.3 | 5.5 | 5.0 | 51% |
| All, without the CALL SAY lines | 78.1 | 41.6 | 37.1 | 52% |

The demo program, without its pauses: 111.2 s, before 115.8 s (4% less). Its moving lines and sprites gain most, 8%. The check before RUN takes 1.81 s instead of 1.72: it fetches its tokens for bank 1, which now takes longer.

## Lines and filled rectangles, 26 December 2026

`DRAWLINE_LINE` collects the pixels that lie side by side in one screen byte and draws them together, with their color. Before, the byte was read, changed, written and colored for every pixel. A level line gains most, a line that is steeper than 45 degrees hardly anything: there every pixel is in another byte. The pixels are the same.

Seconds in MAME (`bench.py draw`; the statements without the rest of the program):

| Test | Before | Now | Saved |
|---|---|---|---|
| 20 lines, 245 wide and about 160 high | 1.55 | 1.33 | 14% |
| 10 circles | 1.23 | 1.23 | 0% |
| filled rectangle 141 x 61 | 2.30 | 0.63 | 73% |
| rectangle and FILL | 0.33 | 0.30 | 9% |
| 100 x GCHAR in bitmap mode | 0.88 | 0.88 | 0% |

The demo program, without its pauses: 108.5 s, before 111.2 s (2% less), 2.12 247.6 s: 56% saved. Moving lines with sprites: 38.1 s, before 40.2 s. KROAK draws no lines: still 37.1 s.

## Speech, 26 December 2026

The search for a word reads the names in the speech ROM in one go. Before, the address was sent again (5 writes and a wait) for every character. Without a synthesizer `CALL SAY` skips its words. The speaking itself takes the same time.

Seconds in MAME:

| Test | 2.12 | Now | Saved |
|---|---|---|---|
| 100 x `CALL SPGET("SPACES",A$)` | 9.0 | 7.6 | 15% |
| `SAY` of 5 words and a digit, one `SPGET`, two direct strings, without a synthesizer | 18.2 | 0.15 | 99% |

## Arguments of built-in subprograms and steep lines, 26 December 2026

Most of the time of a short `CALL` went into its arguments. Whole numbers of 1 to 4 digits are now put in the list directly (`SYSCALL_STEP_NUMBER`), without going through the evaluation of expressions. For lines steeper than 45 degrees the video address is stepped from pixel to pixel instead of being worked out for each (`DRAWLINE_LINE_STEEP`).

Seconds in MAME (`bench.py sprites drawcall`, with the FOR loop):

| Test | 2.12 | Before | Now | Saved from 2.12 |
|---|---|---|---|---|
| 100 x `CALL SPRITE`, one sprite | 1.92 | 1.09 | 0.92 | 52% |
| 100 x `CALL SPRITE`, two sprites with speed | 3.67 | 2.10 | 1.75 | 52% |
| 100 x `CALL LOCATE` | 1.48 | 0.85 | 0.76 | 49% |
| 100 x `CALL MOTION` | 1.40 | 0.82 | 0.75 | 46% |
| 100 x `CALL SPRITE` with real variables | 1.96 | 1.14 | 1.02 | 48% |
| 100 x `CALL POSITION` | 1.62 | 1.06 | 1.02 | 37% |
| 100 x `CALL DRAW` of one point | 1.84 | 1.05 | 0.94 | 49% |
| 30 steep lines | 2.29 | 1.87 | 1.56 | 32% |
| 100 x `CALL DRAWTO` | 1.55 | 0.92 | 0.83 | 46% |
| 100 x `CALL POINT` | 1.36 | 0.80 | 0.77 | 44% |
| 30 x `CALL DRAW` of two short lines | 1.21 | 0.67 | 0.62 | 49% |

`HCHAR` on text screens writes on without setting the video address again for each character. Seconds (`bench.py hchar`; for the first test add all sections before the last one):

| Test | 2.12 | Before | Now | Saved from 2.12 |
|---|---|---|---|---|
| 10 x `HCHAR` and 10 x `VCHAR` of 768 characters | 1.75 | 1.59 | 1.30 | 26% |
| 50 x `CALL CHAR` of one character | 0.93 | 0.66 | 0.64 | 32% |

## Start of statements and lines, 26 December 2026

The first token of a statement and the one behind a keyword are read in one visit to the program bank (`PROGREAD_STATEMENT_START`), at the start of a line together with its entry in the line table (`PROGREAD_LINE_START`). Before, these were two and four visits.

Time saved, compared with the build before (`bench.py ints flow vars strings`):

| Program | Saved |
|---|---|
| Many short lines (`flow`, section 2) | 11% |
| Empty loop | 6% |
| Whole numbers | 1 to 3% |
| Real variables | 1 to 2% |
| Strings | 1 to 2% |

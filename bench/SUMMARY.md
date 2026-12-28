# Speed: 2.12 and 3.00 side by side
One line for each change, with the last time measured. Collected from `RESULTS.md`, which has all steps in between; nothing was timed again for this table.
All times are from MAME, not from a real TI. Times per statement include the `FOR` loop around it. A test also gains from the other changes, so the
last column is the total gain since 2.12 and not the share of that one change.

## Whole programs
| Program | 2.12 | 3.00 | Time saved |
|---|---|---|---|
| Game KROAK, without its speech lines | 78.1 s | 37.1 s | 52% |
| TI-99/8 sales demo, without its pauses | 247.6 s | 108.5 s | 56% |

## By change
| Code (`src/*.a99`) | Change | Test | 2.12 | 3.00 | Time saved |
|---|---|---|---|---|---|
| `bankcall` | Shorter switching between memory banks | `CALL T(I)`, own subprogram | 16.32 ms | 9.50 ms | 42% |
| `token`, `progread`, `parse` | First tokens of a statement read in one visit to the program bank | Empty loop, whole numbers | 3.65 ms | 1.68 ms (a) | 54% |
| `progread` | `IF` finds its `ELSE` or the line end in one loop | KROAK jump (many `IF`s) | 31.1 s | 12.6 s | 59% |
| `branch`, `value` | Shorter value stack routines | `GOSUB` and `RETURN` | 7.15 ms | 4.18 ms (a) | 42% |
| `fornext` | Whole-number loop variable stepped in place | Empty loop, real variable | 4.58 ms | 3.43 ms (a) | 25% |
| `variable` | Faster name search; a used name moves forward in the list | `A=B` with 36 other variables | 11.56 ms | 5.25 ms (a) | 55% |
| `operator` | Whole-number + - * and compare done in place | `J=K*L` | 10.27 ms | 5.32 ms (a) | 48% |
| `operator`, `progread` | Whole numbers in the program converted directly | `J=K+1` | 11.15 ms | 6.58 ms (a) | 41% |
| `variable`, `convert` | Array subscripts without the console ROM | `D(5)=C` | 11.06 ms | 6.17 ms (a) | 44% |
| `realmath` | New multiply, four digits at a time | 7 digit pairs x 7 digit pairs | 16.70 ms | 8.20 ms | 51% |
| `realmath` | New divide | 7 digit pairs / 7 digit pairs | 20.7 ms | 10.00 ms | 52% |
| `realmath` | Same | `SIN` | 80.2 ms | 40.1 ms | 50% |
| `realmath` | Same | `LOG` | 109.7 ms | 57.2 ms | 48% |
| `realmath` | Same | `EXP` | 85.0 ms | 45.4 ms | 47% |
| `realmath` | Same | `SQR` | 62.4 ms | 39.5 ms | 37% |
| `fetchval`, `stringmem` | Strings copied by words, fewer bank switches | `C$=A$` | 12.46 ms | 5.56 ms (a) | 55% |
| `bankcopy` | Whole strings compared at once | `IF A$=B$` | 11.47 ms | 5.79 ms (a) | 50% |
| `stringmem`, `stringfn` | Same as for copying | `C$=SEG$(A$,2,3)` | 17.61 ms | 9.55 ms (a) | 46% |
| `variable` | `DEF` functions, by way of the changes above | `A=F(2)`, 100 times | 1.64 s | 0.95 s (a) | 42% |
| `vdp` | Screen scrolled in larger pieces | `PRINT I`, scrolling | 59.98 ms | 35.54 ms (b) | 41% |
| `vdp` | Faster screen clearing | `CALL CLEAR` | 32.8 ms | 15.96 ms (b) | 51% |
| `chario` | Characters written on without a new address | `HCHAR` and `VCHAR`, 768 characters, 10 times each | 1.75 s | 1.30 s | 26% |
| `syscall`, `callargs` | Plain numbers in a `CALL` taken over directly | `CALL SPRITE`, 100 times | 1.92 s | 0.92 s | 52% |
| `syscall`, `callargs` | Same | `CALL LOCATE`, 100 times | 1.48 s | 0.76 s | 49% |
| `draw`, `drawline` | Pixels in one screen byte drawn together | 20 lines | 1.85 s | 1.33 s (c) | 28% |
| `drawline` | Address stepped from pixel to pixel | 30 steep lines | 2.29 s | 1.56 s | 32% |
| `drawline` | Same as for lines | Filled rectangle | 2.48 s | 0.63 s (c) | 75% |
| `draw` | Rewritten | 10 circles | 1.50 s | 1.23 s (c) | 18% |
| `fill` | Rewritten: 8 pixels at a time | Rectangle and `CALL FILL` | 1.73 s | 0.30 s (c) | 83% |
| `motion` | Sprites that stand still are passed over | Motion routine, 2 of 14 sprites moving | 4.10 ms | 1.10 ms (d) | 73% |
| `speech` | Vocabulary read in one go | `CALL SPGET`, 100 times | 9.00 s | 7.60 s | 16% |
| `speech` | Words skipped if there is no synthesizer | `CALL SAY` test without synthesizer | 18.20 s | 0.15 s | 99% |

- (a) Measured before the last changes to token reading and statement start. Those saved another 1 to 6% (11% with many short lines), so 3.00 should be a little faster than shown.
- (b) Measured before the later changes to variables and numbers; 3.00 should be a little faster than shown.
- (c) 2.12 was timed as whole statements, the last measurement without the rest of the program. The difference between the two methods is about 3%.
- (d) The first figure is the build just before this change, not 2.12. The routine had not been changed until then.

## Slower or unchanged
| Code | Reason | Test | Before | 3.00 |
|---|---|---|---|---|
| `charcolor` | Character shapes are stored packed, to free memory for the new math | `CALL GRAPHICS(1)` | 92 ms | 109 ms |
| `charcolor` | Same | `CALL CHARSET` | 18 ms | 23 ms |
| `prescan` | Reads tokens a little slower since the others read them faster | Check before RUN, sales demo | 1.82 s | 1.81 s |

"Before" is the build before packing for the first two lines, and 2.12 for the last.

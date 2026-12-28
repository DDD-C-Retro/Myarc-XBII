# Myarc XB II v2.12 - initial memory map
Addresses are those of the original 2.12. In `src/` code has moved; see `build/xbii.lst`.

Status: first pass. "Confirmed" = read directly from code. "Inferred" = likely, still to be checked.

## Boot sequence (confirmed)
1. Card EPROM (>4000 DSR) writes a cartridge header and stub into cart RAM at >6000 (EPROM >5CB6).
2. Menu item "128K BYTE O.S." copies utilities (VDP access, DSRLNK) to >7DF8->7FFF and jumps to >7DF8.
3. That stub loads `128KOS`, trying RD, then DSK1-DSK5. File header is 3 words: >7C00, >0200, >7C00;
   code follows at offset 6 and loads at >7C00.
4. `128KOS` loads XBII1-XBII7 using the 3-byte entries at >7D13 (address, length, bank), then does B @>A000.

## Load map (confirmed from the table at >7D13; lengths match the files)
| File  | Address       | Bank | Contents seen so far |
|-------|---------------|------|----------------------|
| XBII1 | >2300->3FFF   | 1    | Keyword and CALL-name tables |
| XBII2 | >2000->3FFF   | 2    | Character patterns, other code |
| XBII3 | >2000->3FFF   | 3    | Interpreter code |
| XBII4 | >A000->BFFF   | 3    | Entry point >A000, messages, version string |
| XBII5 | >C000->DFFF   | 3    | Parser / statement loop |
| XBII6 | >E000->FFFF   | 3    | Interpreter code |
| XBII7 | >6000->7BFF   | cart | Always-visible common code; replaces the boot stub |

Bank 0 holds the BASIC program text (the token fetch at >626A always selects it). A bank is 32K: >2000->3FFF plus >A000->FFFF.

## SAMS version
Page number = 16 * bank + first digit of the address; the banks have the same contents as above.
| File | Address | Page |
|---|---|---|
| XBSAMS, XBSAMSEA | >7BFA->7FFF | cart: loader |
| XBSAM1 | >2300->3FFF | >12, >13; the first 8 bytes of the file are a mark and are not loaded |
| XBSAM2 | >2000->3FFF | >22, >23 |
| XBSAM3 to XBSAM6 | >2000->3FFF, >A000->FFFF | >32, >33, >3A->3F |
| XBSAM7 | >6000->7BFF | cart |
| XBSAM8 | >E000->E3FF | >10: file routines |

## Fixed locations
| Address | Meaning |
|---------|---------|
| >60DC / >60DE | Current bank / previous bank |
| >7FFA | CRU base used for bank select |
| >7FFC->7FFF | Bank values 0,1,2,3 for LDCR |
| >832C | Program text pointer |
| >8342 | Current token (also R8) |
| R9, R10 | Software stacks |

## Hot routines (static call counts from a linear disassembly, not run-time profiling)
| Address | Calls | Purpose |
|---------|-------|---------|
| >6200 | 291 | Call by index: BL @>6200 / DATA >0bnn. Low digit of the high byte = bank to select (0-3; higher = no switch), nn = entry in the table at >6144 |
| >623C | -   | Bank switch |
| >626A | 129 | Fetch next token: select bank 0, read a byte, restore the bank |
| >D1BC | 37  | Expression parser (inferred) |
| >D272 | -   | Statement loop (inferred) |

## Open questions
- XBII7 contains "WDS1.139.SAVXB/OBJ" and CALL LOAD("WDS1.139.SAVXB/OBJ"). Inferred: this 2.12 image was saved
  from a running system, so it may contain leftover run-time data.
- RESOLVED: XBII3 >3650->3FFF is NOT free. The value stack runs there (limit check against >4000 at >C9FE).
- CORRECTED: XBII2 >3600->3FFF is NOT free. `MEMINIT_FILE_TABLE` (>683E, called with bank 2 selected) keeps eight 64-byte open-file records at >3600->37FF and eight 256-byte buffers at >3800->3FFF. Only the bytes saved in the file are leftovers. No large free area is known now.
- The card ROM (entry >4010) selects bank 0 and jumps through words 0, 2 and 4 of the table at >6080: beep, error honk, keyboard scan. That table must not move.
- `src/` no longer has the routine at >6200 or its table at >6144; see README, "Calling another bank".
- >7D9C->7DEE is the row buffer for scrolling and clearing the screen in 2.12. In `src/` the scroll borrows >8300 up as row buffer and keeps the old contents at >7D9C; clearing needs no buffer.
- Filler in 2.12: 12 bytes at >FFEC (XBII6) and 32 bytes at >3FE0 (XBII1).
- 2.11 -> 2.12: code moved, so a byte compare is not useful. Needs a disassembly-level compare.

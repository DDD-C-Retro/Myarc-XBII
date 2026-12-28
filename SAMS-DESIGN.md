# XB II 3.01 on the SAMS card - design
Status: designed and built on 26 December 2026. On 27 December 2026 all tests in MAME passed. Released as part of 3.01; the speeds below were measured with 3.00 code.
"Measured" = tested in MAME 0.283 for this design. "Estimate" = calculated from measured parts. Nothing was tested on a real TI.

## Decisions
| Question | Decision | By |
|---|---|---|
| Always-visible code and variables, >6000->7FFF | A cartridge with 8K of RAM at >6000, as the Myarc version needs. No FinalGROM version | User |
| Source | One tree, `src/`. The card is chosen when building | User |
| Switching | Map only the 4K pages that a routine needs, not all eight | Agreed |
| Space for the extra SAMS code | Move the file routines out of cartridge RAM, in the SAMS build only | Agreed |
| Start | From TI BASIC, without the Editor/Assembler GROM: `OLD DSK1.XBSAMS`, `RUN`. Alternative: Editor/Assembler option 5, `DSK1.XBSAMSEA` | User |
| Title of the SAMS build | `MYARC BASIC V3.01 SAMS ED`. `CALL VERSION` gives 301. Both numbers are always those of the Myarc version | User |
| File names | Every SAMS file has a name that the Myarc loader never asks for, and the SAMS loader checks the first file | User |

Cartridge: a plain SuperSpace, RAM only. No GROM is needed: TI BASIC in the console starts everything, see "Loader and start".

Later option, not designed here: a version that needs no RAM in the cartridge.

With 8K of RAM at >6000, all modules and variables in cartridge RAM keep their place. Only the file routines move.

## How the cards differ
| | Myarc | SAMS |
|---|---|---|
| Unit | 32K bank: >2000->3FFF and >A000->FFFF together | 4K page, eight of them, each with its own register |
| Select | One `LDCR` of 4 bits | One `MOV` per page to >4004, >4006 and >4014->401E |
| Reaching the switch | Always | Only while CRU bit >1E00 is on: the registers then take the place of a card ROM at >4000 |
| Card ROM | Yes: beep, honk, key scan, loader | None |

Facts about SAMS, all measured in MAME unless marked:
- CRU >1E00 bit 0 shows the registers, bit 1 turns mapping on.
- With mapping off the card is a plain 32K. With pages >02, >03 and >0A->0F mapped it shows the same memory.
- The mapping stays on when the registers are hidden.
- The page number is the high byte of the word. Always write a whole word with low byte 0: a 4 MB card uses the low byte for more address bits (MAME source).
- After a reset both CRU bits are off, so the console sees a plain 32K (MAME source).

## Pages
Page number = bank * 16 + first digit of the address. The four banks need 256K, so every 1 MB or 4 MB card will do. A 128K card will not.

| Bank | >2000->3FFF | >A000->FFFF | Contents |
|---|---|---|---|
| 0 | >02, >03 | >0A->0F | Assembly routines; BASIC program |
| 1 | >12, >13 | >1A->1F | Code; variables |
| 2 | >22, >23 | >2A->2F | Code, file table and buffers; strings |
| 3 | >32, >33 | >3A->3F | Code, value stack; code |
| extra | - | >10 (at >E000) | File routines, see "Space" |

Bank 0 is the plain 32K, so assembly programs and `BYE` find normal memory without extra work.

## What each switch really needs
A test build recorded, for every bank select, which pages were used before the next one: 30 test scripts, the game KROAK and the sales demo, together 8.6 million selects (most of them while waiting for a key). The result:

- **Reading the program, a variable or a string touches one page**, at times also the next one. The code that reads is in cartridge RAM, so all other pages can stay as they are.
- **Routines in banks 1 and 2 need the two low pages.** Their code is there. The high pages keep showing bank 3.
- Only a few routines need all high pages.

| Kind | Call sites | Pages |
|---|---|---|
| One value | `TOKEN_FETCH_NEXT`, `PROGREAD_NEXT_DATA_BYTE`, `BANKCOPY_READ_...`, `BANKCOPY_WRITE_...`, `FETCHVAL_TO_FAC` (one page for the variable, one for the string) | 1 |
| A few bytes | `PROGREAD_LINE_START` (line table, then the line), `..._STATEMENT_START`, `..._NEXT_WORD`, `..._WHOLE_NUMBER`, variable name, `..._READ_VARIABLE_TO_FAC`, `..._WRITE_FAC_TO_VARIABLE` | 1, and the next one |
| Up to 255 bytes | `BANKCOPY_COPY_...`, `BANKCOPY_COMPARE_...`, `PROGREAD_FIND_ELSE`, `STRINGMEM_ALLOCATE` | 1, and the next one, for each address that is not in cartridge RAM or scratchpad |
| Code only | Calls to bank 1 or 2: tokenizer, `LISTLINE`, `NUMFORMAT`, graphics, sprites, speech, file table; `ARITH_RUN_IN_BANK_2` | 2 low |
| Code and variables | `NAMEFIND_...`, `PRESCAN_SCAN_PROGRAM` | 2 low and all high pages with variables |
| Whole area | `STRINGMEM_COLLECT_GARBAGE`, `ROMTEXT_...`, `MEMINIT_CLEAR_...`, moving program lines, loading and saving | 6 high |
| Part of it | `LINEFIND_SEARCH`: the pages with the line table. Search for a variable: up to the last page with variables | as many as it takes |
| Everything | `CALL LINK`, `CALL LOAD`, a user interrupt routine, the loader | 8 |

Which pages are there when a routine runs:
- `SYSDATA_CURRENT_BANK` is the bank of the low pages. The high pages are of the same bank, but for bank 2 they are of bank 3. A routine in bank 2 that needs the strings asks for them and puts bank 3 back: `CALL FILL` for its large list, `MEMINIT_FILE_TABLE`, `ROMTEXT_...`, garbage collection.
- A routine that borrows a page always puts back the page of bank 3, which is right for nearly all callers and needs no look-up. The few callers in bank 1 or 2 put theirs back themselves.
- Something that lies across a page border works in most tests and fails now and then. So each routine that reads more than one word maps the next page, too. The scripts `pageprog`, `pagetab`, `pagevar` and `pagestr` test this.

## Speed
Measured, in cycles of a 3 MHz processor, code at >6000 and registers in scratchpad:

| Operation | Myarc | SAMS |
|---|---|---|
| Select a bank for a call | 82 | 108 (two low pages) |
| Select all pages of bank 3 | 82 | about 280, was 428 |
| `TOKEN_FETCH_NEXT` complete | 242 | 296 |
| Map the page of an address and the next one | - | 214 |

Whole programs, timed on 27 December 2026. "First" is the SAMS build before the changes below, "now" the one after them. KROAK reacts to time, so its lines do not run equally often each time; the percentages are for equal numbers of lines.

| Program | 2.12 Myarc | 3.00 Myarc | SAMS first | SAMS now | Slower than 3.00, first / now |
|---|---|---|---|---|---|
| KROAK, without speech | 78.1 s | 35.6 s | 39.3 s | 38.4 s | 13.6% / 7.6% |
| Sales demo, without pauses | 247.6 s | 103.4 s | 110.3 s | 107.3 s | 6.7% / 3.8% |

Parts of the language, slower than 3.00 on Myarc: short loops, `IF`, variables, strings and simple math 9 to 14% (first 19 to 23%); `DEF`, sprites 9% (first 16 to 18%); `SIN`, `LOG` and the like 5%; drawing, scrolling, clearing, own subprograms 1 to 7%.

What was changed after profiling:
- `LWPI >4000` makes the page registers of the card the workspace: R2 is the register for >2000, R10 that for >A000. `LI` then switches a page in 24 cycles, `MOV` takes 54. Used where the page is known.
- Looking up a variable name switches two pages: the one with `NAMEFIND`, and >A000. Only with more than 4K of variables `NAMEFIND_SHOW_PAGES` shows the others.
- `CALL` looks up its name the same way. Before, it switched all eight pages twice.
- Reading and writing a number switches >A000 without calculating the page, if the variable is there.

What is left: `TOKEN_FETCH_NEXT` runs 28,000 to 39,000 times in these programs and takes 54 cycles more each time. Reading the program switches a second page, which is needed only at a page border. A test for the border takes 74 cycles and saves 108, so it gains little for its bytes.

## The hardware layer
Two files with the same macro names. Nothing outside them knows the card:

- `memcard-myarc.a99` replaces `card.a99`: the addresses at >7FE6->7FFF, and macros that make one `LDCR` each.
- `memcard-sams.a99`: CRU address, registers, page tables, and macros that make `MOV`s.

`main.a99` takes one of them:

           .ifdef SAMS
           COPY "memcard-sams.a99"
           .else
           COPY "memcard-myarc.a99"
           .endif

The macros say what is needed, not how. Myarc makes the same instruction of nearly all of them, or nothing. Both files list them in their header, with the same names. `pageswitch.a99`, only in the SAMS build, has the page tables and the routines behind the longer macros.

SAMS needs the address before it can choose the page. Where the order of instructions had to differ, the source has an `.ifdef` with two short versions, or a macro that does both (`memcard_point_page`).

`build.bat` builds for Myarc. `build.bat sams` adds `-D SAMS` and writes `build\sams\`. The frozen versions build as before.

Each hardware file holds complete macros of its own, because the xdt99 manual warns not to put `.defm` inside `.ifdef`.

## Card ROM functions
- `CARDROM_BEEP`, `CARDROM_HONK` and `CARDROM_SCAN_KEYBOARD` only pass through the ROM: it selects bank 0 and jumps back to `SOUND_BEEP`, `SOUND_HONK` or `KEYSCAN_SCAN_KEYBOARD` in cartridge RAM. SAMS jumps there directly, which is shorter and faster.
- `SBZ -1` (card ROM off) in `device`, `keyscan` and `sound` becomes a macro that is empty for SAMS.
- `MEMCARD_VMBW` to `MEMCARD_DSRLNK` are used only by the loader. The SAMS loader has routines of its own, written new.
- `CALL LINK` programs that call DSRLNK, KSCAN and so on use the routines in `asmrun` and `device`. They need no change.

## Registers and card ROMs
The register window takes the place of the card ROMs at >4000. Another card must never be on together with it.
- Shown: all the time while the interpreter runs. That saves two CRU instructions per switch.
- Hidden: before interrupts are let in, before a device is called, before an assembly program runs, before `BYE`. Shown again afterwards.
- A search through the card ROMs ends with `SBZ 0` at every address, >1E00, too. So after each one the window must be shown again, not assumed.
- Register 0 stays 0: a search takes >AA at >4000 for a card ROM.

## Interrupts
- The interpreter runs with interrupts off, so a switch of several `MOV`s cannot be interrupted.
- They are let in only by `SOUND_POLL_INTERRUPTS`, the key scan and the speech routines. The standard interrupt routine `MOTION_INTERRUPT` is in cartridge RAM and needs no pages. Bank 0 is mapped only if a user routine is set (`CARTVARS_USER_INTERRUPT`); Myarc always selects it.
- Assembly programs may have interrupts on when they call `NUMASG`, `STRREF` and so on. Those entries turn them off before the registers are shown. The `RTWP` at the end brings back the setting of the caller.

## Space
SAMS code is longer, and cartridge RAM was full. So in the SAMS build the file routines (`file.a99`, `fileclose.a99`, `fileop.a99`, about 1000 bytes) are in page >10, shown at >E000 while a file operation runs. `FILECALL_OPERATION` in cartridge RAM calls them. The addresses that `device` and assembly programs use (`vectors.a99`) stay in cartridge RAM. In the Myarc build the same modules are in cartridge RAM, in their old order.

The 8 bytes for the longer title come from two instructions for the Myarc card at `STARTUP_ENTRY` that SAMS does not need.

| Free in the SAMS build | Bytes |
|---|---|
| Cartridge RAM | 24 |
| Page of the file routines | 48 |
| Bank 1 | 70 |
| Bank 2 | 52 |
| Bank 3, low / high | 28 / 2 |
| Loader | 4 |

## Loader and start
There are two ways to start, both on the same disk. They bring the same loader to >7C00 and are the same from there on.

### From TI BASIC
Works with every cartridge that has RAM at >6000. The user types:

    OLD DSK1.XBSAMS
    RUN

`XBSAMS` is a TI BASIC program file with our loader behind it. It does what the EPROM of the Myarc card did: bring the first code into the RAM at >6000.

How it gets out of TI BASIC:
1. Four `CALL HCHAR` statements put known bytes on the screen.
2. A `CALL` follows with a name of 182 bytes. The console takes a length above 127 for a negative number, so its length check lets it pass, and copies the name to >834A and up, over its own registers at >83E0.
3. The copy loop then reads its next bytes from the screen, and they send it to >8364, into the name. The machine code there copies the loader from video memory to >7C00 and jumps to it.

It finds the loader through the address of the line table at >8330, so the program may be anywhere in video memory.

Tested in MAME with a SuperSpace without GROM, a SAMS card and the TI disk controller: `RUN` starts our code at >7C00, the RAM at >6000 and the SAMS registers answer. The same with `CALL FILES(1)`, `CALL FILES(9)` and an RS232 card added. Not tested: a V2.2 console and a real TI. The method uses TI BASIC and no cartridge program list, which is what V2.2 blocks, so it should work there.

The method comes from the brothers Riccardo and Corrado Tesio, with improvements by senior_falcon and Eric Lafortune. Our code is written new; the names go in the header of the module. Lafortune's Breakout is under the GPL, so nothing is copied from it.

### From Editor/Assembler
For a cartridge that also has the Editor/Assembler GROM, such as the SuperSpace II: option 5, `RUN PROGRAM FILE`, then `DSK1.XBSAMSEA`. The file is the same loader with the 3 header words of a program file: 0, length, >7C00.

Tested in MAME with the SuperSpace II and a SAMS card: option 5 loads to >7C00 and starts the same trial code.

### The loader
The loader then:
1. Checks that there is RAM at >6000. Looks for the SAMS card: it shows one page of each bank at the same address, writes a different word in each and reads them back, which needs 256K. If not: a message, and wait for a key to go to the title screen.
2. Loads `XBSAM1` to `XBSAM8`.
3. Maps bank 3 and goes to `STARTUP_ENTRY`.

TI BASIC adds >60 to every character on the screen, Editor/Assembler does not; each start tells the loader what to add. From Editor/Assembler it uses the disk that `XBSAMSEA` came from. TI BASIC keeps no trace of that, so it tries `DSK1` to `DSK5`.

The name that leaves TI BASIC also goes over addresses that the disk card and the console need, first of all >8370, the end of free video memory. `basicstart.a99` sets them again before it goes to the loader.

The loader must end at >7FFA. The Editor/Assembler copies 6 bytes more than the length of the program, and behind >7FFF is scratchpad.

**The two versions cannot load each other's files:**
- Names: the Myarc card loads `128KOS` and `XBII1` to `XBII7`. No SAMS file has one of these names, so the Myarc loader cannot load one unless the user renames it.
- Check: `XBSAM1` starts with 8 extra bytes: the text `XBSAMS`, and a build number. The loader reads the file into video memory and compares them before it copies anything. The number also finds a disk with files of different builds. If they differ: the message `NOT AN XB II SAMS FILE`, and wait for a key to try again. The loader does not copy the 8 bytes to memory.
- Only the first file is checked, because the others fill their 32 sectors completely.
- `XBSAMS` or `XBSAMSEA` started on a console with a Myarc card and no SAMS card stops at step 1, with a message.

Both files are built by xas99 alone and share the source of the loader. The TI BASIC part is a module of its own, `basicstart.a99`. Its size gives the addresses in it, and the build stops if the name is not at an even address. Different file names let both versions live on one disk.

## What users will notice
- About 4 to 8% slower than on a Myarc card in whole programs.
- The same memory for program, variables and strings.
- The RAM disk and other devices of the Myarc card ROM do not exist.
- An assembly program that uses SAMS itself must put the mapping back before it returns.

## Tests, in MAME only
- The full suite, 103 scripts, passes on SAMS and on Myarc: 65 give exactly the screens of the 2.12 reference, 38 the screens recorded for them. `serbreak` has its own record for SAMS: while CLEAR is held it prints a different number of `>` lines, because the key scan is faster.
- The boot test gives the same screens on 2.12, Myarc and SAMS.
- `pageprog`, `pagetab`, `pagevar` and `pagestr` move a program, its line table, variables and strings over page borders in small steps. They were tried on a build with a mistake put in on purpose (never the next page): all four find it. `pagebig` has variables over more than three pages, with arrays, `DEF` and nested own subprograms.
- At the end of each script with `--sams` the test compares the code of the interpreter in the memory of the card with the files. A routine that forgets a page may write there and read the same wrong place back, so that its result looks right.
- Loader: start from TI BASIC and from Editor/Assembler option 5, both from drive 2; no SAMS card; the Myarc file `XBII1` under the name `XBSAM1`; `XBSAM1` of an older build; `XBSAM3` missing; `BYE` back to the title screen.

Not tested: a real TI, a real SAMS card, a V2.2 console, assembly programs that use SAMS themselves.

## Questions
None open. The user agreed to the design on 26 December 2026.

## Sources
MAME: [samsmem.cpp](https://github.com/mamedev/mame/blob/master/src/devices/bus/ti99/peb/samsmem.cpp), [cartridges.cpp](https://github.com/mamedev/mame/blob/master/src/devices/bus/ti99/gromport/cartridges.cpp). xdt99 3.5.0 manual, chapter "Preprocessor". [Breakout](https://github.com/EricLafortune/Breakout) by Eric Lafortune, for the way out of TI BASIC. Nouspikel's SuperAMS page and the AtariAge threads, also 184559 about V2.2 consoles, could not be opened from here; check them, or a real card, before a release.

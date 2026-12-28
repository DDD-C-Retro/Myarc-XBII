# Myarc Extended BASIC II for the TI-99/4A
Version 3.00. The assembly source of Myarc Extended BASIC II, one module for each function, with a comment on each line.

## Versions
| Tag | What it is |
|---|---|
| `v2.12` | The original 2.12, rebuilt as readable source. Builds the same bytes as the original |
| `v3.00` | Errors fixed (see `BUGS.md`) and much faster (see `bench/SUMMARY.md`) |

## Build
Needs Windows, Python 3 and [xdt99](https://github.com/endlos99/xdt99). Tested with xas99 3.4.0 and xdm99 3.5.0.
1. Set `XDT99` to your xdt99 folder, or unpack xdt99 as `xdt99\` in this folder.
2. Run `build.bat`. It assembles with xas99 and makes the disk with xdm99.

Results in `build\`: the eight program files `128KOS` and `XBII1` to `XBII7`, the disk `XBII.dsk` (sector image) and the listing `xbii.lst`.

## Files
- `src/` - the source, one module per function. `main.a99` lists every module in memory order.
- `base/` - the original 2.12 disk, as a sector image and as a PC99 image. The build replaces the program files on a copy of the first.
- `files-2.12/` - the eight program files of the original 2.12, to compare with.
- `src/LABELS.txt` - old label to new label, as of the split into modules.
- `src/REVIEW.txt` - values not proven to be an address or a plain number.
- `BUGS.md` - bugs found in 2.12 so far, and which ones are fixed.
- `ERRORMESSAGES.md` - how the error messages are packed, unpacked and changed.
- `MEMORY-MAP.md` - what is where in memory.
- `mame/` - tests in MAME. `bench/` - measurements. `tools/` - small helper programs.

## Files that are not here
The tests need these. They belong to others, so they are not in this repository:
- `mame/roms/`: `ti99_4a.zip`, `ti99_fdc.zip`, `ti99_myarcmem.zip`, `ti99_rs232.zip` and `ti99_speech.zip`, the ROMs for MAME.
- `mame/supersp2myxbii.rpk`: a SuperSpace cartridge (8K of RAM at >6000) with the Editor/Assembler GROM `phm3055g.bin`.
- `bench/kroaktime.bin`: the game KROAK without its `RANDOMIZE`, for `bench/program.py --kroak`.

## Optional checks (Python, not needed to build)
- `python mame/featuretest.py` - run the BASIC scripts in `mame/features` on the original and the new build and compare screens and video memory. Pass script names to run only some; all of them take about an hour. Scripts with a line `#speech` run with a speech synthesizer (its ROM is `mame/roms/ti99_speech.zip`); the words and data it is told to speak are compared, too. A line `#disk locked NAME` puts a write-protected file on the disk first, and `#disk free N` leaves only N free sectors. The disk tests are `filefix`, `filemode`, `fileseek`, `filelock`, `filefull`, `files`, `relfile`, `dispfile`, `fileerr`, `closeerr`, `save` and `merge`.
  Scripts with a `.expect` file (`fixes`, `limits`) test things that differ from 2.12 on purpose; they are compared with that file. After a wanted change, check the screens with `--show`, then record them with `--accept`.
- `python tools/check.py` - list which files differ from 2.12; also writes `build/XBII-pc99.dsk`.
- `python mame/boottest.py` - boot original and rebuilt disks in MAME and compare screens.
- `python bench/labelprof.py BENCH SECTION` - show which routines take the time, after `bench.py --profile BENCH`.
- `python bench/bench.py` - time BASIC operations in MAME; see `bench/BASELINE.md`. `bench/SUMMARY.md` compares 2.12 and 3.00 in one table, `bench/RESULTS.md` has every step.

## Source rules
- Name each module for its function. Rename it when its function is discovered.
- Start each module with a description of its purpose.
- Start every label with the module name, then words for its purpose: `TOKEN_FETCH_NEXT`.
- Comment every line.
- A label ending in an address (`LIST_LIST_COMMAND_A9B0`) has no known purpose yet. Rename it once understood.
- The number after `;` is the address in the original 2.12. New lines have none.

## Calling another bank
Use `BANKCALL_TO_BANK_0`, `_1` or `_2` followed by `DATA routine`. Use `BANKCOPY_...` with a plain `BL` to read, write or
copy in another bank. Routines in cartridge RAM that do not change bank need only `BL`. See `bankcall.a99` and `bankcopy.a99`.

## Fetching tokens
`TOKEN_FETCH_NEXT` is for bank 3 only and `TOKEN_FETCH_NEXT_FOR_BANK_1` for bank 1 only: each goes back to its own bank without looking it up. For work on many
tokens, write a loop that stays in bank 0, like `PROGREAD_FIND_ELSE` (used by `IF` to find its `ELSE`) and `PROGREAD_WHOLE_NUMBER` (numbers of 1 to 4 digits).

## Drawing
`DRAWLINE_PLOT_POINT` draws one pixel. `DRAWLINE_PLOT_PIXELS` draws any pixels of one screen byte: their mask must be in both bytes of R7. `DRAWLINE_LINE` uses
it to draw the pixels of a line that share a byte together. Both do nothing off the screen. `DRAWLINE_LINE_STEEP` draws lines steeper than 45 degrees; it steps the
video address itself and does not check it, so it is only used if the last point (work area +30, +32) is on the screen.

## Serial tests
A script in `mame/features` with a line `#serial` runs with a TI RS232 card. `mame/serialpeer.py` plays the other end of the cable; what was sent is compared, too (`mame/run/ft-*/serial.txt`).
- `#serial 2` adds a second card, for `RS232/3` and `/4`.
- `#send TEXT` is a line the other end can send. It sends the next N of them after a record that ends with `?N`.
- `#keep` makes it accept a `SAVE` and give the program back for `OLD`.
- `#break N H` (in all scripts) presses CLEAR N frames after the command above it, for H frames (15 if left out).

These tests need `mame/roms/ti99_rs232.zip`, the ROM of the TI card. It belongs to TI: do not pass it on with this project.

## Version number
The new build calls itself 3.00: the title line is in `src/startup.a99`, the value for `CALL VERSION` (300) in `src/miscfn.a99`. The test tools know that the original says 2.12. A build that differs from a version given to others should get a new number.

## Start of a statement
`PARSE_LINE_START` and `PARSE_NEXT_STATEMENT` (`src/parse.a99`) get everything they need in one visit to bank 0: `PROGREAD_LINE_START` reads the entry in the line table, the keyword and
the token behind it, `PROGREAD_STATEMENT_START` the last two. If the program must stop there (FCTN 4 or a breakpoint), `PAD_PROGRAM_PTR` is set back to the start of the statement.

## Tokens and marks
`tokens.a99` gives names to the bytes that the program compares with: `CB R8,@TOKENS_ELSE` asks if the next token is `ELSE`, `TOKENS_MARK_LOOP` is the mark of a `FOR` loop
on the value stack. These bytes are borrowed from other instructions to save room, so check the names there when you change such a line.

## Arguments of built-in subprograms
What may stand between the parentheses of a graphics `CALL` is described by a short list of steps in `callargs.a99`; the routine for each step is `SYSCALL_STEP_...` in `syscall.a99`.
To add an argument, or a subprogram, change or add a list there. `SYSCALL_STEP_NUMBER` puts every number in the arguments of `CALL SPRITE`, `HCHAR`, `DRAW` and so on in a list. A plain whole number of 1 to 4 digits goes there directly;
anything else is evaluated as an expression.

`CALL MARGINS` is the only one of the graphics calls that runs in bank 3 (`margins.a99`), to save room in bank 2. The high byte of the second word in its entry in
`subname.a99` says which bank a subprogram is in; its low 7 bits are its number in `SYSDATA_SUBPROGRAM_TABLE`.

## Scrolling and clearing
`VDP_SCROLL_SCREEN`, `VDP_CLEAR_SCREEN` and `VDP_CLEAR_LINES` can be called from any bank. `VDP_RUN_IN_BANK_3` selects bank 3 and runs `SCROLL_WINDOW`
(`scroll.a99`), `CLEARSCREEN_ALL` or `CLEARSCREEN_WINDOW` (`clearscreen.a99`). `SCROLL_WINDOW` borrows scratchpad
>8300 up (one row, at most 80 bytes) as its row buffer and keeps the old contents at >7D9C meanwhile. Interrupts must stay off there.

## Layout rules
File sizes are fixed by the loader. `build.bat` stops if one is wrong. New code takes space from the `..._FREE_SPACE` area of its segment:

| Segment | Free bytes | Label |
|---|---|---|
| Bank 3, high | 28 | `BANKTAIL_FREE_SPACE` |
| Bank 3, low | 48 | `VALUESTACK_FREE_SPACE` |
| Bank 1 | 146 | `CARDROM_FREE_SPACE` |
| Cartridge | 0 | `CARTVARS_FREE_SPACE` |
| Bank 2 | 30 | `FILETABLE_FREE_SPACE` |

Use these shared routines instead of repeating their code: `ERROR_REPORT_SYNTAX`, `ERROR_REPORT_MISMATCH`, `ERROR_PRINT_NUMBER`, `PROGFILE_FILE_OPERATION`, `PROGFILE_CLOSE_ALL_FILES`, `SCREENTEXT_PRINT_TEXT_AT_R0` / `_AT_R1`, `RUN_SET_FILE_NAME`, `PARSE_EXPRESSION_FETCH_NEXT`. In bank 2: `GFXMODE_LOAD_CHARACTERS`, `SPRITE_CLEAR_ALL`, `SPRITE_READ_POSITION`, `SPRITE_READ_ROW_COLUMN`, `DRAW_READ_POINT`, `DRAWLINE_LINE`, `DRAWLINE_PLOT_POINT` (its pixel routine is in R12). `LINEFIND_SEARCH` returns the line's place in R0 and in the status.

Speech: `src/speech.a99` describes the synthesizer's commands, its word tree and the list of what to say. Wait for the synthesizer with `SPEECH_WAIT_UNTIL_SILENT` or let interrupts in with `SPEECH_LET_INTERRUPTS_IN`; otherwise sprites and sounds stop.

Real numbers: `ARITH_REAL_CALL` does one operation when ARG and FAC are surely real. `MATHTOOL_MULTIPLY` and `MATHTOOL_DIVIDE` pick the fast routine (`realmath.a99`, bank 2) or the console ROM; the fast ones finish inside the console ROM at >0F18. After a change there, run `python tools/realcheck.py CONSOLE_ROM_FILE`: it compares the digits with the console ROM.

The character shapes in `gfxdata.a99` are packed, three pixel rows of five pixels in a word; `CHARCOLOR_WRITE_SHAPES` unpacks them.

The error messages are packed, too. To change one, edit `tools/errormsg.txt` and run `python tools/errorpack.py`; do not edit `src/errormsg.a99`. See `ERRORMESSAGES.md`.

Names: `NAMEFIND_FOUND` moves a variable that is used to the second place of its list. The first entry must stay first: subprograms and `MEMINIT_CLEAR_VARIABLES` keep its address.

Sprite motion: `MOTION_INTERRUPT` (`motion.a99`) runs 60 times a second and passes over sprites without speed.

Video chip timing: it needs up to 8 us (24 cycles) between accesses, in bitmap mode too. From 8-bit memory `MOVB` to or from the chip takes 30 cycles or more, so writes need no wait, not even the first one after loading the address. The first READ after loading the address does need one (a `JMP` to the next line is enough). MAME will probably not show a mistake here.

Do not move: `SYSDATA_CARD_ROM_TABLE` at >6080 (the card ROM jumps through it), the cart variables (>792C up), bank 2 variables (>2000->23EB), the bank 2 file table and buffers (>3600->3FFF), or anything at >3650->3FFF in bank 3.

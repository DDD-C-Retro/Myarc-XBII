# Myarc Extended BASIC II for the TI-99/4A
Version 2.12. The assembly source of Myarc Extended BASIC II, one module for each function, with a comment on each line.

## Versions
| Tag | What it is |
|---|---|
| `v2.12` | The original 2.12, rebuilt as readable source. Builds the same bytes as the original |

## Build
Needs Windows, Python 3 and [xdt99](https://github.com/endlos99/xdt99). Tested with xas99 3.4.0 and xdm99 3.5.0.
1. Set `XDT99` to your xdt99 folder, or unpack xdt99 as `xdt99\` in this folder.
2. Run `build.bat`. It assembles with xas99 and makes the disk with xdm99.

Results in `build\`: the eight program files `128KOS` and `XBII1` to `XBII7`, the disk `XBII.dsk` (sector image) and the listing `xbii.lst`.

## Check
`python tools/check.py --exact` compares the eight files and the disk with the original 2.12. All must be `IDENTICAL`.

## Files
- `src/` - the source, one module per function. `main.a99` lists every module in memory order.
- `base/` - the original 2.12 disk, as a sector image and as a PC99 image. The build replaces the program files on a copy of the first.
- `files-2.12/` - the eight program files of the original 2.12, to compare with.
- `tools/check.py` - the check above.

The number after `;` in the source is the address in the original 2.12. Labels that end in an address are mostly jump targets inside a routine.

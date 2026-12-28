# How the error messages are packed

XB II 2.12 kept its error messages as plain text. This build packs them to make room in bank 3: 729 bytes for the
63 messages and the pair table, instead of 1070 before.

| What | Where |
|---|---|
| List of messages, the only file to edit | `tools/errormsg.txt` |
| Packing program | `tools/errorpack.py` |
| Packed messages, made by that program | `src/errormsg.a99` |
| Find, unpack and print a message | `src/error.a99` |
| Place for the unpacked text | `CARTVARS_MESSAGE` in `src/cartvars.a99` |

## Changing a message
1. Edit `tools/errormsg.txt`. Each line is the number `CALL ERR` gives (three columns, padded with blanks), a blank, and the text.
   The first line is internal error >00, the next >01, and so on. Do not insert or remove lines in the middle: the
   program uses the internal numbers. A new message goes at the end.
2. Run `python tools/errorpack.py`. It writes `src/errormsg.a99`, unpacks it again, and must say `messages same`.
3. Run `build.bat`.

`python tools/errorpack.py --check` only compares `src/errormsg.a99` with the list. The build itself does not need the
packing program. A text may have 1 to 26 ASCII characters; the program refuses others. For longer texts, make `CARTVARS_MESSAGE`
larger (length byte + characters, an even number of bytes) and change `MAXLEN` in `errorpack.py`.

## The packing
This is byte-pair packing. The program looks for the two neighbouring codes that occur most often in all messages, for example
`E` `R`, gives that pair a new code, and replaces it everywhere. Then it looks again; now the new code can be part of a pair, too.
It stops when no pair occurs at least three times, or when all 128 new codes are used. At the moment 90 are used, >80 to >D9.

- A code below >80 is an ASCII character.
- A code C from >80 on stands for two codes: the word at `ERRORMSG_PAIRS + 2 * (C - >80)`, first code in the high byte.
  Each of the two is a character or a pair with a lower number, so unpacking always ends.

One entry of `ERRORMSG_TEXT`:

| Bytes | Contents |
|---|---|
| 1 | Number that `CALL ERR` gives |
| 1 | N, how many codes follow. This is not the length of the text |
| N | The codes |

The entries have different lengths and no index: number 5 is found by stepping over 0 to 4.

## Example
`SYNTAX ERROR` is internal error >03. Its entry is

    BYTE >0E,>07,>53,>59,>4E,>54,>41,>58,>D9

>0E = 14 is the number for `CALL ERR`, and 7 codes follow. The first six are the letters `SYNTAX`. The last one, >D9, is a pair:

    >D9 = >20 >85      blank, >85
    >85 = >80 >84      "ER", >84
    >80 = >45 >52      E, R
    >84 = >82 >52      "RO", R
    >82 = >52 >4F      R, O

Put together: blank, `ER`, `RO`, `R` = ` ERROR`. The comments in `src/errormsg.a99` show the text of each code. The codes can change
whenever a message is changed.

## In the program
A routine that finds an error puts the error code in R0 and calls `ERROR_REPORT`, or calls `ERROR_WARNING` with the code in a
`DATA` word behind the call. The high byte of the code is the internal error number: `LI R0,>0303` is `SYNTAX ERROR`. Then:

1. **`ERROR_FIND_MESSAGE`** (code in R12) steps through `ERRORMSG_TEXT`. It leaves the number for `CALL ERR` in `PAD_FAC12` and the address of N in
   `PAD_FAC_ERROR`. It always runs, also when `ON ERROR` catches the error and nothing is printed.
2. **`ERROR_UNPACK_MESSAGE`** runs only when a message is printed. It writes the text to `CARTVARS_MESSAGE`, length byte first, and
   returns that address in R1. In outline:

        for each of the N codes:
            code = next byte
            repeat:
                if code >= >80:  push the second half of its pair; code = the first half
                else:            store the character
                                 if nothing was pushed: next of the N codes
                                 code = pop

   The halves wait on the return stack (R10). R4 holds the value of R10 from the start; when R10 is back there, nothing waits.
   With the present messages at most 6 words wait at a time. `errorpack.py` prints this number as `return stack words`.
3. **`SCREENTEXT_PRINT_TEXT_AT_R1`** prints it. ` IN ` and the line number follow.

`ERRORMSG_WARNING` (`* WARNING`) and `ERRORMSG_IN` are not packed: they are a length byte and text.

## Take care
- Do not unpack into the line buffer at >7D9C. `SCROLL_WINDOW` uses it, and printing a message can scroll first; the text is then lost.
- `ERROR_FIND_MESSAGE` may change only R12 and R13. The interpreter still needs the other registers.
- `ERRORMSG_WARNING` is also used as a number: its length, 9, is a value that `CALL ERR` gives. Keep the text 9 characters long.
- `ERRORMSG_IO_ERROR` must be the number of `I/O ERROR` in the list (130).
- After a change, run `python mame/featuretest.py errors`: it compares the messages with those of 2.12.

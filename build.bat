@echo off
rem Build Myarc XB II with xdt99 only (Python 3 required).
rem Keep the CR LF line ends of this file: without them cmd cannot find the labels below.
rem Set XDT99 to the xdt99 folder, or unpack xdt99 into an "xdt99" folder next to this file.
setlocal
cd /d "%~dp0"
if not defined XDT99 set "XDT99=%~dp0xdt99"
if not exist "%XDT99%\xas99.py" echo Cannot find "%XDT99%\xas99.py". Set XDT99 to your xdt99 folder. & exit /b 1
set "SRC=src"
if not exist build\obj mkdir build\obj
del /q build\obj\*.bin 2>nul
python "%XDT99%\xas99.py" -R -b -M --quiet-opts -I %SRC% -L build\xbii.lst -S %SRC%\main.a99 -o build\obj || exit /b 1
call :put main_7bfa_b4 128KOS 511 || exit /b 1
call :put main_2300_b1 XBII1 7424 || exit /b 1
call :put main_2000_b2 XBII2 8192 || exit /b 1
call :put main_2000_b3 XBII3 8192 || exit /b 1
call :put main_a000_b3 XBII4 8192 || exit /b 1
call :put main_c000_b3 XBII5 8192 || exit /b 1
call :put main_e000_b3 XBII6 8192 || exit /b 1
call :put main_6000_b0 XBII7 7168 || exit /b 1
copy /y /b base\XBII212-sectors.dsk build\XBII.dsk >nul || exit /b 1
for %%F in (128KOS XBII1 XBII2 XBII3 XBII4 XBII5 XBII6 XBII7) do (
  python "%XDT99%\xdm99.py" build\XBII.dsk -a build\%%F -n %%F -f PROGRAM || exit /b 1
)
echo Built build\XBII.dsk from %SRC%
exit /b 0

:put
rem The loader uses fixed lengths, so a wrong size must stop the build.
if not exist "build\obj\%1.bin" echo Missing output %1.bin for %2 & exit /b 1
for %%A in ("build\obj\%1.bin") do if not "%%~zA"=="%3" echo %2 is %%~zA bytes but must be %3 & exit /b 1
copy /y /b "build\obj\%1.bin" "build\%2" >nul
exit /b

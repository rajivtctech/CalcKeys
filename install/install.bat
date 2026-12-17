@echo off
rem CalcKeys installer for Windows - Excel-style shortcuts for LibreOffice Calc.
rem
rem   install.bat            install for you
rem   install.bat /remove    remove it again
rem   install.bat /allusers  install for every user (run as administrator)
rem
rem You can also just double-click CalcKeys-*.oxt, or use
rem Tools > Extension Manager > Add in LibreOffice.
setlocal
set EXT_ID=in.co.tctech.calckeys
set HERE=%~dp0

set UNOPKG=
if exist "%ProgramFiles%\LibreOffice\program\unopkg.com" set UNOPKG=%ProgramFiles%\LibreOffice\program\unopkg.com
if not defined UNOPKG if exist "%ProgramFiles(x86)%\LibreOffice\program\unopkg.com" set UNOPKG=%ProgramFiles(x86)%\LibreOffice\program\unopkg.com
if not defined UNOPKG (
  echo LibreOffice was not found in Program Files.
  echo Open LibreOffice, then Tools ^> Extension Manager ^> Add, and choose the .oxt file.
  pause & exit /b 1
)

rem No "is LibreOffice running?" check: unopkg works while it runs, and the
rem change takes effect at the next start (tasklist can hang on some PCs).

set OXT=
for %%f in ("%HERE%CalcKeys-*.oxt") do set OXT=%%f

if /i "%~1"=="/remove" (
  echo Removing CalcKeys ...
  "%UNOPKG%" remove %EXT_ID%
  if errorlevel 1 ( echo Something went wrong - see the message above. & pause & exit /b 1 )
  echo Done. If LibreOffice is open, close it ^(and the Quickstarter^) and start it again.
  pause & exit /b 0
)
if not defined OXT ( echo CalcKeys-*.oxt not found next to this file. & pause & exit /b 1 )
set SCOPE=
if /i "%~1"=="/allusers" set SCOPE=--shared
echo Installing %OXT% ...
"%UNOPKG%" add %SCOPE% --force --suppress-license "%OXT%"

:done
if errorlevel 1 ( echo Something went wrong - see the message above. & pause & exit /b 1 )
echo Done. If LibreOffice is open, close it ^(and the Quickstarter^) and start it again.
pause

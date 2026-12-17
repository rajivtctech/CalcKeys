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

tasklist /fi "imagename eq soffice.bin" 2>nul | find /i "soffice.bin" >nul
if not errorlevel 1 (
  echo LibreOffice is running. Close every LibreOffice window ^(and the Quickstarter
  echo in the system tray^), then run this again.
  pause & exit /b 1
)

set OXT=
for %%f in ("%HERE%CalcKeys-*.oxt") do set OXT=%%f

if /i "%~1"=="/remove" (
  echo Removing CalcKeys ...
  "%UNOPKG%" remove %EXT_ID%
  goto done
)
if not defined OXT ( echo CalcKeys-*.oxt not found next to this file. & pause & exit /b 1 )
set SCOPE=
if /i "%~1"=="/allusers" set SCOPE=--shared
echo Installing %OXT% ...
"%UNOPKG%" add %SCOPE% --force --suppress-license "%OXT%"

:done
if errorlevel 1 ( echo Something went wrong - see the message above. & pause & exit /b 1 )
echo Done. Start LibreOffice Calc.
pause

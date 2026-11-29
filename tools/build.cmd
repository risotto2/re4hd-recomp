@echo off
setlocal
pushd "%~dp0.." || exit /b 1
if exist ".local\llvm\bin\clang++.exe" set "PATH=%CD%\.local\llvm\bin;%PATH%"
if defined VSCMD_VER goto configure
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%VSWHERE%" goto missing
for /f "usebackq delims=" %%V in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "RE4_VS=%%V"
if not defined RE4_VS goto missing
call "%RE4_VS%\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64 || exit /b 1
:configure
if /i not "%VSCMD_ARG_TGT_ARCH%"=="x64" goto missing
cmake --preset win-amd64 || exit /b 1
cmake --build --preset win-amd64
exit /b %errorlevel%
:missing
echo Install the Visual Studio x64 C++ Build Tools and use an x64 developer environment.
exit /b 1

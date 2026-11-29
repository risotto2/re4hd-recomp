@echo off
setlocal
pushd "%~dp0.." || exit /b 1
if not exist "out\build\win-amd64\re4hd.exe" (
  echo Build the executable first with tools\build.cmd.
  exit /b 1
)
"out\build\win-amd64\re4hd.exe" --game_data_root=assets %*
exit /b %errorlevel%

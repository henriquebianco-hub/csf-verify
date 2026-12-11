@echo off
rem Opens the csf-verify page in your web browser (Windows). Double-click it, or run it in a
rem terminal. Stop with Ctrl+C or by closing the window.
rem It needs uv, or Python 3.11 or newer. If neither is installed it says where to get them.
setlocal
set "HERE=%~dp0"

where uv >nul 2>nul
if %errorlevel%==0 (
  uv run --project "%HERE%." csf-verify ui %*
  goto :end
)

set "PY="
for %%V in (3.13 3.12 3.11) do (
  if not defined PY (
    py -%%V -c "import sys" >nul 2>nul && set "PY=py -%%V"
  )
)
if not defined PY (
  python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul && set "PY=python"
)
if not defined PY goto :nopython

set "VENV=%HERE%.venv-ui"
if not exist "%VENV%\Scripts\csf-verify.exe" (
  echo First run: installing csf-verify into %VENV% ^(one time, about a minute^)...
  %PY% -m venv "%VENV%" || goto :end
  "%VENV%\Scripts\python.exe" -m pip install --quiet "%HERE%." || goto :end
)
"%VENV%\Scripts\csf-verify.exe" ui %*
goto :end

:nopython
echo csf-verify needs Python 3.11 or newer, and it was not found on this computer.
echo.
echo Install one of these, then run this file again:
echo   - Python: https://www.python.org/downloads/
echo   - uv ^(installs the right Python for you^): https://docs.astral.sh/uv/getting-started/installation/
start "" "https://www.python.org/downloads/"

:end
echo.
pause
endlocal

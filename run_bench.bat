@echo off
setlocal EnableDelayedExpansion

rem === Configuración ===
set EXE=mm_openmp.exe
set THREADS=1 2 3 4 5 6 7 8

if not exist "%EXE%" (
  echo No encuentro %EXE% en esta carpeta.
  exit /b 1
)

echo p,time_s,gflops> results.csv

for %%p in (%THREADS%) do (
  echo.
  echo === OMP_NUM_THREADS=%%p ===
  set OMP_NUM_THREADS=%%p

  set t=
  set g=
  for /f "delims=" %%L in ('%EXE%') do (
    echo %%L
    echo %%L | findstr /C:"Tiempo:" >nul && for /f "tokens=2 delims=: " %%A in ("%%L") do set t=%%A
    echo %%L | findstr /C:"Rendimiento:" >nul && for /f "tokens=2 delims=: " %%A in ("%%L") do set g=%%A
  )

  rem Limpieza de espacios
  for /f "tokens=* delims= " %%A in ("!t!") do set t=%%A
  for /f "tokens=* delims= " %%A in ("!g!") do set g=%%A

  echo %%p,!t!,!g!>> results.csv
)

echo.
echo Guardado: results.csv
endlocal

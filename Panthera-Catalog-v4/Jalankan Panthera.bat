@echo off
cd /d "%~dp0"
python -c "import reportlab" >nul 2>&1
if errorlevel 1 (
  echo Memasang pustaka invoice PDF...
  python -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Instalasi gagal. Pastikan Python dan koneksi internet tersedia.
    pause
    exit /b 1
  )
)
set "PANTHERA_PORT=8766"
python app.py --open-browser
if errorlevel 1 echo Server gagal dimulai. Periksa apakah port 8766 sudah dipakai.
pause

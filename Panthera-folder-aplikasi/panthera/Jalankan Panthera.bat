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
start "" "http://127.0.0.1:8765"
python app.py
pause

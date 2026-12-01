"""Konfigurasi dan tahapan bisnis."""
from datetime import timedelta, timezone
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.environ.get('PANTHERA_DB', ROOT / 'data' / 'panthera.db'))
TZ = timezone(timedelta(hours=7))
STAGES = ['Menunggu DP', 'Desain', 'Antrean sablon', 'Proses sablon', 'Finishing', 'Siap diambil', 'Selesai']

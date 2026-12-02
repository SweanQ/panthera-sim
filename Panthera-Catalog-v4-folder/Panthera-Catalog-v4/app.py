"""Entrypoint Panthera. Jalankan dengan python app.py."""
import json
import os
import sqlite3
import sys
import webbrowser
from datetime import datetime
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server

from panthera import db as database
from panthera.common import Problem
from panthera.config import DB_PATH, TZ
from panthera.routes import dispatch


def connect():
    return database.connect(DB_PATH)


def init_db():
    database.init_db(DB_PATH)


def application(env, start_response):
    status, extra = 200, []
    db = connect()
    try:
        with db:
            body, mime, extra = dispatch(env,db)
    except Problem as e:
        body, mime, status = {'error':e.message},None,e.status
    except sqlite3.IntegrityError:
        body,mime,status = {'error':'Data bertentangan dengan catatan yang ada. Username atau transaksi sudah digunakan.'},None,409
    except Exception:
        import traceback
        traceback.print_exc()
        body,mime,status = {'error':'Terjadi kesalahan server. Periksa terminal lalu coba lagi.'},None,500
    finally:
        db.close()
    if mime is None:
        body,mime = json.dumps(body,ensure_ascii=False).encode('utf-8'),'application/json; charset=utf-8'
    headers = [('Content-Type',mime),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY'),('Referrer-Policy','same-origin'),('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")] + extra
    start_response(f'{status} '+{200:'OK',400:'Bad Request',401:'Unauthorized',403:'Forbidden',404:'Not Found',405:'Method Not Allowed',409:'Conflict',413:'Payload Too Large',429:'Too Many Requests',500:'Internal Server Error'}.get(status,'Error'), headers)
    return [body]


class Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


def main():
    init_db()
    host, port = os.environ.get('PANTHERA_HOST','127.0.0.1'), int(os.environ.get('PANTHERA_PORT','8765'))
    with make_server(host,port,application,server_class=Server) as server:
        print(f'Panthera Catalog v4 berjalan di http://{host}:{port}', flush=True)
        print(f'Folder proyek: {os.path.dirname(os.path.abspath(__file__))}', flush=True)
        if '--open-browser' in sys.argv:
            webbrowser.open(f'http://127.0.0.1:{port}/pesan')
        server.serve_forever()


if __name__ == '__main__':
    main()

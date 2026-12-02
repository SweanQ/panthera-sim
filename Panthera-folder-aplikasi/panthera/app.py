"""Panthera: aplikasi pesanan sablon lokal. Jalankan: python app.py."""
import csv
import hashlib
import hmac
import io
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from http.cookies import SimpleCookie
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIServer, make_server
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get('PANTHERA_DB', ROOT / 'data' / 'panthera.db'))
TZ = timezone(timedelta(hours=7))
STAGES = ['Menunggu DP', 'Desain', 'Antrean sablon', 'Proses sablon', 'Finishing', 'Siap diambil', 'Selesai']


def now():
    return datetime.now(TZ).isoformat(timespec='seconds')


def connect():
    db = sqlite3.connect(DB_PATH, timeout=20)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.executescript('''
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','pegawai')));
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER REFERENCES users(id), csrf TEXT NOT NULL, expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts(ip TEXT PRIMARY KEY, count INTEGER NOT NULL, reset REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer TEXT NOT NULL, phone TEXT NOT NULL, product TEXT NOT NULL, specification TEXT NOT NULL, qty INTEGER NOT NULL CHECK(qty>0), price INTEGER NOT NULL CHECK(price>0), deadline TEXT NOT NULL, stage INTEGER NOT NULL DEFAULT 0, approved INTEGER NOT NULL DEFAULT 0, assigned INTEGER REFERENCES users(id), created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), amount INTEGER NOT NULL CHECK(amount>0), method TEXT NOT NULL, note TEXT NOT NULL, created TEXT NOT NULL, actor INTEGER NOT NULL REFERENCES users(id), request_key TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS revisions(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), note TEXT NOT NULL, created TEXT NOT NULL, actor INTEGER NOT NULL REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), note TEXT NOT NULL, created TEXT NOT NULL, actor INTEGER NOT NULL REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY, token TEXT UNIQUE NOT NULL, customer TEXT NOT NULL, phone TEXT NOT NULL, product TEXT NOT NULL, specification TEXT NOT NULL, qty INTEGER NOT NULL, deadline TEXT NOT NULL, created TEXT NOT NULL, order_id INTEGER UNIQUE REFERENCES orders(id));
        ''')
    db.close()


class Problem(Exception):
    def __init__(self, message, status=400):
        self.message, self.status = message, status


def need(condition, message, status=400):
    if not condition:
        raise Problem(message, status)


def string(data, key, maximum=200, required=True):
    value = data.get(key, '')
    need(isinstance(value, str), f'{key} harus berupa teks.')
    value = value.strip()
    need((bool(value) or not required) and len(value) <= maximum, f'Isian {key} wajib diisi dan maksimal {maximum} karakter.' if required else f'Isian {key} terlalu panjang.')
    return value


def integer(data, key, minimum=1, maximum=1000000000):
    value = data.get(key)
    need(type(value) is int and minimum <= value <= maximum, f'Nilai {key} harus bilangan bulat {minimum} sampai {maximum}.')
    return value


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ':' + hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()


def credentials(data):
    username = string(data, 'username', 50).lower()
    password = string(data, 'password', 200)
    need(re.fullmatch(r'[a-z0-9_.-]{3,50}', username), 'Username minimal 3 karakter: huruf, angka, titik, garis bawah atau tanda hubung.')
    need(len(password) >= 10, 'Password minimal 10 karakter.')
    return username, password


def event(db, oid, actor, note):
    db.execute('INSERT INTO events(order_id,note,created,actor) VALUES(?,?,?,?)', (oid, note, now(), actor))


def order(db, oid):
    row = db.execute('''SELECT o.*, u.name assignee, COALESCE((SELECT SUM(amount) FROM payments WHERE order_id=o.id),0) paid,
    (SELECT COUNT(*) FROM revisions WHERE order_id=o.id) revision_count FROM orders o LEFT JOIN users u ON u.id=o.assigned WHERE o.id=?''', (oid,)).fetchone()
    need(row is not None, 'Pesanan tidak ditemukan.', 404)
    o = dict(row)
    o.update(total=o['qty'] * o['price'], code=f'PNR-{o["id"]:05d}', status=STAGES[o['stage']])
    o['minimum_dp'] = (o['total'] + 1) // 2
    o['remaining'] = o['total'] - o['paid']
    o['locked'] = o['paid'] < o['minimum_dp']
    return o


def invoice(db, o, public=False):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    buf = io.BytesIO()
    styles = getSampleStyleSheet()
    def p(text, style='BodyText'):
        return Paragraph(escape(str(text)).replace('\n', '<br/>'), styles[style])
    money = lambda x: 'Rp ' + f'{x:,}'.replace(',', '.')
    story = [p('PANTHERA', 'Title'), p('Invoice ' + o['code'], 'Heading2'), p('Dibuat: ' + o['created'][:10] + ' | Diperbarui: ' + now()[:19].replace('T', ' ')), Spacer(1, 6*mm), p('Pelanggan: ' + o['customer']), p('Kontak: ' + (o['phone'] or '-')), p('Target selesai: ' + o['deadline']), Spacer(1, 5*mm)]
    rows = [[p('Produk'), p('Jumlah'), p('Harga satuan'), p('Total')], [p(o['product']), p(o['qty']), p(money(o['price'])), p(money(o['total']))]]
    table = Table(rows, colWidths=[85*mm, 18*mm, 36*mm, 36*mm], repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor('#eeeafa')), ('VALIGN', (0,0), (-1,-1), 'TOP'), ('BOTTOMPADDING',(0,0),(-1,-1),12), ('TOPPADDING',(0,0),(-1,-1),10), ('LINEBELOW',(0,-1),(-1,-1),0.5,colors.HexColor('#cccccc'))]))
    story += [table, Spacer(1,6*mm)]
    if o['specification']:
        story += [p('Spesifikasi', 'Heading3'), p(o['specification']), Spacer(1,4*mm)]
    for label, value in [('Nilai pesanan', o['total']), ('DP minimal (50%)', o['minimum_dp']), ('Sudah dibayar', o['paid']), ('Sisa pembayaran', o['remaining'])]:
        story.append(p(label + ': ' + money(value), 'Heading3'))
    story += [p('Status: ' + ('Lunas' if o['remaining']==0 else 'Belum lunas')), p('Desain dan produksi dimulai setelah DP minimal 50%. Maksimal 3 kali revisi desain.'), p('Riwayat pembayaran', 'Heading2')]
    payments = db.execute('SELECT * FROM payments WHERE order_id=? ORDER BY id', (o['id'],)).fetchall()
    story += [p(r['created'][:10] + ' | ' + r['method'] + ' | ' + money(r['amount']) + (' | ' + r['note'] if r['note'] and not public else '')) for r in payments] or [p('Belum ada pembayaran tercatat.')]
    def footer(canvas, doc):
        canvas.setFont('Helvetica', 9)
        canvas.drawString(18*mm, 12*mm, 'Panthera | ' + o['code'])
        canvas.drawRightString(192*mm, 12*mm, 'Halaman ' + str(doc.page))
    SimpleDocTemplate(buf, pagesize=(210*mm,297*mm), rightMargin=17*mm, leftMargin=18*mm, topMargin=18*mm, bottomMargin=22*mm, title='Invoice ' + o['code']).build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()


def dispatch(env, db):
    path, method = env['PATH_INFO'], env['REQUEST_METHOD']
    extra = []
    if not path.startswith('/api/'):
        need(method == 'GET', 'Metode tidak tersedia.', 405)
        names = {'/': 'index.html', '/pesan': 'customer.html', '/customer.js': 'customer.js', '/customer.css': 'customer.css', '/app.js': 'app.js', '/style.css': 'style.css', '/tokens.css': 'tokens.css', '/base.css': 'base.css'}
        names['/assets/shirt-preview.png'] = 'assets/shirt-preview.png'
        names['/assets/logo-panthera.png'] = 'assets/logo-panthera.png'
        need(path in names, 'Halaman tidak ditemukan.', 404)
        file = ROOT / 'static' / names[path]
        return file.read_bytes(), mimetypes.guess_type(file)[0] or 'text/plain', extra
    cookie = SimpleCookie()
    try:
        cookie.load(env.get('HTTP_COOKIE', ''))
    except Exception:
        pass
    token = cookie.get('panthera')
    session = db.execute('SELECT s.*,u.name,u.username,u.role FROM sessions s JOIN users u ON u.id=s.user_id WHERE token=? AND expires>?', (token.value if token else '', time.time())).fetchone()
    if method == 'GET' and path == '/api/session':
        return {'setup': db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0, 'user': {k:session[k] for k in ['name','username','role','user_id']} if session else None, 'csrf': session['csrf'] if session else None}, None, extra
    data = {}
    if method == 'POST':
        # Same-origin header protects setup/login; authenticated mutations also need CSRF.
        need(env.get('HTTP_X_PANTHERA') == '1', 'Permintaan tidak valid.', 403)
        try:
            length = int(env.get('CONTENT_LENGTH') or 0)
            need(0 <= length <= 32000, 'Data terlalu besar.', 413)
            data = json.loads(env['wsgi.input'].read(length))
            need(isinstance(data, dict), 'Format data tidak valid.')
        except (ValueError, TypeError):
            raise Problem('Format JSON tidak valid.')
    if path == '/api/public/requests' and method == 'POST':
        db.execute('BEGIN IMMEDIATE')
        key = string(data, 'token', 64)
        need(re.fullmatch(r'[a-f0-9]{64}', key), 'Kunci permintaan tidak valid.')
        need(data.get('agreed') is True, 'Setujui ketentuan DP dan revisi sebelum mengirim.')
        customer, phone = string(data,'customer',100), string(data,'phone',30)
        need(re.fullmatch(r'[+0-9 ()-]{8,30}',phone) and len(re.sub(r'\D','',phone))>=8, 'Nomor kontak tidak valid.')
        product, specification = string(data,'product',150), string(data,'specification',2000)
        qty = integer(data,'qty',1,100000)
        deadline = string(data,'deadline',10)
        try:
            day = datetime.strptime(deadline,'%Y-%m-%d').date()
        except ValueError:
            raise Problem('Tanggal target tidak valid.')
        values = (customer,phone,product,specification,qty,deadline)
        prior = db.execute('SELECT * FROM requests WHERE token=?',(key,)).fetchone()
        if prior:
            need(tuple(prior[k] for k in ['customer','phone','product','specification','qty','deadline']) == values, 'Kunci permintaan sudah dipakai untuk data berbeda.',409)
            return {'code':f'REQ-{prior["id"]:05d}','token':key},None,extra
        need(day >= datetime.now(TZ).date(), 'Target selesai tidak boleh sebelum hari ini.')
        ip = 'request:' + env.get('REMOTE_ADDR','')
        attempt = db.execute('SELECT * FROM attempts WHERE ip=?',(ip,)).fetchone()
        need(not attempt or attempt['reset']<time.time() or attempt['count']<5, 'Terlalu banyak permintaan. Coba lagi dalam 15 menit.',429)
        count = attempt['count']+1 if attempt and attempt['reset']>time.time() else 1
        reset = attempt['reset'] if count>1 else time.time()+900
        db.execute('INSERT OR REPLACE INTO attempts VALUES(?,?,?)',(ip,count,reset))
        cur = db.execute('INSERT INTO requests(token,customer,phone,product,specification,qty,deadline,created) VALUES(?,?,?,?,?,?,?,?)',(key,*values,now()))
        return {'code':f'REQ-{cur.lastrowid:05d}','token':key},None,extra
    if path in ['/api/public/status','/api/public/invoice']:
        need((path.endswith('status') and method=='GET') or (path.endswith('invoice') and method=='POST'), 'Metode tidak tersedia.',405)
        key = env.get('HTTP_X_ORDER_KEY','')
        need(re.fullmatch(r'[a-f0-9]{64}',key), 'Kode akses pesanan tidak valid.',404)
        r = db.execute('SELECT * FROM requests WHERE token=?',(key,)).fetchone()
        need(r is not None, 'Permintaan tidak ditemukan. Periksa kode akses Anda.',404)
        o = order(db,r['order_id']) if r['order_id'] else None
        if path.endswith('invoice'):
            need(o is not None, 'Invoice tersedia setelah admin mengonfirmasi harga.',409)
            extra.append(('Content-Disposition',f'attachment; filename="Invoice-{o["code"]}.pdf"'))
            return invoice(db,o,public=True),'application/pdf',extra
        result = {k:r[k] for k in ['customer','product','specification','qty','deadline','created']}
        result['code'] = f'REQ-{r["id"]:05d}'
        result['order'] = {k:o[k] for k in ['code','total','paid','minimum_dp','remaining','locked','stage','status','revision_count','approved','deadline']} if o else None
        return result,None,extra
    if path in ['/api/setup', '/api/login'] and method == 'POST':
        db.execute('BEGIN IMMEDIATE')
        if path.endswith('setup'):
            need(db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0, 'Admin sudah dibuat.', 409)
            username, password = credentials(data)
            name = string(data, 'name', 80)
            db.execute('INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)', (name, username, password_hash(password), 'admin'))
        else:
            username = string(data, 'username', 50).lower()
            password = string(data, 'password', 200)
        ip = env.get('REMOTE_ADDR', '')
        attempt = db.execute('SELECT * FROM attempts WHERE ip=?', (ip,)).fetchone()
        need(not attempt or attempt['reset'] < time.time() or attempt['count'] < 10, 'Terlalu banyak percobaan. Coba lagi dalam 15 menit.', 429)
        user = db.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
        salt = user['password'].split(':')[0] if user else '00000000000000000000000000000000'
        candidate = password_hash(password, salt)
        if not user or not hmac.compare_digest(candidate, user['password']):
            count = attempt['count'] + 1 if attempt and attempt['reset'] > time.time() else 1
            reset = attempt['reset'] if count > 1 else time.time() + 900
            db.execute('INSERT OR REPLACE INTO attempts VALUES(?,?,?)', (ip, count, reset))
            db.commit()
            raise Problem('Username atau password salah.', 401)
        db.execute('DELETE FROM attempts WHERE ip=?', (ip,))
        db.execute('DELETE FROM sessions WHERE expires<?', (time.time(),))
        new_token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        db.execute('INSERT INTO sessions VALUES(?,?,?,?)', (new_token,user['id'],csrf,time.time()+43200))
        extra.append(('Set-Cookie', f'panthera={new_token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=43200' + ('; Secure' if env.get('wsgi.url_scheme') == 'https' else '')))
        return {'ok': True}, None, extra
    need(session is not None, 'Silakan masuk terlebih dahulu.', 401)
    admin = session['role'] == 'admin'
    uid = session['user_id']
    if method == 'POST':
        need(hmac.compare_digest(env.get('HTTP_X_CSRF_TOKEN', ''), session['csrf']), 'Sesi formulir kedaluwarsa. Muat ulang halaman.', 403)
        db.execute('BEGIN IMMEDIATE')
    if path == '/api/logout' and method == 'POST':
        db.execute('DELETE FROM sessions WHERE token=?', (session['token'],))
        extra.append(('Set-Cookie', 'panthera=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0'))
        return {'ok':True}, None, extra
    if path == '/api/requests' and method=='GET':
        need(admin, 'Permintaan pelanggan hanya untuk admin.',403)
        return [dict(r) for r in db.execute('SELECT id,customer,phone,product,specification,qty,deadline,created,order_id FROM requests ORDER BY id DESC')],None,extra
    request_match = re.fullmatch(r'/api/requests/(\d+)/accept',path)
    if request_match and method=='POST':
        need(admin, 'Hanya admin yang boleh mengonfirmasi permintaan.',403)
        r = db.execute('SELECT * FROM requests WHERE id=?',(int(request_match[1]),)).fetchone()
        need(r is not None, 'Permintaan tidak ditemukan.',404)
        need(r['order_id'] is None, 'Permintaan ini sudah dibuat menjadi pesanan.',409)
        price = integer(data,'price')
        need(price*r['qty']<=100000000000, 'Total pesanan terlalu besar.')
        deadline = string(data,'deadline',10)
        try:
            datetime.strptime(deadline,'%Y-%m-%d')
        except ValueError:
            raise Problem('Tanggal target tidak valid.')
        assigned = data.get('assigned') or None
        need(assigned is None or (type(assigned) is int and db.execute('SELECT 1 FROM users WHERE id=? AND role=?',(assigned,'pegawai')).fetchone()), 'Pegawai tidak valid.')
        cur = db.execute('INSERT INTO orders(customer,phone,product,specification,qty,price,deadline,assigned,created) VALUES(?,?,?,?,?,?,?,?,?)',(r['customer'],r['phone'],r['product'],r['specification'],r['qty'],price,deadline,assigned,now()))
        db.execute('UPDATE requests SET order_id=? WHERE id=?',(cur.lastrowid,r['id']))
        event(db,cur.lastrowid,uid,f'Permintaan pelanggan REQ-{r["id"]:05d} dikonfirmasi. Menunggu DP minimal 50%.')
        return order(db,cur.lastrowid),None,extra
    if path == '/api/users':
        if method == 'POST':
            need(admin, 'Hanya admin yang boleh mengelola akun.', 403)
            username, password = credentials(data)
            need(data.get('role') in ['admin', 'pegawai'], 'Peran tidak valid.')
            db.execute('INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)', (string(data,'name',80),username,password_hash(password),data['role']))
        else:
            need(method == 'GET', 'Metode tidak tersedia.',405)
        return [dict(r) for r in db.execute('SELECT id,name,username,role FROM users ORDER BY name')], None, extra
    if path == '/api/orders':
        if method == 'POST':
            need(admin, 'Hanya admin yang boleh mencatat pesanan.', 403)
            qty, price = integer(data,'qty',1,100000), integer(data,'price')
            need(qty*price <= 100000000000, 'Total pesanan terlalu besar.')
            deadline = string(data,'deadline',10)
            try:
                datetime.strptime(deadline, '%Y-%m-%d')
            except ValueError:
                raise Problem('Tanggal target tidak valid.')
            assigned = data.get('assigned') or None
            need(assigned is None or (type(assigned) is int and db.execute('SELECT 1 FROM users WHERE id=? AND role=?',(assigned,'pegawai')).fetchone()), 'Pegawai tidak valid.')
            cur = db.execute('INSERT INTO orders(customer,phone,product,specification,qty,price,deadline,assigned,created) VALUES(?,?,?,?,?,?,?,?,?)', (string(data,'customer',100),string(data,'phone',50,False),string(data,'product',150),string(data,'specification',2000,False),qty,price,deadline,assigned,now()))
            event(db,cur.lastrowid,uid,'Pesanan dicatat. Menunggu DP minimal 50%.')
            return order(db,cur.lastrowid), None, extra
        need(method == 'GET', 'Metode tidak tersedia.',405)
        return [order(db,r[0]) for r in db.execute('SELECT id FROM orders ORDER BY id DESC')], None, extra
    match = re.fullmatch(r'/api/orders/(\d+)(?:/(payments|revisions|approve|progress|invoice|assign))?', path)
    if match:
        oid, action = int(match[1]), match[2]
        o = order(db,oid)
        if method == 'GET' and action == 'invoice':
            extra.append(('Content-Disposition', f'attachment; filename="Invoice-{o["code"]}.pdf"'))
            return invoice(db,o), 'application/pdf', extra
        if method == 'GET' and action is None:
            for table in ['payments','revisions','events']:
                o[table] = [dict(r) for r in db.execute(f'SELECT t.*,u.name actor_name FROM {table} t JOIN users u ON u.id=t.actor WHERE order_id=? ORDER BY t.id DESC', (oid,))]
            return o,None,extra
        need(method == 'POST', 'Metode tidak tersedia.',405)
        if action == 'assign':
            need(admin, 'Hanya admin yang boleh menugaskan pegawai.',403)
            assigned = integer(data,'assigned')
            need(db.execute('SELECT 1 FROM users WHERE id=? AND role=?',(assigned,'pegawai')).fetchone(), 'Pegawai tidak valid.')
            need(o['stage'] < 6, 'Pesanan sudah selesai.',409)
            db.execute('UPDATE orders SET assigned=? WHERE id=?',(assigned,oid))
            name = db.execute('SELECT name FROM users WHERE id=?',(assigned,)).fetchone()[0]
            event(db,oid,uid,'Penanggung jawab ditetapkan: '+name+'.')
        elif action == 'payments':
            need(admin, 'Hanya admin yang boleh mencatat pembayaran.',403)
            key = string(data,'request_key',100)
            prior = db.execute('SELECT * FROM payments WHERE request_key=?',(key,)).fetchone()
            if prior:
                need(prior['order_id'] == oid and prior['amount'] == data.get('amount') and prior['method'] == data.get('method') and prior['note'] == data.get('note','').strip(), 'Kunci pembayaran sudah digunakan untuk transaksi lain.',409)
                return order(db,oid),None,extra
            amount = integer(data,'amount',1,100000000000)
            need(amount <= o['remaining'], 'Pembayaran melebihi sisa tagihan.')
            need(data.get('method') in ['Transfer','Tunai','QRIS'], 'Metode pembayaran tidak valid.')
            db.execute('INSERT INTO payments(order_id,amount,method,note,created,actor,request_key) VALUES(?,?,?,?,?,?,?)',(oid,amount,data['method'],string(data,'note',300,False),now(),uid,key))
            if o['stage'] == 0 and o['paid'] + amount >= o['minimum_dp']:
                db.execute('UPDATE orders SET stage=1 WHERE id=?',(oid,))
                event(db,oid,uid,'DP minimal terpenuhi. Tahap desain dibuka.')
            event(db,oid,uid,f'Pembayaran Rp {amount:,} dicatat ({data["method"]}).')
        else:
            need(admin or o['assigned'] == uid, 'Hanya pegawai yang ditugaskan atau admin yang dapat memperbarui pesanan.',403)
            need(not o['locked'], 'Pesanan terkunci. DP harus minimal 50%.',409)
            if action == 'revisions':
                need(o['stage'] == 1 and not o['approved'], 'Revisi hanya tersedia selama tahap desain sebelum persetujuan.',409)
                need(o['revision_count'] < 3, 'Batas maksimal 3 kali revisi sudah tercapai.',409)
                note = string(data,'note',2000)
                db.execute('INSERT INTO revisions(order_id,note,created,actor) VALUES(?,?,?,?)',(oid,note,now(),uid))
                event(db,oid,uid,f'Revisi desain ke-{o["revision_count"]+1} dicatat.')
            elif action == 'approve':
                need(admin, 'Persetujuan desain dicatat oleh admin.',403)
                need(o['stage']==1 and not o['approved'], 'Desain sudah disetujui atau tahap tidak sesuai.',409)
                db.execute('UPDATE orders SET approved=1 WHERE id=?',(oid,))
                event(db,oid,uid,'Admin mencatat persetujuan desain pelanggan.')
            elif action == 'progress':
                target = integer(data,'stage',2,6)
                need(o['approved'], 'Desain harus disetujui sebelum masuk produksi.',409)
                need(target == o['stage']+1, 'Progres harus berurutan. Muat ulang jika data berubah.',409)
                need(target != 6 or o['remaining']==0, 'Lunasi pembayaran sebelum pesanan diselesaikan.',409)
                db.execute('UPDATE orders SET stage=? WHERE id=?',(target,oid))
                note = string(data,'note',500,False)
                event(db,oid,uid,'Progres: '+STAGES[target]+('. '+note if note else '.'))
            else:
                raise Problem('Aksi tidak ditemukan.',404)
        return order(db,oid),None,extra
    if path in ['/api/cash','/api/cash.csv'] and method == 'GET':
        need(admin, 'Laporan kas hanya untuk admin.',403)
        query = parse_qs(env.get('QUERY_STRING',''))
        start = query.get('start',[datetime.now(TZ).strftime('%Y-%m-01')])[0]
        end = query.get('end',[datetime.now(TZ).strftime('%Y-%m-%d')])[0]
        try:
            for day in [start,end]:
                datetime.strptime(day,'%Y-%m-%d')
        except ValueError:
            raise Problem('Tanggal laporan tidak valid.')
        need(start <= end, 'Tanggal mulai harus sebelum tanggal akhir.')
        rows = [dict(r) for r in db.execute('SELECT p.*,o.customer,u.name actor_name FROM payments p JOIN orders o ON o.id=p.order_id JOIN users u ON u.id=p.actor WHERE substr(p.created,1,10) BETWEEN ? AND ? ORDER BY p.created DESC,p.id DESC',(start,end))]
        if path.endswith('.csv'):
            buf = io.StringIO(newline='')
            writer = csv.writer(buf)
            writer.writerow(['Waktu WIB','Invoice','Pelanggan','Metode','Nominal','Pencatat','Catatan'])
            safe = lambda v: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@','\t','\r')) else v
            for r in rows:
                writer.writerow([safe(v) for v in [r['created'],f'PNR-{r["order_id"]:05d}',r['customer'],r['method'],r['amount'],r['actor_name'],r['note']]])
            extra.append(('Content-Disposition', 'attachment; filename="Kas-Panthera.csv"'))
            return ('\ufeff'+buf.getvalue()).encode('utf-8'),'text/csv; charset=utf-8',extra
        return {'rows':rows,'total':sum(r['amount'] for r in rows),'start':start,'end':end},None,extra
    raise Problem('Halaman tidak ditemukan.',404)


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


if __name__ == '__main__':
    init_db()
    host, port = os.environ.get('PANTHERA_HOST','127.0.0.1'), int(os.environ.get('PANTHERA_PORT','8765'))
    print(f'Panthera berjalan di http://{host}:{port}', flush=True)
    with make_server(host,port,application,server_class=Server) as server:
        server.serve_forever()

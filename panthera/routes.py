"""Routing HTTP, sesi, validasi permintaan, dan pemeriksaan CSRF."""
import hmac
import json
import mimetypes
import time
from http.cookies import SimpleCookie

from .auth import handle_login, handle_team
from .cash import handle_cash
from .common import Problem, need
from .config import ROOT
from .orders import handle_orders
from .public import handle_public

def dispatch(env, db):
    path, method = env['PATH_INFO'], env['REQUEST_METHOD']
    extra = []
    if not path.startswith('/api/'):
        need(method == 'GET', 'Metode tidak tersedia.', 405)
        names = {'/': 'index.html', '/pesan': 'customer.html', '/customer.js': 'customer.js', '/customer.css': 'customer.css', '/app.js': 'app.js', '/style.css': 'style.css', '/tokens.css': 'tokens.css', '/base.css': 'base.css'}
        names['/assets/shirt-preview.png'] = 'assets/shirt-preview.png'
        names['/assets/logo-panthera.png'] = 'assets/logo-panthera.png'
        for variant in ('black', 'ivory', 'lavender'):
            names[f'/assets/shirt-{variant}.webp'] = f'assets/shirt-{variant}.webp'
        for asset in ('nongkrong-front', 'nongkrong-back', 'nongkrong-worn', 'model-nongkrong-front', 'model-nongkrong-back', 'model-1312-front'):
            names[f'/assets/{asset}.webp'] = f'assets/{asset}.webp'
        for asset in ('graphic-1312', 'custom-long-sleeve', 'nongkrong-front', 'nongkrong-back', 'men-dont-talk', 'nongkrong-worn', 'nongkrong-worn-front', 'nongkrong-showcase-still', 'graphic-1312-worn'):
            names[f'/assets/{asset}.png'] = f'assets/{asset}.png'
        names['/assets/nongkrong-showcase.gif'] = 'assets/nongkrong-showcase.gif'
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
    result = handle_public(env, db, path, method, data, extra)
    if result is not None:
        return result
    result = handle_login(env, db, path, method, data, extra)
    if result is not None:
        return result
    need(session is not None, 'Silakan masuk terlebih dahulu.', 401)
    admin = session['role'] == 'admin'
    uid = session['user_id']
    if method == 'POST':
        need(hmac.compare_digest(env.get('HTTP_X_CSRF_TOKEN', ''), session['csrf']), 'Sesi formulir kedaluwarsa. Muat ulang halaman.', 403)
        db.execute('BEGIN IMMEDIATE')
    result = handle_team(db, path, method, data, extra, session, admin)
    if result is not None:
        return result
    result = handle_orders(db, path, method, data, extra, admin, uid)
    if result is not None:
        return result
    result = handle_cash(env, db, path, method, extra, admin)
    if result is not None:
        return result
    raise Problem('Halaman tidak ditemukan.',404)

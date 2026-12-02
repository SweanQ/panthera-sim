"""Pembuatan akun, login, logout, dan pengelolaan tim."""
import hmac
import secrets
import time

from .common import Problem, credentials, need, password_hash, string


def handle_login(env, db, path, method, data, extra):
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
    return None


def handle_team(db, path, method, data, extra, session, admin):
    if path == '/api/logout' and method == 'POST':
        db.execute('DELETE FROM sessions WHERE token=?', (session['token'],))
        extra.append(('Set-Cookie', 'panthera=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0'))
        return {'ok':True}, None, extra
    if path == '/api/users':
        if method == 'POST':
            need(admin, 'Hanya admin yang boleh mengelola akun.', 403)
            username, password = credentials(data)
            need(data.get('role') in ['admin', 'pegawai'], 'Peran tidak valid.')
            db.execute('INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)', (string(data,'name',80),username,password_hash(password),data['role']))
        else:
            need(method == 'GET', 'Metode tidak tersedia.',405)
        return [dict(r) for r in db.execute('SELECT id,name,username,role FROM users ORDER BY name')], None, extra
    return None

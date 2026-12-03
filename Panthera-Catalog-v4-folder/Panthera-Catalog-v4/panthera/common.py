"""Validasi, kredensial, dan fungsi data pesanan."""
import hashlib
import re
import secrets
from datetime import datetime

from .config import STAGES, TZ

def now():
    return datetime.now(TZ).isoformat(timespec='seconds')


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

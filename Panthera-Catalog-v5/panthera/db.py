"""Koneksi SQLite dan inisialisasi skema."""
import sqlite3

def connect(db_path):
    db = sqlite3.connect(db_path, timeout=20)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def init_db(db_path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with connect(db_path) as db:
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

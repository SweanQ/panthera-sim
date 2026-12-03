"""Permintaan dan pelacakan pesanan pelanggan."""
import re
import time
from datetime import datetime

from .common import Problem, integer, need, now, order, string
from .config import TZ
from .invoice import invoice


def handle_public(env, db, path, method, data, extra):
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
    return None

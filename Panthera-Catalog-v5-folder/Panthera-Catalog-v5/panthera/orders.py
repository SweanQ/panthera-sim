"""Konfirmasi permintaan, pesanan, pembayaran, dan progres produksi."""
import re
from datetime import datetime

from .common import Problem, event, integer, need, now, order, string
from .config import STAGES
from .invoice import invoice


def handle_orders(db, path, method, data, extra, admin, uid):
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
            note = string(data,'note',300,False)
            prior = db.execute('SELECT * FROM payments WHERE request_key=?',(key,)).fetchone()
            if prior:
                need(prior['order_id'] == oid and prior['amount'] == data.get('amount') and prior['method'] == data.get('method') and prior['note'] == note, 'Kunci pembayaran sudah digunakan untuk transaksi lain.',409)
                return order(db,oid),None,extra
            amount = integer(data,'amount',1,100000000000)
            need(amount <= o['remaining'], 'Pembayaran melebihi sisa tagihan.')
            need(data.get('method') in ['Transfer','Tunai','QRIS'], 'Metode pembayaran tidak valid.')
            db.execute('INSERT INTO payments(order_id,amount,method,note,created,actor,request_key) VALUES(?,?,?,?,?,?,?)',(oid,amount,data['method'],note,now(),uid,key))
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
    return None

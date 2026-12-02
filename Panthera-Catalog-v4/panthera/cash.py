"""Laporan kas masuk dan ekspor CSV."""
import csv
import io
from datetime import datetime
from urllib.parse import parse_qs

from .common import Problem, need
from .config import TZ


def handle_cash(env, db, path, method, extra, admin):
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
    return None

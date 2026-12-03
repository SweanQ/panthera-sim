"""Pembuatan invoice PDF, untuk staf maupun pelanggan."""
import io
from xml.sax.saxutils import escape

from .common import now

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
    table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor('#fff2cd')), ('VALIGN', (0,0), (-1,-1), 'TOP'), ('BOTTOMPADDING',(0,0),(-1,-1),12), ('TOPPADDING',(0,0),(-1,-1),10), ('LINEBELOW',(0,-1),(-1,-1),0.5,colors.HexColor('#cccccc'))]))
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

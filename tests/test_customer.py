import io
import secrets
from datetime import timedelta
import unittest
from pypdf import PdfReader
import test_app as support
import app


Client = support.Client


class CustomerFlow(unittest.TestCase):
    setUp = support.BusinessRules.setUp
    tearDown = support.BusinessRules.tearDown
    def request(self,**changes):
        d={'customer':'Pelanggan web','phone':'081234567890','product':'Kaos komunitas','specification':'Hitam, M 12 L 12','qty':24,'deadline':(app.datetime.now(app.TZ)+timedelta(days=14)).strftime('%Y-%m-%d'),'agreed':True,'token':secrets.token_hex(32)}
        d.update(changes)
        return d

    def test_public_request_to_invoice_and_progress(self):
        guest=Client();d=self.request()
        self.assertEqual(guest.call('public/requests',d)[0],200)
        self.assertIsNone(guest.call('public/status',key=d['token'])[1]['order'])
        self.assertEqual(guest.call('public/invoice',{},key=d['token'])[0],409)
        requests=self.admin.call('requests')[1]
        self.assertEqual(len(requests),1);self.assertNotIn('token',requests[0])
        status,o=self.admin.call(f'requests/{requests[0]["id"]}/accept',{'price':85000,'deadline':d['deadline'],'assigned':2})
        self.assertEqual(status,200);self.assertEqual(o['total'],2040000);self.assertTrue(o['locked'])
        self.assertEqual(self.admin.call(f'requests/{requests[0]["id"]}/accept',{'price':85000,'deadline':d['deadline']})[0],409)
        self.admin.call(f'orders/{o["id"]}/payments',{'amount':1020000,'method':'Transfer','note':'PRIVATE_STAFF_NOTE','request_key':secrets.token_hex(16)})
        public=guest.call('public/status',key=d['token'])[1]
        self.assertEqual(public['order']['stage'],1);self.assertEqual(public['order']['paid'],1020000)
        self.assertNotIn('phone',public);self.assertNotIn('events',public);self.assertNotIn('assigned',public['order'])
        status,pdf=guest.call('public/invoice',{},key=d['token'])
        self.assertEqual(status,200)
        text=''.join(p.extract_text() for p in PdfReader(io.BytesIO(pdf)).pages)
        self.assertIn('1.020.000',text);self.assertNotIn('PRIVATE_STAFF_NOTE',text)

    def test_public_access_is_scoped(self):
        guest=Client();d=self.request();guest.call('public/requests',d)
        self.assertEqual(guest.call('public/status',key=secrets.token_hex(32))[0],404)
        self.assertEqual(guest.call('public/status')[0],404)
        self.assertEqual(guest.call('requests')[0],401)
        self.assertEqual(self.staff.call('requests')[0],403)
        self.assertEqual(self.staff.call('requests/1/accept',{'price':1})[0],403)
        self.assertEqual(guest.call('orders')[0],401)

    def test_public_idempotency_and_validation(self):
        guest=Client();d=self.request()
        self.assertEqual(guest.call('public/requests',d)[0],200)
        self.assertEqual(guest.call('public/requests',d)[0],200)
        self.assertEqual(len(self.admin.call('requests')[1]),1)
        self.assertEqual(guest.call('public/requests',{**d,'qty':25})[0],409)
        for change in [{'qty':0},{'qty':True},{'phone':'abc'},{'agreed':False},{'deadline':'2020-01-01'},{'token':'guess'},{'specification':''}]:
            self.assertEqual(guest.call('public/requests',self.request(**change))[0],400)

    def test_public_request_rate_limit(self):
        guest=Client()
        for _ in range(5):self.assertEqual(guest.call('public/requests',self.request())[0],200)
        self.assertEqual(guest.call('public/requests',self.request())[0],429)



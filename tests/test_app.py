import concurrent.futures
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class Client:
    def __init__(self):
        self.cookie = ''
        self.csrf = ''

    def call(self,path,body=None,csrf=True,key=''):
        path, _, query = path.partition('?')
        payload = json.dumps(body).encode() if body is not None else b''
        env = {'PATH_INFO':'/api/'+path,'QUERY_STRING':query,'REQUEST_METHOD':'POST' if body is not None else 'GET','CONTENT_LENGTH':str(len(payload)),'wsgi.input':io.BytesIO(payload),'HTTP_COOKIE':self.cookie,'HTTP_X_PANTHERA':'1','HTTP_X_CSRF_TOKEN':self.csrf if csrf else '', 'REMOTE_ADDR':'127.0.0.1'}
        env['HTTP_X_ORDER_KEY']=key
        result={}
        def respond(status,headers):
            result['status']=int(status.split()[0]); result['headers']=dict(headers)
        raw=b''.join(app.application(env,respond))
        if 'Set-Cookie' in result['headers']:
            self.cookie=result['headers']['Set-Cookie'].split(';')[0]
        value=json.loads(raw) if 'application/json' in result['headers']['Content-Type'] else raw
        if path=='session' and result['status']==200:
            self.csrf=value['csrf']
        return result['status'],value


class BusinessRules(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        app.DB_PATH=Path(self.tmp.name)/'test.db'; app.init_db()
        self.admin=Client()
        self.assertEqual(self.admin.call('setup',{'name':'Admin uji','username':'admin','password':'PasswordUji123!'})[0],200)
        self.admin.call('session')
        for username in ['pegawai','lainnya']:
            self.admin.call('users',{'name':username,'username':username,'password':'PasswordUji123!','role':'pegawai'})
        self.staff=Client();self.staff.call('login',{'username':'pegawai','password':'PasswordUji123!'});self.staff.call('session')
        self.order=self.admin.call('orders',{'customer':'Pelanggan uji','phone':'081200000','product':'Kaos uji','specification':'Hitam / XL','qty':10,'price':100001,'deadline':'2027-01-20','assigned':2})[1]
        self.path=f'orders/{self.order["id"]}'

    def tearDown(self):
        self.tmp.cleanup()

    def pay(self,amount,key=None):
        return self.admin.call(self.path+'/payments',{'amount':amount,'method':'Transfer','note':'Uji','request_key':key or str(uuid.uuid4())})

    def ready(self):
        self.pay(self.order['minimum_dp'])
        self.admin.call(self.path+'/approve',{})

    def test_lock_until_at_least_half(self):
        self.assertEqual(self.staff.call(self.path+'/revisions',{'note':'Ganti desain'})[0],409)
        self.assertEqual(self.admin.call(self.path+'/approve',{})[0],409)
        self.assertEqual(self.pay(self.order['minimum_dp']-1)[1]['stage'],0)
        self.assertEqual(self.staff.call(self.path+'/progress',{'stage':2})[0],409)
        self.assertEqual(self.pay(1)[1]['stage'],1)

    def test_odd_total_rounds_dp_up(self):
        o=self.admin.call('orders',{'customer':'Uji','phone':'','product':'Kaos','specification':'','qty':1,'price':101,'deadline':'2027-01-20'})[1]
        self.assertEqual(o['minimum_dp'],51)

    def test_revision_limit_is_enforced(self):
        self.pay(self.order['minimum_dp'])
        for i in range(3):
            status,o=self.staff.call(self.path+'/revisions',{'note':f'Revisi {i+1}'})
            self.assertEqual(status,200);self.assertEqual(o['revision_count'],i+1)
        self.assertEqual(self.staff.call(self.path+'/revisions',{'note':'Keempat'})[0],409)

    def test_concurrent_revision_limit(self):
        self.pay(self.order['minimum_dp'])
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            statuses=list(pool.map(lambda i:self.staff.call(self.path+'/revisions',{'note':str(i)})[0],range(6)))
        self.assertEqual(statuses.count(200),3)
        self.assertEqual(self.admin.call(self.path)[1]['revision_count'],3)

    def test_payment_idempotency_and_overpayment(self):
        key=str(uuid.uuid4())
        self.assertEqual(self.pay(100,key)[0],200)
        self.assertEqual(self.pay(100,key)[1]['paid'],100)
        self.assertEqual(self.pay(101,key)[0],409)
        self.assertEqual(self.pay(self.order['total'])[0],400)
        self.assertEqual(self.admin.call(self.path)[1]['paid'],100)

    def test_duplicate_payment_rejects_non_text_note(self):
        key = str(uuid.uuid4())
        self.assertEqual(self.pay(100, key)[0], 200)
        status, _ = self.admin.call(self.path+'/payments', {
            'amount': 100, 'method': 'Transfer', 'note': 42,
            'request_key': key,
        })
        self.assertEqual(status, 400)
        self.assertEqual(self.admin.call(self.path)[1]['paid'], 100)

    def test_concurrent_payments_cannot_overpay(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            statuses=list(pool.map(lambda _:self.pay(self.order['total'])[0],range(2)))
        self.assertEqual(sorted(statuses),[200,400])

    def test_staff_cannot_manage_finance_or_users(self):
        self.assertEqual(self.staff.call('cash')[0],403)
        self.assertEqual(self.staff.call('cash.csv')[0],403)
        self.assertEqual(self.staff.call(self.path+'/payments',{'amount':100})[0],403)
        self.assertEqual(self.staff.call('orders',{})[0],403)
        self.assertEqual(self.staff.call('users',{})[0],403)
        self.ready()
        self.assertEqual(self.staff.call(self.path+'/approve',{})[0],403)

    def test_assignment_controls_updates(self):
        self.ready()
        self.assertEqual(self.admin.call(self.path+'/assign',{'assigned':3})[0],200)
        self.assertEqual(self.staff.call(self.path+'/progress',{'stage':2})[0],403)
        self.assertEqual(self.staff.call(self.path+'/assign',{'assigned':2})[0],403)

    def test_sequential_stages_and_final_payment(self):
        self.pay(self.order['minimum_dp'])
        self.assertEqual(self.staff.call(self.path+'/progress',{'stage':2})[0],409)
        self.admin.call(self.path+'/approve',{})
        self.assertEqual(self.staff.call(self.path+'/revisions',{'note':'Terlambat'})[0],409)
        self.assertEqual(self.staff.call(self.path+'/progress',{'stage':4})[0],409)
        for stage in range(2,6):
            self.assertEqual(self.staff.call(self.path+'/progress',{'stage':stage,'note':'Selesai tahap'})[0],200)
        self.assertEqual(self.staff.call(self.path+'/progress',{'stage':6})[0],409)
        self.pay(self.order['total']-self.order['minimum_dp'])
        self.assertEqual(self.staff.call(self.path+'/progress',{'stage':6})[1]['status'],'Selesai')

    def test_csrf_authentication_and_setup_lock(self):
        self.assertEqual(Client().call('orders')[0],401)
        self.assertEqual(self.admin.call(self.path+'/approve',{},csrf=False)[0],403)
        self.assertEqual(Client().call('setup',{})[0],409)
        self.admin.call('logout',{})
        self.assertEqual(self.admin.call('orders')[0],401)

    def test_cash_uses_payments_and_date_filter(self):
        self.pay(1234);self.pay(2345)
        report=self.admin.call('cash?start=2020-01-01&end=2030-12-31')[1]
        self.assertEqual(report['total'],3579);self.assertEqual(len(report['rows']),2)
        self.assertEqual(self.admin.call('cash?start=2020-01-01&end=2020-02-01')[1]['total'],0)
        self.assertEqual(self.admin.call('cash?start=2030-01-01&end=2020-01-01')[0],400)
        self.assertIn(b'1234',self.admin.call('cash.csv?start=2020-01-01&end=2030-12-31')[1])

    def test_invoice_pdf(self):
        self.pay(1000)
        status,pdf=self.admin.call(self.path+'/invoice')
        self.assertEqual(status,200);self.assertTrue(pdf.startswith(b'%PDF-'));self.assertIn(b'%%EOF',pdf)

    def test_money_and_input_validation(self):
        for amount in [-1,0,1.5,True,'10']:
            self.assertEqual(self.pay(amount)[0],400)
        self.assertEqual(self.admin.call(self.path+'/revisions',{'note':''})[0],409)
        self.pay(self.order['minimum_dp'])
        self.assertEqual(self.admin.call(self.path+'/revisions',{'note':''})[0],400)

    def test_login_rate_limit(self):
        stranger=Client()
        for _ in range(10):
            self.assertEqual(stranger.call('login',{'username':'admin','password':'wrongpass'})[0],401)
        self.assertEqual(stranger.call('login',{'username':'admin','password':'wrongpass'})[0],429)


if __name__=='__main__':
    unittest.main()

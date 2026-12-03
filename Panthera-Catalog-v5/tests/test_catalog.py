"""Verify the real WSGI customer page and the complete catalog asset manifest."""
import tempfile
import unittest
from pathlib import Path
import app

class CatalogAssets(unittest.TestCase):
    def test_customer_and_all_catalog_assets(self):
        old=app.DB_PATH
        with tempfile.TemporaryDirectory() as d:
            app.DB_PATH=Path(d)/'test.db'
            try:
                app.init_db()
                def get(path):
                    result={}
                    def response(status,headers):
                        result['status']=status
                        result['headers']=dict(headers)
                    body=b''.join(app.application({'PATH_INFO':path,'REQUEST_METHOD':'GET'},response))
                    self.assertEqual(result['status'],'200 OK',path)
                    return body,result['headers']['Content-Type']
                page,_=get('/pesan')
                self.assertIn(b'catalog5',page)
                script,_=get('/customer.js')
                self.assertIn(b'nongkrong-showcase.gif',script)
                self.assertIn(b'hero-model-front',script)
                self.assertIn(b'hero-model-back',script)
                self.assertIn(b'nongkrong-worn-front.png',script)
                css,_=get('/customer.css')
                self.assertIn(b'@media(min-width:1200px)',css)
                for name in ('graphic-1312','custom-long-sleeve','nongkrong-front','nongkrong-back','men-dont-talk','nongkrong-worn','nongkrong-worn-front','nongkrong-showcase-still','graphic-1312-worn'):
                    body,mime=get('/assets/'+name+'.png')
                    self.assertEqual(mime,'image/png')
                    self.assertTrue(body.startswith(b'\x89PNG\r\n\x1a\n'))
                body,mime=get('/assets/nongkrong-showcase.gif')
                self.assertEqual(mime,'image/gif')
                self.assertTrue(body.startswith(b'GIF89a'))
                from PIL import Image
                import io
                gif=Image.open(io.BytesIO(body))
                self.assertGreater(gif.n_frames,1)
                self.assertNotIn('loop',gif.info)
                for name in ('model-nongkrong-front','model-nongkrong-back','model-1312-front'):
                    body,mime=get('/assets/'+name+'.webp')
                    self.assertEqual(mime,'image/webp')
                    image=Image.open(io.BytesIO(body))
                    self.assertEqual(image.mode,'RGBA')
                    self.assertEqual(image.getchannel('A').getextrema(),(0,255))
                self.assertIn(b'heroPlayed',script)
                self.assertNotIn(b'motion-toggle',script)
                admin,_=get('/app.js')
                self.assertIn(b'enterWorkspace',admin)
            finally:
                app.DB_PATH=old

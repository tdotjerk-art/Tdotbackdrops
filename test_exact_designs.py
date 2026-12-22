import base64
import io
import sqlite3
import unittest
from PIL import Image
import exact_designs as x

def ex(c,s,a=()):return c.execute(s,a)

class ExactDesignTests(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:')
        x.init(self.c,ex)
        image=Image.new('RGB',(500,400),'white')
        output=io.BytesIO();image.save(output,'JPEG')
        self.data=dict(kind='other',width=48,height=84,quantity=1,finish='white',notes='Submitted design',email='test@example.com',consent=True,image=base64.b64encode(output.getvalue()).decode())
    def tearDown(self):self.c.close()
    def test_exact_request_and_quote(self):
        r=x.submit(self.c,ex,self.data);reference=r['reference']
        self.assertTrue(r['has_photo'])
        self.assertEqual(x.lookup(self.c,ex,reference)['status'],'pending')
        records=x.owner_list(self.c,ex)['records']
        self.assertEqual(records[0]['project']['notes'],'Submitted design')
        self.assertTrue(x.owner_photo(self.c,ex,reference))
        quoted=x.publish(self.c,ex,dict(reference=reference,quote_cents=59999,notes='Exact design'))
        self.assertEqual(quoted['hst_cents'],7800)
        self.assertEqual(quoted['quote_cents'],59999)
        self.assertNotIn('email',quoted)
        self.assertNotIn('image',quoted)
        self.assertIsNone(x.lookup(self.c,ex,'DQ-'+'0'*32))
    def test_reject_bad_image_and_missing_consent(self):
        for changes in (dict(image='bad!'),dict(consent=False),dict(email='bad'),dict(quantity=0)):
            with self.assertRaises(ValueError):x.submit(self.c,ex,dict(self.data,**changes))

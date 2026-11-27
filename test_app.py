import unittest
from app import quote
class QuoteTests(unittest.TestCase):
    def test_server_price(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':2}]});self.assertEqual(r['subtotal'],49800);self.assertFalse(r['payments_enabled'])
    def test_rental(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1}]});self.assertEqual(r['subtotal'],8500)
    def test_reject(self):
        for cart in [[{'id':'bad','qty':1}],[{'id':'BP02-L','qty':0}],[{'id':'BP02-L','qty':True}],[{'id':'BP02-L','qty':1,'price':1}],[{'id':'BP02-L','qty':1},{'id':'BP02-L','qty':1}]]:
            with self.assertRaises(ValueError):quote({'mode':'sale','items':cart})
    def test_past(self):
        with self.assertRaises(ValueError):quote({'mode':'rental','event_date':'2000-01-01','items':[{'id':'BP02-L','qty':1}]})
if __name__=='__main__':unittest.main()

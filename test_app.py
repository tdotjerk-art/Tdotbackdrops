import unittest, sqlite3
from unittest.mock import patch
from app import quote, init_inventory, available_inventory, allocate_rental, owner_authorized, update_inventory
class QuoteTests(unittest.TestCase):
    def test_server_price(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':2}]});self.assertEqual(r['subtotal'],49800);self.assertFalse(r['payments_enabled'])
    def test_rental(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1}]});self.assertEqual(r['subtotal'],8500)
    def test_reject(self):
        for cart in [[{'id':'bad','qty':1}],[{'id':'BP02-L','qty':0}],[{'id':'BP02-L','qty':True}],[{'id':'BP02-L','qty':1,'price':1}],[{'id':'BP02-L','qty':1},{'id':'BP02-L','qty':1}]]:
            with self.assertRaises(ValueError):quote({'mode':'sale','items':cart})
    def test_premium_rental(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':3,'colour':'006'}]})
        self.assertEqual(r['subtotal'],43500)
        self.assertEqual(r['items'][0]['colour_hex'],'#A5B398')
    def test_standard_black(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'002'}]})
        self.assertEqual(r['subtotal'],8500)
    def test_purchase_colour(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'024'}]})
        self.assertEqual(r['subtotal'],24900)
        self.assertEqual(r['items'][0]['colour'],'024')
    def test_invalid_colour(self):
        for mode,code in [('rental','024'),('sale','999')]:
            with self.assertRaises(ValueError):
                quote({'mode':mode,'event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':code}]})
    def test_past(self):
        with self.assertRaises(ValueError):quote({'mode':'rental','event_date':'2000-01-01','items':[{'id':'BP02-L','qty':1}]})
class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(':memory:')
        self.guard=patch('app.DB_URL','')
        self.guard.start()
        self.addCleanup(self.guard.stop)
        self.addCleanup(self.conn.close)
        init_inventory(self.conn)
        self.conn.execute("INSERT INTO rental_inventory VALUES ('BP02-L',2)")
        self.conn.commit()
    def request(self,qty=1,day='2099-01-01'):
        return {'mode':'rental','event_date':day,'items':[{'id':'BP02-L','qty':qty}]}
    def test_inventory_consumption(self):
        self.assertEqual(available_inventory(self.conn,'2099-01-01')['BP02-L'],2)
        with self.conn: allocate_rental(self.conn,self.request(2))
        self.assertEqual(available_inventory(self.conn,'2099-01-01')['BP02-L'],0)
        with self.assertRaises(ValueError):
            with self.conn: allocate_rental(self.conn,self.request())
    def test_separate_dates(self):
        with self.conn: allocate_rental(self.conn,self.request(2))
        with self.conn: allocate_rental(self.conn,self.request(2,'2099-01-02'))
        self.assertEqual(available_inventory(self.conn,'2099-01-03')['BP02-L'],2)
    def test_unknown_stock(self):
        request=self.request()
        request['items']=[{'id':'BP02-S','qty':1}]
        with self.assertRaises(ValueError):
            with self.conn: allocate_rental(self.conn,request)
    def test_all_or_nothing(self):
        request=self.request()
        request['items'].append({'id':'BP02-S','qty':1})
        with self.assertRaises(ValueError):
            with self.conn: allocate_rental(self.conn,request)
        self.assertEqual(available_inventory(self.conn,'2099-01-01')['BP02-L'],2)
    def test_inventory_cannot_reduce_below_allocations(self):
        with self.conn: allocate_rental(self.conn,self.request(2))
        with self.assertRaises(ValueError):
            with self.conn: update_inventory(self.conn,'BP02-L',1)
        with self.conn: update_inventory(self.conn,'BP02-L',3)
        self.assertEqual(available_inventory(self.conn,'2099-01-01')['BP02-L'],1)
    def test_inventory_invalid_quantity(self):
        for qty in [-1, True, 10001]:
            with self.assertRaises(ValueError):
                with self.conn: update_inventory(self.conn,'BP02-L',qty)
class OwnerAuthTests(unittest.TestCase):
    def test_disabled_without_credential(self):
        with patch.dict('os.environ',{'OWNER_DASHBOARD_TOKEN':''}):
            self.assertFalse(owner_authorized('Bearer '))
    def test_authentication(self):
        token='a'*32
        with patch.dict('os.environ',{'OWNER_DASHBOARD_TOKEN':token}):
            self.assertTrue(owner_authorized('Bearer '+token))
            self.assertFalse(owner_authorized('Bearer wrong'))
            self.assertFalse(owner_authorized(None))
if __name__=='__main__':unittest.main()



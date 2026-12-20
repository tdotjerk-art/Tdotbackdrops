import unittest,sqlite3,base64
import storefront_extras as e
class ExtrasTests(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:')
        self.c.execute('CREATE TABLE customers(id TEXT PRIMARY KEY,email TEXT)')
        self.c.execute('CREATE TABLE customer_verified(customer_id TEXT PRIMARY KEY)')
        self.c.execute('CREATE TABLE commercial_orders(reference TEXT PRIMARY KEY,status TEXT)')
        self.c.execute('CREATE TABLE verified_order_links(order_reference TEXT PRIMARY KEY,customer_id TEXT)')
        self.c.execute('CREATE TABLE instant_pickups(reference TEXT,status TEXT)')
        self.c.execute("INSERT INTO customers VALUES ('u','test@example.com'),('other','other@example.com')")
        self.c.execute("INSERT INTO customer_verified VALUES ('u')")
        self.c.execute("INSERT INTO commercial_orders VALUES ('order','completed')")
        self.c.execute("INSERT INTO verified_order_links VALUES ('order','u')")
        e.init(self.c,self.ex)
    def ex(self,c,s,a=()):return c.execute(s,a)
    def test_verified_review_moderation(self):
        r=dict(order='order',name='Customer',rating=1,body='Real feedback')
        with self.assertRaises(ValueError):e.review(self.c,self.ex,'other',r)
        e.review(self.c,self.ex,'u',r)
        self.assertEqual(e.reviews(self.c,self.ex),[])
        owner=e.reviews(self.c,self.ex,True)[0]
        e.moderate(self.c,self.ex,dict(reference=owner['reference'],status='published'))
        self.assertEqual(e.reviews(self.c,self.ex)[0]['rating'],1)
        with self.assertRaises(ValueError):e.review(self.c,self.ex,'u',r)
    def test_cart_isolated_and_retired_removed(self):
        d={'mode':'sale','items':[{'id':'BP03','qty':2,'colour':'001'}]}
        e.save_cart(self.c,self.ex,'u',d,{'BP03':{}},{'001':[]})
        self.assertIsNone(e.get_cart(self.c,self.ex,'other',{'BP03':{}}))
        self.assertEqual(e.get_cart(self.c,self.ex,'u',{})['items'],[])
        e.save_cart(self.c,self.ex,'u',{'clear':True},{},{})
        self.assertIsNone(e.get_cart(self.c,self.ex,'u',{}))
    def test_plans_draft_and_entitlement(self):
        from quote_pdf import render_custom_pdf
        pdf=b'%PDF-1.4\n%%EOF\n'
        ident=e.add_plan(self.c,self.ex,dict(title='Approved plan',description='PDF',price=1000,pdf=base64.b64encode(pdf).decode()))
        self.assertEqual(e.plan_list(self.c,self.ex),[])
        self.assertIsNone(e.plan_pdf(self.c,self.ex,ident,'u'))
        e.publish(self.c,self.ex,dict(id=ident,published=True))
        self.assertEqual(e.plan_list(self.c,self.ex)[0]['price'],1000)
        e.grant(self.c,self.ex,dict(id=ident,email='test@example.com',payment_reference='paid-test'))
        self.assertEqual(e.plan_pdf(self.c,self.ex,ident,'u'),pdf)
        self.assertIsNone(e.plan_pdf(self.c,self.ex,ident,'other'))
    def test_travel_bag_cannot_be_quoted(self):
        import app
        with self.assertRaises(ValueError):app.quote({'mode':'sale','items':[{'id':'TB-S','qty':1}]})

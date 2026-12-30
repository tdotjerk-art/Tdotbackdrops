import unittest, sqlite3
from unittest.mock import patch
from app import pilot_reserve, pilot_cancel, pilot_list, quote, init_inventory, available_inventory, allocate_rental, owner_authorized, update_inventory, current_products, update_prices
class QuoteTests(unittest.TestCase):
    def test_server_price(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':2}]});self.assertEqual(r['subtotal'],71998);self.assertFalse(r['payments_enabled'])
    def test_classic_arch_trio(self):
        items=[{'id':'BP02-'+size,'qty':1} for size in ('S','M','L')]
        self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],59999)
        self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],19500)
        items[0]['qty']=2
        self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],84998)
        items[0]['colour']='002'
        self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],96996)
        self.assertEqual(quote({'mode':'sale','items':items[:2]})['subtotal'],91995)
    def test_market_audit_prices(self):
        for pid,sale,rent in [('BP01-S',22999,4500),('BP01-M',27999,6500),('BP01-L',32999,8500),('CS-S',11999,3000),('CS-M',14999,3500),('CS-L',17999,4000),('PB01',54999,10999),('CW01',54999,14900),('CC01',89999,17500),('WS01',14999,3500),('BP03',74999,19999)]:
            items=[{'id':pid,'qty':1}]
            self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],sale)
            self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],rent)
    def test_fluted_pedestal_dimensions(self):
        from app import BY_ID
        for pid, dimensions in [('FP-S','16 in diameter × 24 in high'),('FP-M','18 in diameter × 30 in high'),('FP-L','20 in diameter × 36 in high')]:
            self.assertEqual(BY_ID[pid]['size'],dimensions)
    def test_fluted_package(self):
        items=[{'id':'FP-'+size,'qty':1} for size in ('S','M','L')]
        self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],74999)
        self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],15000)
        items[0]['qty']=2
        self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],99998)
        self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],19500)
        items[0]['colour']='002'
        self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],23498)
    def test_event_package_totals(self):
        arches=['BP02-S','BP02-M','BP02-L']; cakes=['CS-S','CS-M','CS-L']
        for ids,sale,rent in [(arches+cakes+['CW01','WS01'],174994,48400),(arches+cakes+['CC01'],194995,47500),(arches+cakes+['WS01'],119995,33500),(['BP01-L','PB01','WS01'],102997,22999)]:
            items=[{'id':pid,'qty':1} for pid in ids]
            self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],sale)
            self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],rent)
    def test_rental(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1}]});self.assertEqual(r['subtotal'],8500)
    def test_reject(self):
        for cart in [[{'id':'bad','qty':1}],[{'id':'BP02-L','qty':0}],[{'id':'BP02-L','qty':True}],[{'id':'BP02-L','qty':1,'price':1}],[{'id':'BP02-L','qty':1},{'id':'BP02-L','qty':1}]]:
            with self.assertRaises(ValueError):quote({'mode':'sale','items':cart})
    def test_premium_rental(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':3,'colour':'006'}]})
        self.assertEqual(r['subtotal'],31497)
        self.assertEqual(r['items'][0]['colour_hex'],'#A5B398')
    def test_premium_black(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'002'}]})
        self.assertEqual(r['subtotal'],10499)
    def test_standard_white(self):
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'001'}]})
        self.assertEqual(r['subtotal'],8500)
    def test_black_purchase_surcharge(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'002'}]})
        self.assertEqual(r['subtotal'],41998)
    def test_white_purchase(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'001'}]})
        self.assertEqual(r['subtotal'],35999)
    def test_purchase_colour_quantity(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':2,'colour':'002'}]})
        self.assertEqual(r['subtotal'],83996)
    def test_purchase_colour(self):
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'024'}]})
        self.assertEqual(r['subtotal'],41998)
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
class PilotReservationTests(InventoryTests):
    def test_pilot_isolated_and_cancellable(self):
        self.conn.execute('CREATE TABLE product_prices (product_id TEXT PRIMARY KEY, sale INTEGER NOT NULL, rental INTEGER NOT NULL)')
        self.conn.commit()
        with self.conn: r=pilot_reserve(self.conn,self.request(2))
        self.assertTrue(r['reference'].startswith('TEST-'))
        self.assertEqual(available_inventory(self.conn,'2099-01-01')['BP02-L'],2)
        with self.assertRaises(ValueError):
            with self.conn: pilot_reserve(self.conn,self.request())
        with self.conn: pilot_cancel(self.conn,r['reference'])
        self.assertEqual(pilot_list(self.conn)[0]['status'],'cancelled')
        with self.conn: pilot_reserve(self.conn,self.request(2))
    def test_pilot_uses_current_prices(self):
        self.conn.execute('CREATE TABLE product_prices (product_id TEXT PRIMARY KEY, sale INTEGER NOT NULL, rental INTEGER NOT NULL)')
        update_prices(self.conn,'BP02-L',24900,9500)
        self.conn.commit()
        data=self.request();data['items'][0]['colour']='002'
        with self.conn: r=pilot_reserve(self.conn,data)
        self.assertEqual(r['subtotal'],11499)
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
class PriceTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(':memory:')
        self.addCleanup(self.conn.close)
        guard=patch('app.DB_URL','')
        guard.start()
        self.addCleanup(guard.stop)
        self.conn.execute('CREATE TABLE product_prices (product_id TEXT PRIMARY KEY, sale INTEGER NOT NULL, rental INTEGER NOT NULL)')
    def test_default_prices_preserved(self):
        p=next(p for p in current_products(self.conn) if p['id']=='BP02-L')
        self.assertEqual((p['sale'],p['rental']),(35999,8500))
    def test_price_override(self):
        update_prices(self.conn,'BP02-L',27500,9500)
        products=current_products(self.conn)
        r=quote({'mode':'sale','items':[{'id':'BP02-L','qty':2}]},products)
        self.assertEqual(r['subtotal'],55000)
        r=quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'006'}]},products)
        self.assertEqual(r['subtotal'],11499)
    def test_invalid_prices(self):
        for sale,rent in [(0,100),(-1,100),(True,100),(100,0),(100,1.5)]:
            with self.assertRaises(ValueError):update_prices(self.conn,'BP02-L',sale,rent)
        with self.assertRaises(ValueError):update_prices(self.conn,'invalid',100,100)
class MarketAuditMigrationTests(unittest.TestCase):
    def test_existing_overrides_updated_once(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            with app.db() as c:
                app.execute(c,"DELETE FROM catalogue_migrations WHERE id='market-audit-20261216'")
                update_prices(c,'PB01',34900,12500)
                update_prices(c,'TB-S',5555,888)
            app.init()
            with app.db() as c:
                prices={p['id']:p for p in current_products(c)}
                self.assertEqual((prices['PB01']['sale'],prices['PB01']['rental']),(54999,10999))
                self.assertNotIn('TB-S',prices)
                self.assertEqual(app.execute(c, 'SELECT sale,rental FROM product_prices WHERE product_id=?',('TB-S',)).fetchone(),(5555,888))
                update_prices(c,'PB01',55000,11000)
            app.init()
            with app.db() as c:
                prices={p['id']:p for p in current_products(c)}
                self.assertEqual((prices['PB01']['sale'],prices['PB01']['rental']),(55000,11000))
class RoyalWavePriceTests(unittest.TestCase):
    def test_catalogue_and_quote(self):
        items=[{'id':'BP04','qty':1}]
        self.assertEqual(quote({'mode':'sale','items':items})['subtotal'],249999)
        self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':items})['subtotal'],49999)
    def test_existing_override_migrates_once(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            with app.db() as c:
                app.execute(c,"DELETE FROM catalogue_migrations WHERE id='royal-wave-rental-price-20261230'")
                update_prices(c,'BP04',239999,59999)
                update_prices(c,'BP03',74999,18999)
            app.init()
            with app.db() as c:
                prices={p['id']:p for p in current_products(c)}
                self.assertEqual((prices['BP04']['sale'],prices['BP04']['rental']),(239999,49999))
                self.assertEqual(prices['BP03']['rental'],18999)
                self.assertEqual(quote({'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP04','qty':1}]},list(prices.values()))['subtotal'],49999)
                update_prices(c,'BP04',239999,54999)
            app.init()
            with app.db() as c:
                prices={p['id']:p for p in current_products(c)}
                self.assertEqual(prices['BP04']['rental'],54999)
class CustomerAccountTests(unittest.TestCase):
    def setUp(self):
        import accounts
        self.a=accounts
        self.c=sqlite3.connect(':memory:')
        self.addCleanup(self.c.close)
        self.x=lambda c,sql,args=():c.execute(sql,args)
        self.a.init_accounts(self.c,self.x)
        self.email='test@example.com'
        self.password='test-password-12345'
    def test_verify_login_logout(self):
        code=self.a.register(self.c,self.x,self.email,self.password)
        self.assertIsNone(self.a.login(self.c,self.x,self.email,self.password))
        self.a.redeem_code(self.c,self.x,code,'verify','mailbox-owner-password')
        self.assertIsNone(self.a.login(self.c,self.x,self.email,self.password))
        token=self.a.login(self.c,self.x,self.email,'mailbox-owner-password')
        self.assertEqual(self.a.session_customer(self.c,self.x,token),self.email)
        self.a.logout(self.c,self.x,token)
        self.assertIsNone(self.a.session_customer(self.c,self.x,token))
        with self.assertRaises(ValueError):self.a.redeem_code(self.c,self.x,code,'verify',self.password)
    def test_reset_revokes_session(self):
        code=self.a.register(self.c,self.x,self.email,self.password)
        self.a.redeem_code(self.c,self.x,code,'verify',self.password)
        session=self.a.login(self.c,self.x,self.email,self.password)
        code=self.a.issue_code(self.c,self.x,self.email,'reset')
        self.a.redeem_code(self.c,self.x,code,'reset','new-password-12345')
        self.assertIsNone(self.a.session_customer(self.c,self.x,session))
        self.assertIsNone(self.a.login(self.c,self.x,self.email,self.password))
        self.assertTrue(self.a.login(self.c,self.x,self.email,'new-password-12345'))
    def test_multiple_verification_links_invalidated(self):
        first=self.a.register(self.c,self.x,self.email,self.password)
        second=self.a.issue_code(self.c,self.x,self.email,'verify')
        self.a.redeem_code(self.c,self.x,first,'verify',self.password)
        with self.assertRaises(ValueError):
            self.a.redeem_code(self.c,self.x,second,'verify','different-password-123')
        self.assertIsNone(self.a.issue_code(self.c,self.x,self.email,'verify'))
        self.assertTrue(self.a.login(self.c,self.x,self.email,self.password))
    def test_expired_code(self):
        code=self.a.register(self.c,self.x,self.email,self.password)
        self.c.execute('UPDATE customer_codes SET expires=0')
        with self.assertRaises(ValueError):self.a.redeem_code(self.c,self.x,code,'verify',self.password)
    def test_password_hash(self):
        hashed=self.a.password_hash(self.password)
        self.assertNotIn(self.password,hashed)
        self.assertTrue(self.a.password_matches(self.password,hashed))
        self.assertFalse(self.a.password_matches('wrong-password-123',hashed))
class PilotTests(unittest.TestCase):
    def test_private_pilot(self):
        from app import pilot_email_allowed,accounts_enabled
        with patch.dict('os.environ',{'CUSTOMER_ACCOUNTS_ENABLED':'pilot','BREVO_API_KEY':'test','BREVO_SENDER_EMAIL':'test@example.com','PUBLIC_ORIGIN':'https://example.com'}):
            self.assertTrue(accounts_enabled())
            self.assertTrue(pilot_email_allowed('TEST@example.com'))
            self.assertFalse(pilot_email_allowed('other@example.com'))
        with patch.dict('os.environ',{'CUSTOMER_ACCOUNTS_ENABLED':'0'}):
            self.assertFalse(accounts_enabled())
class BrevoTests(unittest.TestCase):
    def test_email_test_request(self):
        import accounts,json
        from unittest.mock import MagicMock
        with patch.dict('os.environ',{'BREVO_API_KEY':'fake-test-key','BREVO_SENDER_EMAIL':'test@example.com','PUBLIC_ORIGIN':'https://example.com'}):
            with patch('accounts.urlopen') as call:
                call.return_value.__enter__.return_value.status=201
                accounts.send_test_email()
                req=call.call_args.args[0]
                self.assertEqual(req.full_url,'https://api.brevo.com/v3/smtp/email')
                self.assertEqual(json.loads(req.data)['to'],[{'email':'test@example.com'}])
    def test_email_configuration_required(self):
        import accounts
        with patch.dict('os.environ',{},clear=True):
            self.assertFalse(accounts.email_configured())
            with self.assertRaises(RuntimeError):accounts.send_test_email()
if __name__=='__main__':unittest.main()



class ReservationEmailTests(unittest.TestCase):
    def test_email_content_and_test_recipient(self):
        import accounts, json
        from unittest.mock import MagicMock
        r={'reference':'TEST-example','event_date':'2099-01-01','items':[{'name':'Classic arch — Large','qty':1,'colour_name':'Matte Black','unit':10499}],'subtotal':10499,'status':'active'}
        with patch.dict('os.environ',{'BREVO_API_KEY':'test-key','BREVO_SENDER_EMAIL':'owner@example.com','PUBLIC_ORIGIN':'https://example.com'}):
            with patch('accounts.urlopen') as send:
                send.return_value.__enter__.return_value.status=201
                accounts.send_reservation_test_email(r)
                payload=json.loads(send.call_args.args[0].data)
                self.assertEqual(payload['to'],[{'email':'owner@example.com'}])
                self.assertIn('TEST',payload['subject'])
                self.assertIn('104.99',payload['textContent'])
                r['status']='cancelled'
                accounts.send_reservation_test_email(r)
                self.assertIn('Cancellation',json.loads(send.call_args.args[0].data)['subject'])

class CustomerHistoryTests(unittest.TestCase):
    def test_history_isolation_and_cancellation(self):
        import app
        c=sqlite3.connect(':memory:')
        self.addCleanup(c.close)
        with patch('app.DB_URL',''):
            c.executescript("CREATE TABLE test_quotes(id TEXT,mode TEXT,items TEXT,total INTEGER,event_date TEXT,created_at TEXT);CREATE TABLE customer_quote_links(reference TEXT,customer_id TEXT);CREATE TABLE customer_pilot_links(reference TEXT,customer_id TEXT);CREATE TABLE pilot_cancel_requests(reference TEXT PRIMARY KEY,created_at INTEGER);CREATE TABLE pilot_quote_uses(quote_reference TEXT PRIMARY KEY,reservation_reference TEXT);CREATE TABLE quote_fulfilment(reference TEXT PRIMARY KEY,method TEXT,postal_code TEXT);CREATE TABLE quote_delivery_estimates(reference TEXT PRIMARY KEY,estimate TEXT NOT NULL);")
            init_inventory(c)
            c.execute("INSERT INTO rental_pilot VALUES ('TEST-x','2099-01-01','[]',4500,'active',1)")
            c.execute("INSERT INTO customer_pilot_links VALUES ('TEST-x','a')")
            self.assertEqual(len(app.customer_history(c,'a')['reservations']),1)
            self.assertEqual(app.customer_history(c,'b')['reservations'],[])
            with self.assertRaises(ValueError):app.request_pilot_cancellation(c,'b','TEST-x')
            app.request_pilot_cancellation(c,'a','TEST-x')
            self.assertTrue(app.customer_history(c,'a')['reservations'][0]['cancellation_requested'])

class QuoteEmailTests(unittest.TestCase):
    def test_quote_mail_private_recipient_and_prices(self):
        import accounts,json
        r={'reference':'example','mode':'sale','event_date':None,'subtotal':30899,'items':[{'name':'Classic arch — Large','size':'36 × 72 in','colour':'002','colour_name':'Matte Black','qty':1,'unit':30899}]}
        with patch.dict('os.environ',{'BREVO_API_KEY':'test','BREVO_SENDER_EMAIL':'owner@example.com','PUBLIC_ORIGIN':'https://example.com'}):
            with patch('accounts.urlopen') as send:
                send.return_value.__enter__.return_value.status=201
                accounts.send_quote_test_email(r,'owner@example.com')
                payload=json.loads(send.call_args.args[0].data)
                self.assertEqual(payload['to'],[{'email':'owner@example.com'}])
                self.assertIn('59.99',payload['textContent'])
                self.assertIn('308.99',payload['textContent'])
                self.assertIn('Quotation confirmation',payload['htmlContent'])
                with self.assertRaises(ValueError):accounts.send_quote_test_email(r,'other@example.com')

class QuotePDFTests(unittest.TestCase):
    def test_pdf_bytes(self):
        from quote_pdf import render_quote_pdf
        content=render_quote_pdf({'reference':'TEST-pdf','mode':'sale','event_date':None,'subtotal':30899,'items':[{'name':'Classic arch — Large','qty':1,'unit':30899,'colour_name':'Matte Black'}]})
        self.assertTrue(content.startswith(b'%PDF-'))
        self.assertGreater(len(content),1000)

class FulfilmentTests(unittest.TestCase):
    def test_delivery_and_pickup(self):
        from app import fulfilment
        self.assertEqual(fulfilment({'fulfilment':'delivery','postal_code':'m6r2k3'})['postal_code'],'M6R 2K3')
        self.assertIsNone(fulfilment({'fulfilment':'delivery','postal_code':'M6R 2K3'})['delivery_fee'])
        self.assertEqual(fulfilment({'fulfilment':'pickup'})['delivery_fee'],0)
        with self.assertRaises(ValueError):fulfilment({'fulfilment':'delivery','postal_code':'invalid'})

class SavedQuoteFlowTests(unittest.TestCase):
    def test_saved_quote_to_reservation(self):
        import app,json,tempfile,os
        with tempfile.TemporaryDirectory() as folder, patch('app.DB_URL',''), patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'002'}]}
            q=app.quote(data)
            with app.db() as c:
                app.execute(c,"INSERT INTO customers VALUES ('a','a@example.com','dummy',1)")
                app.execute(c,"INSERT INTO customers VALUES ('b','b@example.com','dummy',1)")
                app.execute(c,"INSERT INTO rental_inventory VALUES ('BP02-L',2)")
                app.execute(c,"INSERT INTO test_quotes VALUES (?,?,?,?,?,?)",('q','1','rental',json.dumps(q['items']),q['subtotal'],q['event_date']))
                app.execute(c,"INSERT INTO customer_quote_links VALUES ('q','a')")
            with self.assertRaises(ValueError):
                with app.db() as c:app.reserve_saved_quote(c,'b','q')
            with app.db() as c:r=app.reserve_saved_quote(c,'a','q')
            self.assertEqual(r['subtotal'],10499)
            with self.assertRaises(ValueError):
                with app.db() as c:app.reserve_saved_quote(c,'a','q')
            with app.db() as c:
                self.assertEqual(app.customer_history(c,'a')['quotes'][0]['reservation_reference'],r['reference'])
                self.assertEqual(app.customer_history(c,'b')['reservations'],[])
                self.assertEqual(app.available_inventory(c,'2099-01-01')['BP02-L'],2)
                app.request_pilot_cancellation(c,'a',r['reference'])
            with app.db() as c:app.pilot_cancel(c,r['reference'])
            with app.db() as c:self.assertEqual(app.customer_history(c,'a')['reservations'][0]['status'],'cancelled')

class CommercialRequestTests(unittest.TestCase):
    def test_request_and_duplicate(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'name':'Test Customer','email':'test@example.com','consent':True,'request_key':'test-request-key-123456789','quotation':{'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'002'}]}}
            with app.db() as c:r=app.commercial_request(c,data)
            self.assertEqual(r['quotation']['subtotal'],41998)
            with app.db() as c:
                self.assertTrue(app.commercial_request(c,data)['duplicate'])
                self.assertEqual(len(app.commercial_list(c)),1)
            data['consent']=False
            with self.assertRaises(ValueError):
                with app.db() as c:app.commercial_request(c,data)

class DeliveryZoneTests(unittest.TestCase):
    def test_zone_activation_and_pickup(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            with app.db() as c:
                z={'prefix':'M6R','label':'Test zone','sale_fee':3000,'rental_fee':5000,'enabled':False}
                app.save_delivery_zone(c,z)
                self.assertIsNone(app.delivery_price(c,'delivery','M6R 2K3','sale')['delivery_fee'])
                z['enabled']=True
                app.save_delivery_zone(c,z)
                self.assertEqual(app.delivery_price(c,'delivery','M6R 2K3','sale')['delivery_fee'],3000)
                self.assertEqual(app.delivery_price(c,'delivery','M6R 2K3','rental')['delivery_fee'],5000)
                self.assertIsNone(app.delivery_price(c,'delivery','M9B 1A1','sale')['delivery_fee'])
                self.assertEqual(app.pickup_preference({'pickup_date':'2099-01-01','pickup_window':'morning'},'pickup')['window'],'morning')
                with self.assertRaises(ValueError):app.pickup_preference({'pickup_date':'2099-01-01','pickup_window':'morning'},'delivery')

class CommercialOrderTests(unittest.TestCase):
    def test_order_payment_stock_and_invoice(self):
        import app,tempfile,os
        from order_invoice import invoice_pdf
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'name':'Test Customer','email':'test@example.com','consent':True,'request_key':'test-order-request-123456789','quotation':{'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'002'}]}}
            with app.db() as c:
                app.execute(c,"INSERT INTO rental_inventory VALUES ('BP02-L',1)")
                r=app.commercial_request(c,data)
            with app.db() as c:ref=app.confirm_commercial_order(c,{'reference':r['reference'],'delivery':0,'tax':0,'agreed':True})
            with app.db() as c:
                self.assertEqual(app.available_inventory(c,'2099-01-01')['BP02-L'],0)
                self.assertEqual(app.commercial_orders(c)[0]['balance'],10499)
            p={'reference':ref,'amount':5000,'method':'cash','payment_key':'test-payment-key-123456789'}
            with app.db() as c:app.record_manual_payment(c,p)
            with app.db() as c:app.record_manual_payment(c,p)
            with app.db() as c:
                o=app.commercial_orders(c)[0]
                self.assertEqual(o['balance'],5499)
                self.assertTrue(invoice_pdf(o).startswith(b'%PDF-'))
            with self.assertRaises(ValueError):
                with app.db() as c:app.change_order_status(c,{'reference':ref,'status':'cancelled'})

class RefundTests(unittest.TestCase):
    def test_refund_then_cancel(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'name':'Test Customer','email':'test@example.com','consent':True,'request_key':'refund-order-request-123456789','quotation':{'mode':'rental','event_date':'2099-01-01','items':[{'id':'BP02-L','qty':1,'colour':'002'}]}}
            with app.db() as c:
                app.execute(c,"INSERT INTO rental_inventory VALUES ('BP02-L',1)")
                r=app.commercial_request(c,data)
            with app.db() as c:ref=app.confirm_commercial_order(c,{'reference':r['reference'],'delivery':0,'tax':0,'agreed':True})
            with app.db() as c:app.record_manual_payment(c,{'reference':ref,'amount':5000,'method':'cash','payment_key':'refund-payment-123456789'})
            refund={'reference':ref,'amount':5000,'method':'cash','reason':'Customer cancellation','refund_key':'refund-key-test-123456789'}
            with app.db() as c:app.record_manual_refund(c,refund)
            with app.db() as c:app.record_manual_refund(c,refund)
            with app.db() as c:app.change_order_status(c,{'reference':ref,'status':'cancelled'})
            with app.db() as c:
                o=app.commercial_orders(c)[0]
                self.assertEqual(o['refunded'],5000)
                self.assertEqual(o['balance'],0)
                self.assertEqual(app.available_inventory(c,'2099-01-01')['BP02-L'],1)

class CheckoutNoticeTests(unittest.TestCase):
    def test_card_preference_requires_public_checkout(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'name':'Checkout Tester','email':'checkout@example.com','consent':True,'request_key':'checkout-card-preference-test','payment_preference':'card','quotation':{'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'002'}]}}
            with patch.dict(os.environ,{'CUSTOMER_ACCOUNTS_ENABLED':'pilot'}),patch('app.accounts_enabled',return_value=True),patch('app.stripe_live.launch_enabled',return_value=True),app.db() as c:
                with self.assertRaisesRegex(ValueError,'not available'):app.commercial_request(c,data)
            with patch.dict(os.environ,{'CUSTOMER_ACCOUNTS_ENABLED':'1'}),patch('app.accounts_enabled',return_value=True),patch('app.stripe_live.launch_enabled',return_value=True),patch('app.stripe_live.create') as create,app.db() as c:
                result=app.commercial_request(c,data)
                self.assertEqual(result['quotation']['payment_preference'],'card')
                self.assertEqual(result['status'],'new')
                self.assertEqual(app.commercial_orders(c),[])
                create.assert_not_called()

    def test_confirmed_card_order_links_only_matching_verified_email(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'name':'Customer','email':'match@example.com','consent':True,'request_key':'checkout-card-link-test-123','payment_preference':'card','quotation':{'mode':'sale','items':[{'id':'BP02-L','qty':1}]}}
            with patch('app.storefront_card_available',return_value=True),app.db() as c:
                result=app.commercial_request(c,data)
                app.execute(c,'INSERT INTO customers VALUES (?,?,?,?)',('match','match@example.com','unused',0))
                app.execute(c,'INSERT INTO customers VALUES (?,?,?,?)',('other','other@example.com','unused',0))
                app.execute(c,'INSERT INTO customer_verified VALUES (?)',('other',))
            with app.db() as c:
                ref=app.confirm_commercial_order(c,{'reference':result['reference'],'delivery':0,'tax':0,'agreed':True})
                app.link_confirmed_card_orders(c,'other')
                app.link_confirmed_card_orders(c,'match')
                self.assertEqual(app.customer_order_rows(c,'match'),[])
                self.assertEqual(app.customer_order_rows(c,'other'),[])
                app.execute(c,'INSERT INTO customer_verified VALUES (?)',('match',))
                app.link_confirmed_card_orders(c,'match')
                app.link_confirmed_card_orders(c,'match')
                self.assertEqual(len(app.customer_order_rows(c,'match',ref)),1)
                self.assertEqual(app.customer_order_rows(c,'other',ref),[])

    def test_checkout_notice_and_customer_isolation(self):
        import app,tempfile,os
        with tempfile.TemporaryDirectory() as folder,patch('app.DB_URL',''),patch('app.SQLITE_PATH',os.path.join(folder,'test.sqlite')):
            app.init()
            data={'name':'Test Customer','email':'test@example.com','consent':True,'request_key':'checkout-order-request-123456789','payment_preference':'etransfer','quotation':{'mode':'sale','items':[{'id':'BP02-L','qty':1,'colour':'002'}]}}
            with app.db() as c:
                r=app.commercial_request(c,data)
                self.assertEqual(r['quotation']['payment_preference'],'etransfer')
            with app.db() as c:
                ref=app.confirm_commercial_order(c,{'reference':r['reference'],'delivery':0,'tax':0,'agreed':True})
                notice,order=app.prepare_order_notice(c,ref)
                self.assertEqual(order['reference'],ref)
                self.assertEqual(app.customer_order_rows(c,'unrelated-customer'),[])
            with patch('app.accounts.send_order_invoice') as sender:
                self.assertEqual(app.deliver_order_notice(notice,order),'accepted')
                sender.assert_called_once_with(order)
            with app.db() as c:
                self.assertEqual(app.commercial_orders(c)[0]['notice_status'],'accepted')
                with self.assertRaises(ValueError):app.prepare_order_notice(c,ref)
            with app.db() as c:
                app.execute(c,'INSERT INTO customers VALUES (?,?,?,?)',('verified-test','test@example.com','unused',0))
                app.execute(c,'INSERT INTO customer_verified VALUES (?)',('verified-test',))
                app.execute(c,'INSERT INTO verified_order_links VALUES (?,?)',(ref,'verified-test'))
                self.assertEqual(len(app.customer_order_rows(c,'verified-test',ref)),1)
                self.assertEqual(app.customer_order_rows(c,'other-customer',ref),[])

class LaunchSecurityTests(unittest.TestCase):
    def test_public_origin_and_private_indexing(self):
        import app
        with patch.dict('os.environ',{'PUBLIC_ORIGIN':'https://tdotbackdrops.ca/'}):
            self.assertEqual(app.public_index_origin(),'https://tdotbackdrops.ca')
        with patch.dict('os.environ',{'PUBLIC_ORIGIN':'https://evil.example/<script>'}):
            self.assertEqual(app.public_index_origin(),'https://tdotbackdrops-test-f87y.onrender.com')
        for p in ('/owner','/account','/api/customer/order-invoice','/health'):
            self.assertTrue(app.private_index_path(p))
        for p in ('/','/policies','/sitemap.xml'):
            self.assertFalse(app.private_index_path(p))

class ApprovedRateTests(unittest.TestCase):
    def test_distance_bands_and_deposits(self):
        from app import indicative_delivery_fee,rental_deposit_estimate
        for km,fee in [(0,4999),(10,4999),(10.01,7999),(20,7999),(20.01,10999),(30,10999),(30.01,None),(-1,None)]:
            self.assertEqual(indicative_delivery_fee(km),fee)
        self.assertEqual(rental_deposit_estimate(10499),{'reservation_deposit':5250,'refundable_damage_deposit_minimum':10000})

class PrivateRouteTests(unittest.TestCase):
    def test_route_private_and_fee_boundaries(self):
        import app,json,io
        from unittest.mock import MagicMock
        def result(d):
            m=MagicMock();m.__enter__.return_value=io.StringIO(json.dumps(d));return m
        def point(**kw):return {'features':[{'properties':{'country_code':'ca','state_code':'ON','lat':43.7,'lon':-79.5,**kw}}]}
        with patch.dict('os.environ',{'DELIVERY_DISPATCH_ADDRESS':'75 Private Test Boulevard, Toronto, Ontario','GEOAPIFY_API_KEY':'test-key'}):
            with patch('urllib.request.urlopen',side_effect=[result(point(result_type='amenity',housenumber='75',street='Private Test Blvd')),result(point(postcode='M6R 2K3')),result({'features':[{'properties':{'distance':10001,'time':900}}]})]):
                r=app.private_route_estimate('M6R 2K3')
                self.assertEqual(r['delivery_fee'],7999)
                self.assertEqual(r['estimated_minutes'],15)
                self.assertNotIn('Private test origin',json.dumps(r))
                self.assertNotIn('test-key',json.dumps(r))
                self.assertNotIn('43.7',json.dumps(r))
            with patch('urllib.request.urlopen',side_effect=OSError('unavailable')):
                self.assertIsNone(app.private_route_estimate('M6R 2K3'))

class VisitorAnalyticsTests(unittest.TestCase):
    def test_private_session_metrics(self):
        import sqlite3,visitor_analytics,uuid
        c=sqlite3.connect(':memory:')
        execute=lambda c,q,args=():c.execute(q,args)
        visitor_analytics.init(c,execute)
        sid=str(uuid.uuid4());now=1800000000
        def event(kind,target='/',seconds=0):
            return dict(id=str(uuid.uuid4()),session=sid,event=kind,target=target,seconds=seconds,source='direct',device='mobile')
        view=event('page_view')
        for d in (view,view,event('heartbeat','/',15),event('add_quote','sample')):
            visitor_analytics.record(c,execute,d,{'sample'},now)
        r=visitor_analytics.report(c,execute,7,now)
        self.assertEqual((r['visits'],r['page_views'],r['average_seconds']),(1,1,15))
        self.assertEqual(r['funnel'][0][1],1)
        with self.assertRaises(ValueError):visitor_analytics.record(c,execute,event('colour','private@example.com'),{'sample'},now)
        with self.assertRaises(ValueError):visitor_analytics.record(c,execute,{**view,'email':'private@example.com'},{'sample'},now)
        with self.assertRaises(ValueError):visitor_analytics.record(c,execute,event('heartbeat','/',99),{'sample'},now)

class LayeredRainbowListingTests(unittest.TestCase):
    def test_featured_rainbow_photo_and_listing(self):
        import app
        from PIL import Image
        with Image.open(app.BASE/'public'/'styled'/'rainbow.webp') as im:
            self.assertEqual(im.format,'WEBP')
            im.load()
        html=(app.BASE/'public'/'index.html').read_text()
        self.assertIn('id="layered-rainbow-arch"',html)
        self.assertIn('src="/styled/rainbow.webp?v=styled-only-20261224"',html)
    def test_public_gallery_uses_only_styled_images(self):
        import app
        html=(app.BASE/'public'/'index.html').read_text()
        js=(app.BASE/'public'/'app.js').read_text()
        self.assertNotIn('href="/gallery/',html)
        self.assertNotIn('src="/gallery/',html)
        self.assertNotIn('View original',html)
        self.assertNotIn('View original design reference',js)
        self.assertEqual(html.count('data-gallery-key='),7)
        for name in ('collection','classic','fluted','cart','champagne','bar','welcome'):
            self.assertIn('/styled/'+name+'.webp',html)
            self.assertTrue((app.BASE/'public'/'styled'/(name+'.webp')).is_file())
    def test_old_direct_image_links_only_serve_updated_images(self):
        import app
        from unittest.mock import Mock
        for path,name in (
            ('/gallery/F334A20F-2295-4FF4-A187-2B0DEFEC93FD.png','collection'),
            ('/gallery/33CD7158-0B0F-4C1C-B7DE-E708CF328CC2.png?preview=1','classic'),
            ('/layered-rainbow-arch.webp','rainbow'),
        ):
            handler=Mock(path=path)
            app.Handler.do_GET(handler)
            handler.send.assert_called_once_with(200,(app.BASE/'public'/'styled'/(name+'.webp')).read_bytes(),'image/webp')
        handler=Mock(path='/gallery/A0C41DDD-DD62-40BE-8C36-B8FB0F304638.png')
        app.Handler.do_GET(handler)
        self.assertEqual(handler.send.call_args.args[0],404)

class StripeSandboxTests(unittest.TestCase):
    def test_amount_and_mode(self):
        import stripe_sandbox as s
        order={'status':'confirmed','total':20000,'balance':20000,'paid':0,'quotation':{'mode':'rental','subtotal':18001}}
        self.assertEqual(s.amount(order),9001)
        order['quotation']['mode']='sale'
        self.assertEqual(s.amount(order),20000)
        with patch.dict('os.environ',{'STRIPE_SECRET_KEY':'sk_live_fake'}):self.assertFalse(s.enabled())
    def test_verification(self):
        import stripe_sandbox as s
        d={'id':'cs_test_example','livemode':False,'client_reference_id':'ORD-example','metadata':{'order_reference':'ORD-example'},'amount_total':9001,'currency':'cad','payment_status':'paid','status':'complete'}
        with patch.object(s,'api',return_value=d):
            self.assertEqual(s.verify('cs_test_example','ORD-example',9001),'paid')
            with self.assertRaises(ValueError):s.verify('cs_test_example','ORD-example',9002)
            d['livemode']=True
            with self.assertRaises(ValueError):s.verify('cs_test_example','ORD-example',9001)

    def test_duplicate_session_resume(self):
        import stripe_sandbox as s
        d={'id':'cs_test_example','livemode':False,'client_reference_id':'ORD-example','metadata':{'order_reference':'ORD-example'},'amount_total':9001,'currency':'cad','payment_status':'unpaid','status':'open','url':'https://checkout.stripe.com/c/pay/test'}
        with patch.object(s,'api',return_value=d):
            self.assertEqual(s.resume('cs_test_example','ORD-example',9001),('pending',d['url']))
            d.update(payment_status='paid',status='complete')
            self.assertEqual(s.resume('cs_test_example','ORD-example',9001),('paid',None))
            d.update(payment_status='unpaid',status='expired')
            self.assertEqual(s.resume('cs_test_example','ORD-example',9001),('expired',None))

    def test_signed_webhook(self):
        import stripe_sandbox as s,hmac,hashlib
        raw=b'{"livemode":false,"type":"checkout.session.completed"}'
        key='whsec_fake'
        sig=hmac.new(key.encode(),b'1000.'+raw,hashlib.sha256).hexdigest()
        with patch.dict('os.environ',{'STRIPE_SECRET_KEY':'sk_test_fake','STRIPE_TEST_WEBHOOK_SECRET':key}):
            self.assertEqual(s.webhook_event(raw,'t=1000,v1='+sig,now=1001)['type'],'checkout.session.completed')
            with self.assertRaises(ValueError):s.webhook_event(raw,'t=1000,v1=bad',now=1001)
            with self.assertRaises(ValueError):s.webhook_event(raw,'t=1000,v1='+sig,now=1400)

class StripeLiveGateTests(unittest.TestCase):
    def test_live_gate_and_balance(self):
        import stripe_live as s
        with patch.dict('os.environ',{'STRIPE_LIVE_SECRET_KEY':'rk_live_example','STRIPE_LIVE_ENABLED':'0','STRIPE_LIVE_WEBHOOK_SECRET':'whsec_example'}):
            self.assertFalse(s.launch_enabled())
            with self.assertRaises(ValueError):s.create({},'https://example.com')
        order={'status':'confirmed','total':20000,'balance':20000,'paid':0,'quotation':{'mode':'rental','subtotal':18000}}
        self.assertEqual(s.amount(order),9000)
        order.update(paid=9000,balance=11000)
        self.assertEqual(s.amount(order),11000)
    def test_live_rejects_sandbox(self):
        import stripe_live as s
        with self.assertRaises(ValueError):s.verify('cs_test_example','ORD-example',9000)



class InstantPickupTests(unittest.TestCase):
    def setUp(self):
        import app, os, tempfile
        self.app = app
        self.instant = app.instant_checkout
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        guard=patch.object(app,'DB_URL','')
        guard.start(); self.addCleanup(guard.stop)
        p=patch.object(app,'SQLITE_PATH',self.temp.name+'/fixture.sqlite3')
        p.start(); self.addCleanup(p.stop)
        e=patch.dict(os.environ,{'INSTANT_PICKUP_TAX_BPS':'1300'})
        e.start(); self.addCleanup(e.stop)
        app.init()
        with app.db() as c:
            app.execute(c,'INSERT INTO sale_inventory VALUES (?,?)',('CS-S',1))
            app.execute(c,'UPDATE made_to_order SET enabled=0 WHERE product_id=?',('CS-S',))
        self.data={'name':'A Buyer','email':'buyer@example.com','consent':True,'payment_preference':'undecided',
                   'request_key':'724cdcd1-9206-489a-a105-589d3be97803','expected_total':13559,
                   'quotation':{'mode':'sale','fulfilment':'pickup','items':[{'id':'CS-S','qty':1}]}}

    def reserve(self):
        with self.app.db() as c:
            return self.instant.reserve(c,self.app,self.data,100)

    def count(self):
        with self.app.db() as c:
            return self.app.execute(c,'SELECT quantity FROM sale_inventory WHERE product_id=?',('CS-S',)).fetchone()[0]

    def open_session(self,ref):
        with self.app.db() as c, patch('stripe_live.create',return_value=('cs_live_fixture_used_in_tests','https://checkout.stripe.com/demo',13559)) as create:
            url=self.instant.open_session(c,self.app,ref,110)
            self.assertEqual(create.call_args.kwargs['instant_expiry'],2260)
            self.assertEqual(create.call_args.args[0]['total'],13559)
            return url

    def test_royal_wave_pause_preserves_listing_stock_and_other_checkout(self):
        with self.app.db() as c:
            self.assertIn('BP04', self.instant.paused_products(c,self.app.execute))
            self.assertIn('BP04', {p['id'] for p in self.app.current_products(c)})
            self.app.execute(c,'INSERT INTO sale_inventory VALUES (?,?)',('BP04',1))
        self.data['quotation']['items'].append({'id':'BP04','qty':1})
        self.data['expected_total']=296058
        with self.assertRaisesRegex(ValueError,'Royal Wave automatic payment is paused'):
            self.reserve()
        with self.app.db() as c:
            self.assertEqual(self.app.execute(c,'SELECT quantity FROM sale_inventory WHERE product_id=?',('BP04',)).fetchone()[0],1)
            self.assertEqual(self.app.execute(c,'SELECT COUNT(*) FROM commercial_requests').fetchone()[0],0)
        self.data['quotation']['items'].pop()
        self.data['expected_total']=13559
        self.assertTrue(self.reserve().startswith('ORD-'))

    def test_royal_wave_owner_can_resume_after_pause(self):
        with self.app.db() as c:
            self.app.execute(c,'UPDATE made_to_order SET enabled=1 WHERE product_id=?',('BP04',))
        self.app.init()
        with self.app.db() as c:
            self.assertNotIn('BP04', self.instant.paused_products(c,self.app.execute))

    def test_owner_confirmed_shared_stock_sale_and_rental(self):
        app=self.app
        with app.db() as c:
            self.assertEqual(self.instant.enable_owner_shared_inventory(c,app.execute,['BP04'],app.date.today().isoformat()),[])
            self.assertNotIn('BP04',self.instant.paused_products(c,app.execute))
            self.assertEqual(self.instant.sale_options_stock(c,app.execute,app.date.today().isoformat())['BP04'],1)
        self.data['quotation']['items']=[{'id':'BP04','qty':1}]
        self.data['expected_total']=282499
        ref=self.reserve()
        with app.db() as c:
            self.assertEqual(app.available_inventory(c,'2099-01-01')['BP04'],0)
            self.assertNotIn('BP04',self.instant.sale_options_stock(c,app.execute,app.date.today().isoformat()))
            self.instant.release(c,app,ref)
            self.assertEqual(app.available_inventory(c,'2099-01-01')['BP04'],1)
            app.execute(c,'INSERT INTO rental_allocations VALUES (?,?,?,?)',('test-booking','BP04','2099-01-01',1))
            self.assertNotIn('BP04',self.instant.sale_options_stock(c,app.execute,app.date.today().isoformat()))
        self.data['request_key']='2e5eb415-919d-4f20-9776-ab2f1579b534'
        with self.assertRaisesRegex(ValueError,'production time changed'):self.reserve()
        self.data['expected_production_days']=[5,5]
        self.assertTrue(self.reserve().startswith('ORD-'))
        with app.db() as c:
            self.assertEqual(app.available_inventory(c,'2099-01-01')['BP04'],0)
            self.assertEqual(app.available_inventory(c,'2099-01-02')['BP04'],1)

    def test_owner_corrected_count_replaces_stale_unallocated_quantity(self):
        app=self.app
        with app.db() as c:
            app.execute(c,'INSERT INTO rental_inventory VALUES (?,?)',('BP04',5))
            self.assertEqual(self.instant.enable_owner_shared_inventory(c,app.execute,['BP04'],app.date.today().isoformat()),[])
            self.assertEqual(app.available_inventory(c,'2099-01-02')['BP04'],1)
            self.assertNotIn('BP04',self.instant.paused_products(c,app.execute))

    def test_owner_stock_count_does_not_override_existing_allocations(self):
        app=self.app
        with app.db() as c:
            app.execute(c,'INSERT INTO rental_inventory VALUES (?,?)',('BP04',2))
            app.execute(c,'INSERT INTO rental_allocations VALUES (?,?,?,?)',('test-booking','BP04','2099-01-01',2))
            self.assertEqual(self.instant.enable_owner_shared_inventory(c,app.execute,['BP04'],app.date.today().isoformat()),['BP04'])
            self.assertEqual(app.available_inventory(c,'2099-01-02')['BP04'],2)

    def test_reserve_exact_total_and_idempotency(self):
        ref=self.reserve()
        self.assertEqual(self.reserve(),ref)
        self.assertEqual(self.count(),0)
        self.data['request_key']='2e5eb415-919d-4f20-9776-ab2f1579b534'
        with self.assertRaisesRegex(ValueError,'no longer available'):
            self.reserve()
        with self.app.db() as c:
            self.assertEqual(self.app.commercial_orders(c),[])

    def test_rejects_mismatched_total_custom_colour_and_delivery(self):
        self.data['expected_total']=1
        with self.assertRaisesRegex(ValueError,'total changed'):self.reserve()
        self.data['quotation']['items'][0]['colour']='002'
        with self.app.db() as c:
            q=self.app.quote(self.data['quotation'],self.app.current_products(c))
            self.data['expected_total']=self.instant.final_price(q,1300,True)[1]
        with self.assertRaisesRegex(ValueError,'no longer available'):self.reserve()
        self.data['quotation'].update(fulfilment='delivery',postal_code='M6R1A1')
        with patch.dict(__import__('os').environ,{'INSTANT_DELIVERY_ENABLED':'0'}),self.assertRaisesRegex(ValueError,'only available for pickup'):self.reserve()
        self.assertEqual(self.count(),1)

    def test_made_to_order_mixed_stock_and_production(self):
        with self.app.db() as c:
            self.app.execute(c,"UPDATE made_to_order SET enabled=1 WHERE product_id=?",('CS-S',))
            self.data['quotation']['items'][0]['qty']=4
            q=self.app.quote(self.data['quotation'],self.app.current_products(c))
            self.data['expected_total']=self.instant.final_price(q,1300,True)[1]
        self.data['expected_production_days']=[5,7]
        with self.assertRaisesRegex(ValueError,'production time changed'):self.reserve()
        self.assertEqual(self.count(),1)
        self.data['expected_production_days']=[7,10]
        ref=self.reserve()
        self.assertEqual(self.count(),0)
        with self.app.db() as c:
            order=self.app.order_details(c,self.app.execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?',(ref,)).fetchone())
            self.assertEqual(order['quotation']['made_to_order_quantity'],3)
            self.assertEqual(order['quotation']['production_business_days'],[7,10])
            self.instant.release(c,self.app,ref)
        self.assertEqual(self.count(),1)

    def test_rental_paid_and_expired_holds(self):
        from datetime import date,timedelta
        day=(date.today()+timedelta(days=3)).isoformat()
        with self.app.db() as c:
            self.app.execute(c,'INSERT INTO rental_inventory VALUES (?,?)',('CS-S',2))
            self.data['quotation'].update(mode='rental',event_date=day)
            self.data['quotation']['items'][0]['qty']=2
            q=self.app.quote(self.data['quotation'],self.app.current_products(c))
            self.data['expected_total']=self.instant.extended_price(q,1300,0)[1]
        ref=self.reserve()
        with self.app.db() as c:
            self.assertEqual(self.app.available_inventory(c,day)['CS-S'],0)
            self.assertEqual(self.app.monthly_availability(c,day[:7])[day]['CS-S'],0)
            order=self.app.order_details(c,self.app.execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?',(ref,)).fetchone())
            self.assertEqual(order['quotation']['damage_deposit'],20000)
            self.assertEqual(self.app.stripe_live.amount(order),self.data['expected_total'])
            self.instant.release(c,self.app,ref)
            self.assertEqual(self.app.available_inventory(c,day)['CS-S'],2)
    def test_delivery_full_charge(self):
        self.data['quotation'].update(fulfilment='delivery',postal_code='M6R1A1')
        self.data['delivery_address']='123 Example Street, Toronto'
        with self.app.db() as c:
            q=self.app.quote(self.data['quotation'],self.app.current_products(c))
            self.data['expected_total']=self.instant.extended_price(q,1300,4999)[1]
        with patch.object(self.app,'delivery_price',return_value={'method':'delivery','postal_code':'M6R 1A1','delivery_fee':4999}):
            ref=self.reserve()
        with self.app.db() as c:
            order=self.app.order_details(c,self.app.execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?',(ref,)).fetchone())
            self.assertEqual(order['delivery'],4999)
            self.assertEqual(order['total'],self.data['expected_total'])
            self.assertEqual(order['quotation']['fulfilment']['address'],self.data['delivery_address'])
    def test_stripe_paid_only_once(self):
        ref=self.reserve()
        self.assertEqual(self.open_session(ref),'https://checkout.stripe.com/demo')
        with self.app.db() as c, patch('stripe_live.verify',return_value='paid') as verify:
            self.assertEqual(self.app.settle_live_session(c,'cs_live_fixture_used_in_tests'),'paid')
            self.assertEqual(self.app.settle_live_session(c,'cs_live_fixture_used_in_tests'),'paid')
            verify.assert_called_once()
            orders=self.app.commercial_orders(c)
            self.assertEqual([(o['reference'],o['paid'],o['balance']) for o in orders],[(ref,13559,0)])
        self.assertEqual(self.count(),0)

    def test_stripe_expired_releases_stock_once(self):
        ref=self.reserve()
        self.open_session(ref)
        with self.app.db() as c, patch('stripe_live.verify',return_value='expired'):
            self.assertEqual(self.app.settle_live_session(c,'cs_live_fixture_used_in_tests'),'expired')
            self.assertEqual(self.app.settle_live_session(c,'cs_live_fixture_used_in_tests'),'expired')
            self.assertEqual(self.app.commercial_orders(c),[])
        self.assertEqual(self.count(),1)

    def test_never_issued_session_releases_without_provider(self):
        ref=self.reserve()
        with self.app.db() as c, patch('stripe_live.create') as stripe:
            self.assertIsNone(self.instant.open_session(c,self.app,ref,1000))
            stripe.assert_not_called()
        self.assertEqual(self.count(),1)

    def test_gate_has_no_implicit_tax_rate(self):
        import os
        with patch.dict(os.environ,{'INSTANT_PICKUP_ENABLED':'1','INSTANT_PICKUP_TAX_BPS':''}), patch('stripe_live.launch_enabled',return_value=True):
            self.assertFalse(self.instant.enabled())


class ProductionTimeTests(unittest.TestCase):
    def test_confirmed_made_to_order_timeline(self):
        from instant_checkout import production_business_days
        for quantity, expected in [(1,(5,5)),(2,(5,7)),(3,(7,10)),(4,(7,10)),(5,(9,13)),(6,(9,13)),(10,(13,19)),(100,(103,154))]:
            with self.subTest(quantity=quantity):
                self.assertEqual(production_business_days(quantity),expected)
        for invalid in (0,-1,1.5,True):
            with self.assertRaises(ValueError):
                production_business_days(invalid)



import unittest
from photo_estimate import price
from custom_quote import USAGE,RATES
class PhotoEstimateTests(unittest.TestCase):
    def setUp(self):
        self.p={'width':48,'height':84,'quantity':1,'kind':'other','finish':'white'}
        self.rates=[{'id':k,'name':n,'unit':u,'unit_cents':c} for k,(n,u,c) in RATES.items()]
        self.result={'suitable':True,'curved_skin':True,'description':'Layered curved backdrop','labor_hours':5,'paintable_sqft':65,'usage':dict.fromkeys(USAGE,0)}
        self.result['usage'].update(ply_half=2,bend=1,paint=500,short_screws=8)
    def test_bending_ply_and_labour(self):
        e=price(self.result,self.p,self.rates)
        self.assertEqual(e['labor_cents'],35000)
        self.assertEqual(e['labor_hours'],7)
        self.assertEqual(e['base_labor_hours'],5)
        self.assertEqual(e['allowance_hours'],2)
        self.assertTrue(any(r['total_cents']==7499 and 'bending plywood' in r['name'] for r in e['rows']))
        self.assertEqual(e['grand_total_cents'],e['selling_cents']+e['hst_cents'])
    def test_missing_bend_rejected(self):
        self.result['usage']['bend']=0
        with self.assertRaises(ValueError):price(self.result,self.p,self.rates)
    def test_unfit_rejected(self):
        self.result['suitable']=False
        with self.assertRaises(ValueError):price(self.result,self.p,self.rates)

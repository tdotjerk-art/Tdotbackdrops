import unittest
import custom_quote

class CustomQuoteTests(unittest.TestCase):
    def data(self,kind='arch',**kwargs):
        data=dict(kind=kind,complexity='simple',width=48,height=72,depth=16,sections=5,quantity=1,
                  plan_confirmed=True,reference_photo_attached=False,usage={'ply_half':1},
                  paintable_sqft=0,labor_hours=5)
        data.update(kwargs)
        return data
    def test_no_guessed_materials(self):
        for kind in custom_quote.CATEGORIES:
            out=custom_quote.make_estimate(self.data(kind))
            self.assertEqual(len(out['rows']),1)
            self.assertEqual(out['material_cents'],7298)
            self.assertEqual(out['total_cents'],7298+25000)
            self.assertEqual(out['selling_cents'],out['total_cents'])
            self.assertEqual(out['hst_cents'],(out['selling_cents']*13+50)//100)
            self.assertTrue(out['estimate_only'])
    def test_photo_and_learning_tower_review(self):
        for data in (self.data(reference_photo_attached=True),self.data(plan_confirmed=False),
                     self.data("learning_tower"),self.data("other"),self.data(usage={}),
                     self.data(usage={'unverified':1})):
            with self.assertRaises(ValueError):custom_quote.make_estimate(data)
    def test_screws_waived_and_prorated(self):
        data=self.data(usage={'ply_half':1,'short_screws':6,'long_screws':4})
        out=custom_quote.make_estimate(data)
        self.assertEqual(out['material_cents'],7298)
        self.assertTrue(all(r['included'] for r in out['rows'][1:]))
        data['usage']['short_screws']=7
        out=custom_quote.make_estimate(data)
        self.assertEqual(out['material_cents'],7298+49+58)
    def test_actual_usage_not_packs(self):
        data=self.data(usage={'ply_half':0.5,'bend':0.25,'frame':0.5,'glue':100,'paint':379,'sandpaper':2,'filler':17},paintable_sqft=20)
        out=custom_quote.make_estimate(data)
        self.assertEqual(out['material_cents'],3649+1875+325+274+515+240+152)
        self.assertEqual(out['incidentals_cents'],0)
        self.assertTrue(all(r.get('source_url') for r in out['rows']))
    def test_primer_waiver_under_150(self):
        for area,waived in [(149.99,True),(150,False),(150.01,False)]:
            data=self.data(usage={'ply_half':1,'paint':379,'primer':378},paintable_sqft=area)
            out=custom_quote.make_estimate(data)
            self.assertEqual(out['primer_charge_waived'],waived)
            self.assertEqual(out['material_cents'],7298+515+(0 if waived else 500))
    def test_no_paint_no_primer(self):
        out=custom_quote.make_estimate(self.data())
        self.assertEqual(len(out['rows']),1)
        for data in (self.data(usage={'primer':10}),self.data(usage={'paint':10}),self.data(paintable_sqft=150)):
            with self.assertRaises(ValueError):custom_quote.make_estimate(data)
    def test_invalid(self):
        for value in (0,-1,True,float('nan'),float('inf'),10**400):
            with self.assertRaises(ValueError):custom_quote.make_estimate(self.data(width=value))
        with self.assertRaises(ValueError):custom_quote.make_estimate(self.data(usage={'short_screws':0.5}))
    def test_large_dimensions_and_whole_order_quantities(self):
        data=self.data(width=240.5,height=180,quantity=3)
        out=custom_quote.make_estimate(data)
        self.assertEqual(out['material_cents'],7298)
        self.assertEqual(out['labor_hours'],5)
    def test_legacy_requests_fail_closed(self):
        data=self.data();del data['plan_confirmed']
        with self.assertRaises(ValueError):custom_quote.make_estimate(data)

class MaterialPriceTests(unittest.TestCase):
    def test_migrates_existing_database_once(self):
        import sqlite3
        c=sqlite3.connect(":memory:")
        execute=lambda c,s,a=():c.execute(s,a)
        c.execute("CREATE TABLE custom_design_rates (id TEXT PRIMARY KEY,name TEXT,unit TEXT,unit_cents INTEGER,is_extra INTEGER)")
        c.executemany("INSERT INTO custom_design_rates VALUES (?,?,?,?,0)",[
            ("bend","Old bend","sheet",6000),("ply_half","Old ply","sheet",6000),
            ("ply_threequarter","Old ply","sheet",9999),("hardware","Legacy hardware","allowance",2500)])
        custom_quote.init(c,execute)
        rates={r["id"]:r for r in custom_quote.list_rates(c,execute)}
        self.assertEqual(rates["bend"]["unit_cents"],7499)
        self.assertEqual(rates["ply_half"]["unit_cents"],7298)
        self.assertEqual(rates["ply_threequarter"]["unit_cents"],9999)
        self.assertNotIn("hardware",rates)
        custom_quote.save_rate(c,execute,{"action":"update","id":"bend","unit_cents":9000})
        custom_quote.init(c,execute)
        self.assertEqual(next(r["unit_cents"] for r in custom_quote.list_rates(c,execute) if r["id"]=="bend"),9000)
    def test_rate_persistence_and_extra(self):
        import sqlite3
        c=sqlite3.connect(':memory:')
        execute=lambda c,s,a=():c.execute(s,a)
        custom_quote.init(c,execute)
        data=CustomQuoteTests().data()
        rates=custom_quote.list_rates(c,execute)
        self.assertEqual(rates[0]['unit_cents'],7298)
        self.assertEqual(rates[1]['unit_cents'],8698)
        before=custom_quote.make_estimate(data,rates)
        custom_quote.save_rate(c,execute,{'action':'update','id':'ply_half','unit_cents':8000})
        custom_quote.init(c,execute)
        after=custom_quote.make_estimate(data,custom_quote.list_rates(c,execute))
        self.assertEqual(after['total_cents']-before['total_cents'],702)
        custom_quote.save_rate(c,execute,{'action':'add','name':'Corrugated PVC','unit':'sheet','unit_cents':3000})
        rates=custom_quote.list_rates(c,execute); extra=rates[-1]
        data.update(extra_id=extra['id'],extra_quantity=3)
        with self.assertRaises(ValueError):custom_quote.make_estimate(data,rates)
        custom_quote.save_rate(c,execute,{'action':'remove','id':extra['id']})
        with self.assertRaises(ValueError):
            custom_quote.make_estimate(data,custom_quote.list_rates(c,execute))
        for price in (-1,0,True,1.5,1000001):
            with self.assertRaises(ValueError):custom_quote.save_rate(c,execute,{'action':'update','id':'ply_half','unit_cents':price})
        with self.assertRaises(ValueError):custom_quote.save_rate(c,execute,{'action':'remove','id':'ply_half'})

    def test_http_access_and_prices(self):
        import app, tempfile, threading, json, urllib.request, urllib.error
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp, patch.object(app,'SQLITE_PATH',tmp+'/test.db'), patch.dict('os.environ',{'OWNER_DASHBOARD_TOKEN':'x'*40}):
            app.init()
            server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            host='127.0.0.1:'+str(server.server_port)
            def call(path,data=None,auth=False,origin=True):
                headers={}
                if data is not None:headers.update({'Content-Type':'application/json','Origin':('https://'+host if origin else 'https://example.com')})
                if auth:headers['Authorization']='Bearer '+'x'*40
                req=urllib.request.Request('http://'+host+path,data=None if data is None else json.dumps(data).encode(),headers=headers)
                try:
                    with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.load(r)
                except urllib.error.HTTPError as e:return e.code,json.load(e)
            try:
                owner='/api/owner/material-prices'
                price={'action':'update','id':'ply_half','unit_cents':8100}
                self.assertEqual(call(owner)[0],403)
                self.assertEqual(call(owner,price)[0],403)
                self.assertEqual(call(owner,price,True,False)[0],403)
                self.assertEqual(call(owner,price,True)[0],200)
                self.assertEqual(call(owner,auth=True)[1]['materials'][0]['unit_cents'],8100)
                data=CustomQuoteTests().data()
                code,result=call('/api/custom-design/estimate',data)
                self.assertEqual(code,200)
                self.assertEqual(result['rows'][0]['unit_cents'],8100)
                self.assertEqual(call('/api/custom-design/materials')[1]['materials'],[])
                self.assertEqual(call(owner,{'action':'add','name':'MDF','unit':'sheet','unit_cents':2500},True)[0],200)
                extra=call('/api/custom-design/materials')[1]['materials'][0]
                data.update(extra_id=extra['id'],extra_quantity=2)
                self.assertEqual(call('/api/custom-design/estimate',data)[0],400)
                self.assertTrue(call('/api/custom-design/materials')[1]['usage_rates'])
                data=CustomQuoteTests().data(reference_photo_attached=True)
                self.assertEqual(call('/api/custom-design/estimate',data)[0],400)
            finally:
                server.shutdown();server.server_close();thread.join()


class BusinessUpgradeTests(unittest.TestCase):
    def test_supplier_exact_cad_in_stock(self):
        import supplier_verify,json
        url='https://www.rona.ca/en/product/example-12345678'
        product={'@type':'Product','sku':'12345678','offers':{'@type':'Offer','priceCurrency':'CAD','price':'74.99','availability':'https://schema.org/InStock'}}
        def page(p):return '<script type="application/ld+json">'+json.dumps(p)+'</script>'
        self.assertEqual(supplier_verify.extract(page(product),url),7499)
        for bad in [{**product,'sku':'99999999'},{**product,'offers':{**product['offers'],'priceCurrency':'USD'}},{**product,'offers':{**product['offers'],'availability':'https://schema.org/OutOfStock'}}]:
            with self.assertRaises(ValueError):supplier_verify.extract(page(bad),url)
    def test_pdf_and_quote_email_deduplication(self):
        import sqlite3,quote_history,quote_pdf
        c=sqlite3.connect(':memory:')
        def ex(c,s,a=()):return c.execute(s,a)
        c.execute('CREATE TABLE customers (id TEXT PRIMARY KEY, email TEXT)')
        quote_history.init(c,ex)
        data=CustomQuoteTests().data()
        result=custom_quote.make_estimate(data)
        ref=quote_history.record(c,ex,data,'estimated',None,result)
        quote_history.enqueue(c,ex,ref)
        ref2=quote_history.record(c,ex,data,'estimated',None,result)
        quote_history.enqueue(c,ex,ref2)
        self.assertEqual(c.execute('SELECT status FROM custom_quote_notices WHERE reference=?',(ref2,)).fetchone()[0],'duplicate')
        self.assertTrue(quote_pdf.render_custom_pdf(ref,quote_history.project(data),result).startswith(b'%PDF'))
        self.assertEqual(quote_history.report(c,ex)['total'],2)
    def test_finances_expense_validation(self):
        import sqlite3,business_ops
        c=sqlite3.connect(':memory:')
        def ex(c,s,a=()):return c.execute(s,a)
        c.execute('CREATE TABLE commercial_orders (reference TEXT PRIMARY KEY,snapshot TEXT,total INTEGER,tax INTEGER,status TEXT)')
        c.execute('CREATE TABLE instant_pickups (reference TEXT,status TEXT)')
        c.execute('CREATE TABLE manual_payments (order_reference TEXT,amount INTEGER)')
        c.execute('CREATE TABLE manual_refunds (order_reference TEXT,amount INTEGER)')
        business_ops.init(c,ex)
        d={'date':'2026-01-01','description':'Plywood','category':'materials','amount':7499,'key':'test-expense-00001'}
        business_ops.expense(c,ex,d);business_ops.expense(c,ex,d)
        self.assertEqual(business_ops.finances(c,ex)['expenses'],7499)
        with self.assertRaises(ValueError):business_ops.expense(c,ex,{**d,'amount':-1})

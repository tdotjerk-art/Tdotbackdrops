import unittest
import custom_quote

class CustomQuoteTests(unittest.TestCase):
    def data(self,kind='arch',**kwargs):
        return dict(kind=kind,complexity='simple',width=48,height=72,depth=16,sections=5,quantity=1,**kwargs)
    def test_totals(self):
        for kind in custom_quote.CATEGORIES:
            out=custom_quote.make_estimate(self.data(kind))
            self.assertEqual(out['material_cents'],sum(r['total_cents'] for r in out['rows']))
            self.assertEqual(out['total_cents'],out['material_cents']+out['labor_cents'])
            self.assertTrue(out['estimate_only'])
    def test_price_audit_and_margin(self):
        for kind in custom_quote.CATEGORIES:
            data=self.data(kind);data["complexity"]="detailed"
            out=custom_quote.make_estimate(data)
            cost=out["total_cents"]+out["incidentals_cents"]
            self.assertEqual(out["selling_cents"],(cost*100+69)//70)
            self.assertEqual(out["hst_cents"],(out["selling_cents"]*13+50)//100)
            self.assertEqual(out["grand_total_cents"],out["selling_cents"]+out["hst_cents"])
            self.assertTrue(all(r.get("source_url") for r in out["rows"]))
        out=custom_quote.make_estimate(self.data("plinth"))
        self.assertEqual(next(r["unit_cents"] for r in out["rows"] if "Flexiform" in r["name"]),7499)
    def test_primer_waiver_under_150_square_feet(self):
        for height, expected in [(179.99, True),(180, False),(180.01, False)]:
            data=self.data("panel");data.update(width=60,height=height)
            out=custom_quote.make_estimate(data)
            self.assertEqual(out["primer_charge_waived"],expected)
            self.assertEqual(any("Bulls Eye" in r["name"] for r in out["rows"]),not expected)
            self.assertTrue(any("BEHR" in r["name"] for r in out["rows"]))
            self.assertEqual(out["material_cents"],sum(r["total_cents"] for r in out["rows"]))
    def test_primer_waiver_counts_whole_order_not_waste(self):
        data=self.data("panel");data.update(width=48,height=72,quantity=3)
        out=custom_quote.make_estimate(data)
        self.assertEqual(out["estimated_paintable_sqft"],144)
        self.assertTrue(out["primer_charge_waived"])
        data["quantity"]=4
        out=custom_quote.make_estimate(data)
        self.assertEqual(out["estimated_paintable_sqft"],192)
        self.assertFalse(out["primer_charge_waived"])
    def test_primer_waiver_all_design_types(self):
        for kind in custom_quote.CATEGORIES:
            data=self.data(kind);data.update(width=12,height=12,depth=12)
            out=custom_quote.make_estimate(data)
            self.assertTrue(out["primer_charge_waived"])
            self.assertFalse(any("Bulls Eye" in r["name"] for r in out["rows"]))
            self.assertTrue(any("BEHR" in r["name"] for r in out["rows"]))
    def test_invalid(self):
        for value in (0,-1,True,float('nan'),float('inf'),10**400):
            data=self.data();data['width']=value
            with self.assertRaises(ValueError):custom_quote.make_estimate(data)
    def test_custom_dimensions_without_fixed_limits(self):
        for kind in custom_quote.CATEGORIES:
            data=self.data(kind)
            data.update(width=240.5,height=180,depth=72)
            out=custom_quote.make_estimate(data)
            self.assertGreater(out['total_cents'],0)
            data.update(width=5.125,height=9.5,depth=2.75)
            self.assertGreater(custom_quote.make_estimate(data)['total_cents'],0)
        data=self.data();data.update(width=999,height=200)
        self.assertGreater(custom_quote.make_estimate(data)['total_cents'],0)
        data.update(width=1e300,height=1e300)
        with self.assertRaises(ValueError):custom_quote.make_estimate(data)
    def test_other_design_requires_manual_review(self):
        with self.assertRaises(ValueError):custom_quote.make_estimate(self.data('other'))
    def test_quantity(self):
        data=self.data();one=custom_quote.make_estimate(data);data['quantity']=2
        self.assertEqual(custom_quote.make_estimate(data)['total_cents'],2*one['total_cents'])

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
        self.assertEqual(custom_quote.make_estimate(data,rates)['total_cents'],after['total_cents']+9000)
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
                self.assertEqual(call('/api/custom-design/estimate',data)[1]['total_cents'],result['total_cents']+5000)
            finally:
                server.shutdown();server.server_close();thread.join()

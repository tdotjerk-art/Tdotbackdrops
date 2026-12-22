import unittest
import design_templates as d
from decimal import Decimal as D

def sample(**kwargs):
    p=dict(kind='panel',complexity='simple',width=48,height=72,depth=16,sections=5,opening_width=24,quantity=1,finish='raw',template_confirmed=True)
    p.update(kwargs)
    return p

class AutoTemplateTests(unittest.TestCase):
    def test_single_panel(self):
        r=d.estimate(sample())
        self.assertEqual(r['rows'][0]['quantity'],1)
        self.assertEqual(r['rows'][0]['total_cents'],7298)
        self.assertEqual(r['cut_list'],[{'name':'Rectangular panel','width':48.,'height':72.,'quantity':1}])
        self.assertFalse(any('bending plywood' in x['name'] for x in r['rows']))
        self.assertTrue(r['estimate_only'])
    def test_explicit_flexible_plywood_allowance(self):
        base=d.estimate(sample())
        r=d.estimate(sample(bend_sheets=2))
        bend=next(x for x in r['rows'] if 'bending plywood' in x['name'])
        self.assertEqual(bend['quantity'],2)
        self.assertEqual(bend['total_cents'],14998)
        self.assertEqual(r['material_cents'],base['material_cents']+14998)
        self.assertEqual(r['cut_list'],base['cut_list'])
        self.assertIn('exclude custom curved work',r['review_notice'])
        for invalid in (-1,1.5,True,601):
            with self.assertRaises(ValueError):d.estimate(sample(bend_sheets=invalid))
    def test_nest_rotated_and_kerf(self):
        self.assertEqual(d.sheets([(D(20),D(40))]*4),1)
        self.assertEqual(d.sheets([(D(24),D(96))]*2),2)
        self.assertEqual(d.sheets([(D(95),D(47))]),1)
    def test_material_selected_by_server(self):
        for kind in d.SUPPORTED:
            result=d.estimate(sample(kind=kind,width=36,height=36,depth=16))
            chosen=d.STANDARD_MATERIAL[kind]
            self.assertEqual(result['standard_material'],chosen)
            self.assertTrue(result['rows'][0]['name'].startswith('1/2' if kind in ('arch','open_arch','panel') else '3/4'))
        with self.assertRaises(ValueError):d.estimate(sample(kind='bar',material='ply_half'))
    def test_all_templates(self):
        for kind in d.SUPPORTED:
            r=d.estimate(sample(kind=kind,width=36,height=36,depth=16,finish='white'))
            self.assertGreater(r['total_cents'],0)
            self.assertTrue(r['primer_charge_waived'])
            self.assertFalse(any('bending plywood' in x['name'] for x in r['rows']))
    def test_quantity_and_paint(self):
        r=d.estimate(sample(quantity=2,finish='white'))
        self.assertEqual(r['rows'][0]['quantity'],2)
        self.assertEqual(r['cut_list'][0]['quantity'],2)
        self.assertTrue(r['primer_charge_waived'])
        r=d.estimate(sample(quantity=5,finish='white'))
        self.assertFalse(r['primer_charge_waived'])
        self.assertTrue(any('primer' in x['name'] for x in r['rows']))
    def test_no_unverified_cases(self):
        for opts in (dict(kind='learning_tower'),dict(kind='layered_arch'),dict(complexity='detailed'),dict(template_confirmed=False),dict(material='bend'),dict(quantity=0),dict(finish='other')):
            with self.assertRaises(ValueError):d.estimate(sample(**opts))
    def test_oversized_sections(self):
        for w,h in ((60,84),(96,120),(144,96),(49,97)):
            r=d.estimate(sample(kind='arch',width=w,height=h))
            self.assertGreaterEqual(r['rows'][0]['quantity'],2)
            self.assertTrue(any('seam backing' in p['name'] for p in r['cut_list']))
            self.assertTrue(any('framing lumber' in x['name'] for x in r['rows']))
            self.assertFalse(any('bending plywood' in x['name'] for x in r['rows']))
            self.assertTrue(all((p['width']<=48 and p['height']<=96) or (p['width']<=96 and p['height']<=48) for p in r['cut_list']))
        r=d.estimate(sample(width=96,height=48))
        self.assertEqual(r['rows'][0]['quantity'],1)
        self.assertFalse(any('seam backing' in p['name'] for p in r['cut_list']))
    def test_oversized_panel_quantity_and_labor(self):
        r=d.estimate(sample(width=96,height=96))
        self.assertEqual(r['rows'][0]['quantity'],2)
        self.assertGreater(r['labor_hours'],d.estimate(sample())['labor_hours'])
        double=d.estimate(sample(width=96,height=96,quantity=2,finish='white'))
        self.assertEqual(double['rows'][0]['quantity'],4)
        self.assertFalse(double['primer_charge_waived'])
    def test_open_arch_estimates_uses_opening(self):
        a=d.estimate(sample(kind='open_arch',width=48,height=72,opening_width=24,finish='white'))
        b=d.estimate(sample(kind='open_arch',width=48,height=72,opening_width=36,finish='white'))
        self.assertLess(b['estimated_paintable_sqft'],a['estimated_paintable_sqft'])
        self.assertEqual(a['rows'][0]['quantity'],1)
        with self.assertRaises(ValueError):d.estimate(sample(kind='open_arch',opening_width=48))
    def test_large_shell(self):
        r=d.estimate(sample(kind='bar',width=120,height=36,depth=24))
        self.assertTrue(any('seam backing' in p['name'] for p in r['cut_list']))
    def test_open_back_cubby(self):
        r=d.estimate(sample(kind='cubby',width=48,height=36,depth=12,sections=5,material='ply_threequarter'))
        self.assertEqual(r['cut_list'][1]['quantity'],6)
        self.assertEqual(r['cut_list'][1]['width'],34.5)
        self.assertFalse(any('back' in p['name'].lower() for p in r['cut_list']))
    def test_http_template(self):
        import app,tempfile,threading,json,urllib.request,urllib.error
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp,patch.object(app,'SQLITE_PATH',tmp+'/test.db'):
            app.init()
            server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            host='127.0.0.1:'+str(server.server_port)
            def call(data,origin=True,path='/api/custom-design/template-estimate'):
                req=urllib.request.Request('http://'+host+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','Origin':'https://'+host if origin else 'https://example.com'})
                try:
                    with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.load(r)
                except urllib.error.HTTPError as e:return e.code,json.load(e)
            try:
                code,out=call(sample());self.assertEqual(code,200);ref=out['reference']
                self.assertEqual(call(sample(kind='arch',width=96,height=120))[0],200)
                self.assertEqual(call(sample(kind='learning_tower'))[0],400)
                self.assertEqual(call(sample(),False)[0],403)
                self.assertEqual(call(dict(sample(),event='estimate_email_opened',estimate_reference=ref),path='/api/custom-design/history-event')[0],200)
                self.assertEqual(call(dict(sample(),event='review_email_opened'),path='/api/custom-design/history-event')[0],200)
                def history(token=None):
                    req=urllib.request.Request('http://'+host+'/api/owner/custom-quote-history',headers={'Authorization':'Bearer '+token} if token else {})
                    try:
                        with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.load(r)
                    except urllib.error.HTTPError as e:return e.code,json.load(e)
                self.assertEqual(history()[0],403)
                with patch.dict('os.environ',{'OWNER_DASHBOARD_TOKEN':'x'*40}):
                    status,report=history('x'*40)
                    self.assertEqual(status,200)
                    self.assertEqual(report['total'],5)
                    saved=next(r for r in report['records'] if r['reference']==ref)
                    self.assertEqual(saved['estimate']['total_cents'],out['total_cents'])
                    self.assertIsNone(saved['customer_email'])
                    self.assertEqual(sum(r['event']=='needs_review' for r in report['records']),1)
                    self.assertTrue(any(r['estimate_reference']==ref for r in report['records']))
                with app.db() as c:
                    import quote_history
                    app.execute(c,'INSERT INTO customers VALUES (?,?,?,?)',('test-user','customer@example.invalid','not-a-real-hash',1))
                    r=quote_history.record(c,app.execute,dict(sample(),private_input='do not save',photo='not saved'),'estimated','test-user',out)
                    saved=next(x for x in quote_history.report(c,app.execute)['records'] if x['reference']==r)
                    self.assertEqual(saved['customer_email'],'customer@example.invalid')
                    self.assertNotIn('private_input',saved['project'])
                    self.assertNotIn('photo',saved['project'])

            finally:server.shutdown();server.server_close();thread.join()

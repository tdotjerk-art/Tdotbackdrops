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
    def test_invalid(self):
        for value in (0,999,True,float('nan')):
            data=self.data();data['width']=value
            with self.assertRaises(ValueError):custom_quote.make_estimate(data)
    def test_other_design_requires_manual_review(self):
        with self.assertRaises(ValueError):custom_quote.make_estimate(self.data('other'))
    def test_quantity(self):
        data=self.data();one=custom_quote.make_estimate(data);data['quantity']=2
        self.assertEqual(custom_quote.make_estimate(data)['total_cents'],2*one['total_cents'])

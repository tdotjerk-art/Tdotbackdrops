import os
import tempfile
import unittest
from unittest.mock import patch

import app
import stripe_live
import stripe_refunds

SID='cs_live_local_refund_fixture'
PI='pi_local_refund_fixture'
REF='ORD-fixture-refund01'
PAYMENT=33500


class CardRefundTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for attr,value in [('DB_URL',''),('SQLITE_PATH',tmp.name+'/refund-fixture.sqlite')]:
            p=patch.object(app,attr,value);p.start();self.addCleanup(p.stop)
        app.init()
        with app.db() as c:
            req=app.commercial_request(c,{'name':'Fixture Buyer','email':'fixture@example.com','consent':True,'request_key':'fixture-refund-request-001',
                'quotation':{'mode':'sale','fulfilment':'pickup','items':[{'id':'CS-S','qty':1}]}})
        with app.db() as c:
            order=app.confirm_commercial_order(c,{'reference':req['reference'],'tax':0,'delivery':0,'agreed':True})
            app.execute(c,'UPDATE commercial_orders SET total=? WHERE reference=?',(PAYMENT,order))
            app.execute(c,"INSERT INTO stripe_live_sessions VALUES (?,?,?,?,'paid',?)",(SID,order,'guest-instant',PAYMENT,200))
            app.execute(c,"INSERT INTO manual_payments VALUES (?,?,?,?,'other')",('fixture-card-ledger',order,200,PAYMENT))
        self.ref=order

    def session(self):
        return dict(id=SID,livemode=True,mode='payment',client_reference_id=self.ref,metadata={'order_reference':self.ref},
                    amount_total=PAYMENT,currency='cad',status='complete',payment_status='paid',payment_intent=PI)

    def refund(self,id='re_one',amount=20000,status='succeeded'):
        return dict(id=id,amount=amount,status=status,object='refund',payment_intent=PI,currency='cad',created=400)

    def summary(self):
        with app.db() as c:return app.commercial_orders(c)[0]

    def helper(self,refunds):
        with app.db() as c:return stripe_refunds.reconcile(c,app.execute,SID,self.ref,PAYMENT,PI,refunds)

    def test_pending_success_duplicate_then_failed(self):
        self.helper([self.refund(status='pending')])
        self.assertEqual(self.summary()['refunded'],0)
        self.assertEqual(self.summary()['card_refund_pending'],20000)
        self.helper([self.refund()])
        self.helper([self.refund()])
        order=self.summary()
        self.assertEqual((order['received'],order['refunded'],order['paid'],order['balance']),(33500,20000,13500,0))
        self.assertEqual(order['card_refund_pending'],0)
        self.assertEqual(len(order['refunds']),1)
        with self.assertRaisesRegex(ValueError,'unpaid'): stripe_live.amount(order)
        self.helper([self.refund(status='failed')])
        self.assertEqual(self.summary()['refunded'],0)
        self.assertEqual(self.summary()['balance'],0)

    def test_partial_refunds_wrong_currency_and_overpayment(self):
        self.helper([self.refund(amount=10000),self.refund('re_two',5000)])
        with self.assertRaisesRegex(ValueError,'exceed'):
            self.helper([self.refund('re_three',20000)])
        wrong=self.refund('re_four',1000);wrong['currency']='usd'
        with self.assertRaisesRegex(ValueError,'Unverified'):
            self.helper([wrong])
        self.assertEqual(self.summary()['refunded'],15000)

    def test_full_refund_does_not_cancel_order_or_reopen_payment(self):
        self.helper([self.refund(amount=PAYMENT)])
        order=self.summary()
        self.assertEqual((order['status'],order['paid'],order['balance']),('confirmed',0,0))

    def test_dashboard_sync_is_get_only(self):
        with app.db() as c,patch('stripe_live.enabled',return_value=True),patch('stripe_live.api',side_effect=[self.session(),{'has_more':False,'data':[self.refund()]}]) as api:
            stripe_refunds.owner_sync(c,app,{'reference':self.ref})
            self.assertEqual(api.call_count,2)
            self.assertTrue(all(len(c.args)==1 and not c.kwargs for c in api.call_args_list))
            self.assertIn('payment_intent=pi_',api.call_args_list[1].args[0])
        self.assertEqual(self.summary()['refunded'],20000)

    def test_unrelated_and_out_of_order_webhook(self):
        event={'type':'refund.updated','data':{'object':{'payment_intent':PI}}}
        with app.db() as c,patch('stripe_live.api',return_value={'has_more':False,'data':[]}):
            self.assertTrue(stripe_refunds.sync_event(c,app,event))
        with app.db() as c,patch('stripe_live.api',return_value={'has_more':False,'data':[self.session()]}):
            app.execute(c,"UPDATE stripe_live_sessions SET status='pending' WHERE session_id=?",(SID,))
            self.assertFalse(stripe_refunds.sync_event(c,app,event))
        self.assertEqual(self.summary()['refunded'],0)
        with app.db() as c,patch('stripe_live.api',side_effect=[{'has_more':False,'data':[self.session()]},{'has_more':False,'data':[self.refund()]}]):
            app.execute(c,"UPDATE stripe_live_sessions SET status='paid' WHERE session_id=?",(SID,))
            self.assertTrue(stripe_refunds.sync_event(c,app,event))
        self.assertEqual(self.summary()['refunded'],20000)

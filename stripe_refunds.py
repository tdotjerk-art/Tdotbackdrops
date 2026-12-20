"""Import Stripe card refunds. This module has no money-moving API calls."""
import hashlib
import re
from urllib.parse import urlencode

import stripe_live

REFUND_EVENTS = {'refund.created', 'refund.updated', 'refund.failed', 'charge.refunded', 'charge.refund.updated'}
STATES = {'pending', 'requires_action', 'succeeded', 'failed', 'canceled'}


def identifier(value, prefix):
    return isinstance(value, str) and re.fullmatch(re.escape(prefix) + r'[A-Za-z0-9_]{2,200}', value) is not None


def init(c, run):
    run(c, """CREATE TABLE IF NOT EXISTS stripe_refund_records (
        reference TEXT PRIMARY KEY,
        session_id TEXT NOT NULL REFERENCES stripe_live_sessions(session_id),
        amount BIGINT NOT NULL CHECK(amount>0),
        state TEXT NOT NULL CHECK(state IN ('pending','requires_action','succeeded','failed','canceled')),
        created_at BIGINT NOT NULL)""")


def session_intent(s, sid, ref, cents):
    if (s.get('id') != sid or s.get('livemode') is not True or s.get('mode') != 'payment'
        or s.get('client_reference_id') != ref or s.get('metadata',{}).get('order_reference') != ref
        or s.get('amount_total') != cents or s.get('currency') != 'cad'
        or s.get('status') != 'complete' or s.get('payment_status') != 'paid'
        or not identifier(s.get('payment_intent'), 'pi_')):
        raise ValueError('Stripe payment does not match this website order')
    return s['payment_intent']


def refunds_for_intent(pi):
    data = stripe_live.api('refunds?' + urlencode({'payment_intent':pi,'limit':100}))
    if data.get('has_more') is not False or not isinstance(data.get('data'), list):
        raise RuntimeError('Incomplete Stripe refund list')
    return data['data']


def reconcile(c, run, sid, ref, cents, pi, refunds):
    clean = []
    seen = set()
    for d in refunds:
        rid, state, amount = d.get('id'), d.get('status'), d.get('amount')
        created = d.get('created')
        if (not identifier(rid,'re_') or rid in seen or d.get('object')!='refund'
            or d.get('payment_intent') != pi or d.get('currency') != 'cad' or state not in STATES
            or type(amount) is not int or not 0 < amount <= cents or type(created) is not int or created <= 0):
            raise ValueError('Unverified Stripe refund')
        seen.add(rid)
        clean.append((rid,amount,state,created))
    # Compare with previously imported refunds for this charge too.
    old = dict((rid, amount if state=='succeeded' else 0) for rid,amount,state in run(
        c,'SELECT reference,amount,state FROM stripe_refund_records WHERE session_id=?',(sid,)).fetchall())
    old.update({rid: amount if state=='succeeded' else 0 for rid,amount,state,created in clean})
    if sum(old.values()) > cents:
        raise ValueError('Refunds exceed the Stripe payment')
    for rid,amount,state,created in clean:
        previous=run(c,'SELECT session_id,amount FROM stripe_refund_records WHERE reference=?',(rid,)).fetchone()
        if previous and tuple(previous)!=(sid,amount):
            raise ValueError('Refund is already associated with a different payment')
        run(c,"""INSERT INTO stripe_refund_records VALUES (?,?,?,?,?) ON CONFLICT(reference)
            DO UPDATE SET state=excluded.state""",(rid,sid,amount,state,created))
        key='stripe-refund-'+hashlib.sha256(rid.encode()).hexdigest()
        if state=='succeeded':
            run(c,"""INSERT INTO manual_refunds VALUES (?,?,?,?,'stripe','Card refund verified in Stripe')
                ON CONFLICT(reference) DO NOTHING""",(key,ref,created,amount))
        else:
            run(c,"DELETE FROM manual_refunds WHERE reference=? AND method='stripe' AND order_reference=?",(key,ref))
    return sum(a for _,a,s,_ in clean if s=='succeeded')


def lock_order(c, app, ref):
    return app.execute(c,'SELECT reference FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if app.DB_URL else ''),(ref,)).fetchone()


def owner_sync(c, app, data):
    if not isinstance(data,dict) or set(data)!={'reference'} or not identifier(data['reference'],'ORD-'):
        raise ValueError('Invalid order reference')
    if not stripe_live.enabled():
        raise ValueError('Stripe is not connected')
    if not app.DB_URL:
        app.execute(c,'BEGIN IMMEDIATE')
    ref=data['reference']
    if not lock_order(c,app,ref):raise ValueError('Order not found')
    sessions=app.execute(c,"SELECT session_id,amount FROM stripe_live_sessions WHERE order_reference=? AND status='paid' ORDER BY created_at LIMIT 11",(ref,)).fetchall()
    if not sessions:raise ValueError('No verified Stripe payment on this order')
    if len(sessions)>10:raise ValueError('Too many card payments to sync in one request')
    for sid,cents in sessions:
        pi=session_intent(stripe_live.api('checkout/sessions/'+sid),sid,ref,cents)
        reconcile(c,app.execute,sid,ref,cents,pi,refunds_for_intent(pi))


def sync_event(c, app, event):
    obj=event['data']['object']
    pi=obj.get('payment_intent')
    if not identifier(pi,'pi_'):
        return True  # Stripe activity unrelated to this Checkout integration.
    data=stripe_live.api('checkout/sessions?' + urlencode({'payment_intent':pi,'limit':10}))
    if not isinstance(data.get('data'),list) or data.get('has_more') is not False:
        raise RuntimeError('Incomplete Stripe checkout list')
    for s in data['data']:
        sid=s.get('id')
        if not identifier(sid,'cs_live_'):continue
        row=app.execute(c,'SELECT order_reference,amount,status FROM stripe_live_sessions WHERE session_id=?',(sid,)).fetchone()
        if not row:continue
        ref,cents,status=row
        if status!='paid':return False  # Retry after Checkout settlement, not before.
        lock_order(c,app,ref)
        if session_intent(s,sid,ref,cents)!=pi:raise ValueError('Stripe intent differs')
        reconcile(c,app.execute,sid,ref,cents,pi,refunds_for_intent(pi))
        return True
    return True

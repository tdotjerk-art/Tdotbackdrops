"""Opt-in guest checkout for counted white stock and Ontario pickup only."""
import json
import os
import re
import secrets
import time

import stripe_live


def production_business_days(quantity):
    """Confirmed made-to-order estimate: 5–7 days for the first two,
    then 2–3 business days per additional pair or partial pair."""
    if type(quantity) is not int or quantity < 1:
        raise ValueError('Invalid production quantity.')
    extra_pairs = (max(0, quantity - 2) + 1) // 2
    return 5 + 2 * extra_pairs, 7 + 3 * extra_pairs


def tax_bps():
    value = os.getenv('INSTANT_PICKUP_TAX_BPS', '')
    return int(value) if re.fullmatch(r'[0-9]{1,4}', value) and int(value) <= 3000 else None


def enabled():
    return os.getenv('INSTANT_PICKUP_ENABLED') == '1' and tax_bps() is not None and stripe_live.launch_enabled() and os.getenv('INSTANT_PICKUP_TERMS_CONFIRMED') == '1'


def init(c, run):
    run(c, 'CREATE TABLE IF NOT EXISTS sale_inventory (product_id TEXT PRIMARY KEY, quantity INTEGER NOT NULL CHECK(quantity>=0))')
    run(c, """CREATE TABLE IF NOT EXISTS instant_pickups (
        reference TEXT PRIMARY KEY REFERENCES commercial_orders(reference),
        request_key TEXT UNIQUE NOT NULL, created_at BIGINT NOT NULL,
        expires_at BIGINT NOT NULL, session_id TEXT UNIQUE,
        items TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('reserved','paid','expired')))""")


def final_price(q, rate):
    if q['mode'] != 'sale' or q['fulfilment']['method'] != 'pickup':
        raise ValueError('Instant payment is only available for pickup purchases.')
    if any(item['colour'] != '001' for item in q['items']):
        raise ValueError('Instant payment is only available for standard white stock.')
    if rate is None:
        raise ValueError('Final taxes are not configured.')
    tax = (q['subtotal'] * rate + 5000) // 10000
    total = q['subtotal'] + tax
    if not 50 <= total <= 99999999:
        raise ValueError('Total is outside the allowed card payment range.')
    return tax, total


def reserve(c, app, data, now):
    run = app.execute
    # SQLite locks writers at entry. Postgres locks the sale rows in stable order.
    if not app.DB_URL:
        run(c, 'BEGIN IMMEDIATE')
    expected = data.get('expected_total')
    if type(expected) is not int:
        raise ValueError('Review the final total before paying.')
    key = data.get('request_key')
    if not isinstance(key, str) or not re.fullmatch(r'[a-f0-9-]{36}', key):
        raise ValueError('Invalid checkout key.')
    if data.get('payment_preference') != 'undecided':
        raise ValueError('Use the card button for instant checkout.')
    q = app.quote(data.get('quotation'), app.current_products(c))
    tax, total = final_price(q, tax_bps())
    if expected != total:
        raise ValueError('The total changed. Review the updated amount before paying.')
    payload = {k:v for k,v in data.items() if k != 'expected_total'}
    # The same checkout key is stable across retries. Existing sessions are not
    # shared based on an email address or a public order reference.
    prior = run(c, 'SELECT reference FROM instant_pickups WHERE request_key=?', (key,)).fetchone()
    if prior:
        return prior[0]
    result = app.commercial_request(c, payload)
    if result['duplicate']:
        # A competing request can commit while this transaction waits.
        prior = run(c, 'SELECT reference FROM instant_pickups WHERE request_key=?', (key,)).fetchone()
        if prior:
            return prior[0]
        raise ValueError('This checkout key has already been used.')
    if result['quotation']['items'] != q['items'] or result['quotation']['subtotal'] != q['subtotal']:
        raise ValueError('Price changed. Review the final total before paying.')
    for item in sorted(q['items'], key=lambda line:line['id']):
        r = run(c, 'UPDATE sale_inventory SET quantity=quantity-? WHERE product_id=? AND quantity>=? RETURNING quantity',
                (item['qty'],item['id'],item['qty'])).fetchone()
        if r is None:
            raise ValueError('An item is no longer available for instant checkout. No payment was taken.')
    ref = 'ORD-' + secrets.token_urlsafe(12)
    snapshot = {'name':result['name'], 'email':result['email'],
                'quotation':{**result['quotation'], 'payment_preference':'card', 'instant_pickup':True}}
    run(c, "INSERT INTO commercial_orders VALUES (?,?,?,?,?,'confirmed',?,0)",
        (ref,result['reference'],now,json.dumps(snapshot),total,tax))
    run(c, "UPDATE commercial_requests SET status='closed' WHERE reference=?", (result['reference'],))
    run(c, "INSERT INTO instant_pickups VALUES (?,?,?,?,NULL,?,'reserved')",
        (ref,key,now,now+36*60,json.dumps(q['items'])))
    return ref


def release(c, app, ref):
    run = app.execute
    row = run(c, """UPDATE instant_pickups SET status='expired'
                    WHERE reference=? AND status='reserved' RETURNING items""", (ref,)).fetchone()
    if row is None:
        return
    for item in sorted(json.loads(row[0]), key=lambda line:line['id']):
        if run(c, 'UPDATE sale_inventory SET quantity=quantity+? WHERE product_id=? RETURNING quantity',
               (item['qty'],item['id'])).fetchone() is None:
            raise RuntimeError('Sale stock row missing')
    run(c, "UPDATE commercial_orders SET status='cancelled' WHERE reference=?", (ref,))


def lock_order(c, app, ref):
    return app.execute(c, 'SELECT reference FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if app.DB_URL else ''), (ref,)).fetchone()


def open_session(c, app, ref, now):
    run = app.execute
    if not app.DB_URL:
        run(c, 'BEGIN IMMEDIATE')
    if not lock_order(c, app, ref):
        raise ValueError('Order unavailable.')
    row = run(c, 'SELECT session_id,expires_at,status FROM instant_pickups WHERE reference=?',(ref,)).fetchone()
    if not row or row[2] != 'reserved':
        raise ValueError('This checkout is no longer pending. Check your receipt before trying again.')
    sid, expiry, _ = row
    source = run(c, 'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?',(ref,)).fetchone()
    order = app.order_details(c,source)
    if sid:
        status, url = stripe_live.resume(sid, ref, order['total'])
        if status == 'pending':
            return url
        app.settle_live_session(c, sid)
        return None
    if expiry - now < 31*60:
        release(c, app, ref)
        return None
    sid, url, amount = stripe_live.create(order, app.public_index_origin(),
        idempotency='tdot-instant-'+ref, instant_expiry=expiry)
    run(c, "INSERT INTO stripe_live_sessions VALUES (?,?,?,?,'pending',?)",(sid,ref,'guest-instant',amount,now))
    run(c, 'UPDATE instant_pickups SET session_id=? WHERE reference=?',(sid,ref))
    return url


def is_reserved(c, run, ref):
    return bool(run(c, "SELECT 1 FROM instant_pickups WHERE reference=? AND status='reserved'", (ref,)).fetchone())


def reconcile(app):
    # Reclaim abandoned inventory even if a webhook was missed. Never release
    # a linked reservation based on a local timer alone; ask Stripe.
    with app.db() as c:
        refs = app.execute(c,"SELECT reference FROM instant_pickups WHERE status='reserved' AND expires_at<? ORDER BY expires_at LIMIT 30",(int(time.time()),)).fetchall()
    for (ref,) in refs:
        try:
            with app.db() as c:
                if not app.DB_URL:
                    app.execute(c,'BEGIN IMMEDIATE')
                lock_order(c,app,ref)
                row = app.execute(c,"SELECT session_id FROM instant_pickups WHERE reference=? AND status='reserved'",(ref,)).fetchone()
                if row and row[0]:
                    app.settle_live_session(c,row[0])
                elif row:
                    release(c,app,ref)
        except Exception:
            print('Instant checkout reconciliation deferred; stock remains held.',flush=True)

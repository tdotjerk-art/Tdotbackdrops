"""Opt-in guest checkout for counted stock and approved made-to-order pickup purchases."""
import json
import os
import re
import secrets
import time

import stripe_live

ROYAL_WAVE = 'BP04'


def paused_products(c, run):
    # The owner can resume Royal Wave with its existing made-to-order control.
    row = run(c, 'SELECT enabled FROM made_to_order WHERE product_id=?', (ROYAL_WAVE,)).fetchone()
    return [] if row and row[0] == 1 else [ROYAL_WAVE]


def production_business_days(quantity):
    """Confirmed made-to-order estimate: 5 business days for one, 5–7 for two,
    then 2–3 business days per additional pair or partial pair."""
    if type(quantity) is not int or quantity < 1:
        raise ValueError('Invalid production quantity.')
    if quantity == 1:
        return 5, 5
    extra_pairs = (max(0, quantity - 2) + 1) // 2
    return 5 + 2 * extra_pairs, 7 + 3 * extra_pairs


def tax_bps():
    value = os.getenv('INSTANT_PICKUP_TAX_BPS', '')
    return int(value) if re.fullmatch(r'[0-9]{1,4}', value) and int(value) <= 3000 else None


def terms():
    name=os.getenv('CHECKOUT_BUSINESS_NAME','').strip()
    address=os.getenv('CHECKOUT_BUSINESS_ADDRESS','').strip()
    phone=os.getenv('CHECKOUT_BUSINESS_PHONE','').strip()
    policy=os.getenv('CHECKOUT_REFUND_POLICY','').strip()
    if not all((name,address,phone,policy)):
        return None
    return {'name':name,'address':address,'phone':phone,'refund_policy':policy,'email':'tdotbackdrops@gmail.com'}


def enabled():
    return os.getenv('INSTANT_PICKUP_ENABLED') == '1' and tax_bps() is not None and stripe_live.launch_enabled() and os.getenv('INSTANT_PICKUP_TERMS_CONFIRMED') == '1' and terms() is not None


def init(c, run):
    run(c, 'CREATE TABLE IF NOT EXISTS made_to_order (product_id TEXT PRIMARY KEY, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))')
    run(c, 'CREATE TABLE IF NOT EXISTS instant_session_attempts (reference TEXT PRIMARY KEY)')
    run(c, 'CREATE TABLE IF NOT EXISTS instant_notifications (reference TEXT PRIMARY KEY, customer_status TEXT NOT NULL, owner_status TEXT NOT NULL)')
    run(c, 'CREATE TABLE IF NOT EXISTS shared_stock (product_id TEXT PRIMARY KEY)')
    run(c, 'CREATE TABLE IF NOT EXISTS sale_inventory (product_id TEXT PRIMARY KEY, quantity INTEGER NOT NULL CHECK(quantity>=0))')
    run(c, """CREATE TABLE IF NOT EXISTS instant_pickups (
        reference TEXT PRIMARY KEY REFERENCES commercial_orders(reference),
        request_key TEXT UNIQUE NOT NULL, created_at BIGINT NOT NULL,
        expires_at BIGINT NOT NULL, session_id TEXT UNIQUE,
        items TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('reserved','paid','expired')))""")


def enable_owner_shared_inventory(c,run,product_ids,today):
    """One-time owner-confirmed count: a single unit may be rented OR sold.
    Don't overwrite contradictory stock or future rental commitments."""
    pending=set()
    for (raw,) in run(c,"SELECT items FROM instant_pickups WHERE status='reserved'").fetchall():
        pending.update(item["id"] for item in json.loads(raw))
    skipped=[]
    for pid in sorted(product_ids):
        run(c,'INSERT INTO rental_inventory VALUES (?,0) ON CONFLICT(product_id) DO NOTHING',(pid,))
        qty=run(c,'SELECT quantity FROM rental_inventory WHERE product_id=?',(pid,)).fetchone()[0]
        dedicated=run(c,'SELECT quantity FROM sale_inventory WHERE product_id=?',(pid,)).fetchone()
        peak=peak_rentals(c,run,pid,today)
        if pid in pending or (dedicated and dedicated[0]>0) or peak>1:
            skipped.append(pid);print('Shared stock conflict '+pid+': pending_sale='+str(pid in pending)+'; dedicated='+str(dedicated[0] if dedicated else 0)+'; future_peak='+str(peak)+'; existing_count='+str(qty),flush=True);continue
        run(c,'UPDATE rental_inventory SET quantity=1 WHERE product_id=?',(pid,))
        run(c,'INSERT INTO shared_stock(product_id) VALUES (?) ON CONFLICT(product_id) DO NOTHING',(pid,))
        run(c,'INSERT INTO made_to_order VALUES (?,1) ON CONFLICT(product_id) DO UPDATE SET enabled=1',(pid,))
    return skipped


def peak_rentals(c,run,pid,today):
    return int(run(c,"SELECT COALESCE(MAX(n),0) FROM (SELECT SUM(quantity) AS n FROM rental_allocations WHERE product_id=? AND event_date>=? GROUP BY event_date) AS booked",(pid,today)).fetchone()[0])


def sale_options_stock(c,run,today):
    stock=dict(run(c,'SELECT product_id,quantity FROM sale_inventory WHERE quantity>0').fetchall())
    for pid,qty in run(c,'SELECT r.product_id,r.quantity FROM rental_inventory r JOIN shared_stock s ON s.product_id=r.product_id').fetchall():
        free=max(0,int(qty)-peak_rentals(c,run,pid,today))
        if free:stock[pid]=stock.get(pid,0)+free
    return stock


def final_price(q, rate, allow_custom=False):
    if q['mode'] != 'sale' or q['fulfilment']['method'] != 'pickup':
        raise ValueError('Instant payment is only available for pickup purchases.')
    if not allow_custom and any(item['colour'] != '001' for item in q['items']):
        raise ValueError('Instant payment is only available for standard white stock.')
    if rate is None:
        raise ValueError('Final taxes are not configured.')
    tax = (q['subtotal'] * rate + 5000) // 10000
    total = q['subtotal'] + tax
    if not 50 <= total <= 99999999:
        raise ValueError('Total is outside the allowed card payment range.')
    return tax, total


def extended_rules():
    deposit=os.getenv('INSTANT_RENTAL_DEPOSIT_RULE','item')
    trips=os.getenv('INSTANT_RENTAL_DELIVERY_TRIPS','1')
    return {'rental':deposit in ('order','item','half'),'deposit_rule':deposit,'delivery':os.getenv('INSTANT_DELIVERY_ENABLED','1')=='1','rental_delivery_trips':int(trips) if trips in ('1','2') else None}

def damage_deposit(q,rule):
    if rule=='order':return 10000
    if rule=='item':return 10000*sum(i['qty'] for i in q['items'])
    if rule=='half':return max(10000,(q['subtotal']+1)//2)
    raise ValueError('Rental deposit not configured.')

def extended_price(q,rate,delivery):
    rules=extended_rules()
    mode=q['mode'];method=q['fulfilment']['method']
    if mode=='rental':
        if not rules['rental']:raise ValueError('Automatic rental payment is not enabled.')
        if any(i['colour']!='001' for i in q['items']):raise ValueError('Custom colour rentals require availability review.')
        deposit=damage_deposit(q,rules['deposit_rule'])
    else:deposit=0
    if method=='delivery':
        if not rules['delivery'] or type(delivery) is not int or delivery<0:raise ValueError('Delivery requires confirmation.')
        if mode=='rental' and not rules['rental_delivery_trips']:raise ValueError('Rental delivery rates require confirmation.')
        delivery*=rules['rental_delivery_trips'] if mode=='rental' else 1
    elif method=='pickup':delivery=0
    else:raise ValueError('Choose pickup or delivery.')
    tax=((q['subtotal']+delivery)*rate+5000)//10000
    total=q['subtotal']+delivery+tax+deposit
    if not 50<=total<=99999999:raise ValueError('Total outside card payment range.')
    return tax,total,delivery,deposit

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
    if any(item['id'] == ROYAL_WAVE for item in q['items']) and paused_products(c, run):
        raise ValueError('Royal Wave automatic payment is paused. Submit an order request instead.')
    mode=q['mode'];method=q['fulfilment']['method']
    extended=mode=='rental' or method=='delivery'
    if extended and not (extended_rules()['rental'] if mode=='rental' else extended_rules()['delivery']):
        raise ValueError('Instant payment is only available for pickup purchases.')
    if extended:
        if method=='delivery' and not data.get('delivery_address'):raise ValueError('Enter the full delivery street address and city.')
        if mode=='rental' and q['event_date']<=app.date.today().isoformat():raise ValueError('Same-day rental requires review.')
        fee=app.delivery_price(c,method,q['fulfilment']['postal_code'] or '',mode)['delivery_fee'] if method=='delivery' else 0
        tax,total,delivery,deposit=extended_price(q,tax_bps(),fee)
    else:
        tax,total=final_price(q,tax_bps(),allow_custom=True);delivery=deposit=0
    if expected != total:
        raise ValueError('The total changed. Review the updated amount before paying.')
    payload = {k:v for k,v in data.items() if k not in ('expected_total','expected_production_days')}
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
    if extended and method=='delivery':
        # Recheck the fee actually stored in the request; never charge a stale route price.
        if extended_price(q,tax_bps(),result['quotation']['fulfilment']['delivery_fee'])!=(tax,total,delivery,deposit):raise ValueError('Delivery fee changed; review checkout again.')
    holds=[]
    made=0
    ref='ORD-'+secrets.token_urlsafe(12)
    if mode=='rental':
        if result['quotation'].get('pickup_preference'):raise ValueError('Rental pickup is arranged for the event date after payment; clear pickup preferences.')
        items=sorted(q['items'],key=lambda line:line['id'])
        for item in items:
            if not run(c,'SELECT quantity FROM rental_inventory WHERE product_id=?'+(' FOR UPDATE' if app.DB_URL else ''),(item['id'],)).fetchone():raise ValueError('Rental stock not configured.')
        stock=app.available_inventory(c,q['event_date'])
        if any(stock.get(item['id'],0)<item['qty'] for item in items):raise ValueError('Insufficient rental stock for this date.')
        for item in items:run(c,'INSERT INTO rental_allocations VALUES (?,?,?,?)',(ref,item['id'],q['event_date'],item['qty']))

    for item in sorted(q['items'] if mode=='sale' else [], key=lambda line:line['id']):
        # Allow custom colours only when the product is approved for production.
        pid,qty=item['id'],item['qty']
        run(c,'INSERT INTO sale_inventory VALUES (?,0) ON CONFLICT(product_id) DO NOTHING',(pid,))
        stock=run(c,'SELECT quantity FROM sale_inventory WHERE product_id=?'+(' FOR UPDATE' if app.DB_URL else ''),(pid,)).fetchone()[0]
        available=min(stock,qty) if item['colour']=='001' else 0
        shared=0
        if item['colour']=='001' and available<qty and run(c,'SELECT product_id FROM shared_stock WHERE product_id=?',(pid,)).fetchone():
            # Rental bookings and shared sales serialize on this same inventory row.
            row=run(c,'SELECT quantity FROM rental_inventory WHERE product_id=?'+(' FOR UPDATE' if app.DB_URL else ''),(pid,)).fetchone()
            if row:
                shared=min(qty-available,max(0,row[0]-peak_rentals(c,run,pid,app.date.today().isoformat())))
        needed=qty-available-shared
        if needed:
            allowed=run(c,'SELECT enabled FROM made_to_order WHERE product_id=?',(pid,)).fetchone()
            if not allowed or allowed[0]!=1:
                raise ValueError('An item is no longer available for instant checkout. No payment was taken.')
            made+=needed
        if available:
            run(c,'UPDATE sale_inventory SET quantity=quantity-? WHERE product_id=?',(available,pid))
            holds.append({'id':pid,'qty':available})
        if shared:
            run(c,'UPDATE rental_inventory SET quantity=quantity-? WHERE product_id=?',(shared,pid))
            holds.append({'id':pid,'qty':shared,'shared':True})
    estimate=list(production_business_days(made)) if made else None
    if data.get('expected_production_days') != estimate:
        raise ValueError('Availability or production time changed; please review the checkout again.')
    if made and result['quotation'].get('pickup_preference'):
        raise ValueError('Made-to-order pickup is arranged after production. Clear your preferred pickup date and time.')

    snapshot = {'name':result['name'], 'email':result['email'],
                'quotation':{**result['quotation'], 'payment_preference':'card', 'instant_pickup':True,'damage_deposit':deposit,'production_business_days':estimate,'made_to_order_quantity':made,'terms':terms()}}
    run(c, "INSERT INTO commercial_orders VALUES (?,?,?,?,?,'confirmed',?,?)",
        (ref,result['reference'],now,json.dumps(snapshot),total,tax,delivery))
    run(c, "UPDATE commercial_requests SET status='closed' WHERE reference=?", (result['reference'],))
    run(c, "INSERT INTO instant_pickups VALUES (?,?,?,?,NULL,?,'reserved')",
        (ref,key,now,now+36*60,json.dumps(holds)))
    return ref


def release(c, app, ref):
    run = app.execute
    row = run(c, """UPDATE instant_pickups SET status='expired'
                    WHERE reference=? AND status='reserved' RETURNING items""", (ref,)).fetchone()
    if row is None:
        return
    for item in sorted(json.loads(row[0]), key=lambda line:line['id']):
        inventory_table='rental_inventory' if item.get('shared') is True else 'sale_inventory'
        if run(c, f'UPDATE {inventory_table} SET quantity=quantity+? WHERE product_id=? RETURNING quantity',
               (item['qty'],item['id'])).fetchone() is None:
            raise RuntimeError('Sale stock row missing')
    run(c,'DELETE FROM rental_allocations WHERE reference=?',(ref,))
    run(c, "UPDATE commercial_orders SET status='cancelled' WHERE reference=?", (ref,))


def lock_order(c, app, ref):
    return app.execute(c, 'SELECT reference FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if app.DB_URL else ''), (ref,)).fetchone()


def mark_session_attempt(c, app, ref, now):
    if not app.DB_URL:
        app.execute(c,'BEGIN IMMEDIATE')
    lock_order(c,app,ref)
    row=app.execute(c,'SELECT session_id,expires_at,status FROM instant_pickups WHERE reference=?',(ref,)).fetchone()
    if row and row[2]=='reserved' and row[0] is None and row[1]-now>=31*60:
        app.execute(c,'INSERT INTO instant_session_attempts VALUES (?) ON CONFLICT(reference) DO NOTHING',(ref,))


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
        if not run(c,'SELECT reference FROM instant_session_attempts WHERE reference=?',(ref,)).fetchone():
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
                elif row and not app.execute(c,'SELECT reference FROM instant_session_attempts WHERE reference=?',(ref,)).fetchone():
                    release(c,app,ref)
        except Exception:
            print('Instant checkout reconciliation deferred; stock remains held.',flush=True)


def deliver_paid_notices(app):
    from accounts import send_order_invoice, send_paid_order_notice
    with app.db() as c:
        rows=app.execute(c,"SELECT reference FROM instant_notifications WHERE customer_status='pending' OR owner_status='pending' LIMIT 30").fetchall()
    for (ref,) in rows:
        for col,send in [('customer_status',send_order_invoice),('owner_status',send_paid_order_notice)]:
            try:
                with app.db() as c:
                    claimed=app.execute(c,f"UPDATE instant_notifications SET {col}='sending' WHERE reference=? AND {col}='pending' RETURNING reference",(ref,)).fetchone()
                    if not claimed:continue
                    row=app.execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?',(ref,)).fetchone()
                    order=app.order_details(c,row)
                send(order)
                with app.db() as c:
                    app.execute(c,f"UPDATE instant_notifications SET {col}='sent' WHERE reference=?",(ref,))
            except Exception:
                with app.db() as c:
                    app.execute(c,f"UPDATE instant_notifications SET {col}='failed' WHERE reference=? AND {col}='sending'",(ref,))
                print('Paid order email requires review.',flush=True)


"""Test storefront: no payments, bookings or personal information."""
import json, os, sqlite3, secrets, time, re
import accounts
import stripe_sandbox
import stripe_live
import stripe_refunds
import instant_checkout
import custom_quote
import design_templates
import quote_history
import exact_designs
import photo_estimate
import supplier_verify
import business_ops
import storefront_extras
import sys
import visitor_analytics
from http.cookies import SimpleCookie
from threading import BoundedSemaphore
from pathlib import Path
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from contextlib import contextmanager
from collections import defaultdict
from threading import Lock
BASE=Path(__file__).resolve().parent
PRODUCTS=json.loads((BASE/'catalogue.json').read_text())
BY_ID={p['id']:p for p in PRODUCTS}
SELLABLE={pid:p for pid,p in BY_ID.items() if not pid.startswith("TB-")}
TRIO_IDS=('BP02-S','BP02-M','BP02-L')
TRIO_SALE=59999
FLUTED_IDS=('FP-S','FP-M','FP-L')
PACKAGE_RATES=((TRIO_IDS,TRIO_SALE,None),(FLUTED_IDS,74999,15000))
def trio_discount(mode, quantities, prices):
    savings=0
    for ids,sale,rental in PACKAGE_RATES:
        cap=sale if mode=='sale' else rental
        sets=min(quantities.get(pid,0) for pid in ids)
        if cap is not None and sets and all(pid in prices for pid in ids):
            savings+=sets*max(0,sum(prices[pid][mode] for pid in ids)-cap)
    return savings
COLOURS=[["001","Pure White","#FFFFFF"],["002","Matte Black","#232323"],["003","Ivory / Cream","#F3E9D8"],["004","Champagne Beige","#CEB69A"],["005","Blush Pink","#E5B8C2"],["006","Sage Green","#A5B398"],["007","Baby Blue","#B7D5EE"],["008","Navy Blue","#233B60"],["009","Royal Blue","#4169E1"],["010","Emerald Green","#176B50"],["011","Forest Green","#244D36"],["012","Olive Green","#80864C"],["013","Lavender","#C4B3DF"],["014","Lilac","#D8B9DF"],["015","Dusty Rose","#C08081"],["016","Burgundy","#782C43"],["017","Terracotta","#BE694F"],["018","Peach","#F5C2A3"],["019","Mustard","#D4A52E"],["020","Chocolate Brown","#684737"],["021","Taupe","#A49383"],["022","Light Grey","#D5D5D5"],["023","Charcoal","#45474B"],["024","Red","#B92D38"]]
COLOUR_BY_CODE={c[0]:c for c in COLOURS}
DB_URL=os.environ.get('DATABASE_URL','')
LOCAL=os.environ.get('LOCAL_TEST')=='1'
SQLITE_PATH=os.environ.get('SQLITE_PATH',str(BASE/'test.sqlite3'))
if not DB_URL and not LOCAL: raise RuntimeError('DATABASE_URL required (LOCAL_TEST=1 for local development only)')
@contextmanager
def db():
    if DB_URL:
        import psycopg
        conn=psycopg.connect(DB_URL,connect_timeout=5)
    else: conn=sqlite3.connect(SQLITE_PATH,timeout=5)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback(); raise
    finally: conn.close()
def execute(conn,sql,args=()):
    return conn.execute(sql.replace('?', '%s') if DB_URL else sql,args)
def init():
    with db() as c:
        visitor_analytics.init(c,execute)
        custom_quote.init(c,execute)
        execute(c,'CREATE TABLE IF NOT EXISTS stripe_live_sessions (session_id TEXT PRIMARY KEY, order_reference TEXT NOT NULL, customer_id TEXT NOT NULL, amount INTEGER NOT NULL, status TEXT NOT NULL, created_at BIGINT NOT NULL)')
        stripe_refunds.init(c,execute)
        execute(c,'CREATE TABLE IF NOT EXISTS stripe_sandbox_sessions (session_id TEXT PRIMARY KEY, order_reference TEXT NOT NULL, customer_id TEXT NOT NULL, amount INTEGER NOT NULL, status TEXT NOT NULL, created_at BIGINT NOT NULL)')
        execute(c,'CREATE TABLE IF NOT EXISTS test_quotes (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, mode TEXT NOT NULL, items TEXT NOT NULL, total INTEGER NOT NULL, event_date TEXT)')
        init_inventory(c)
        accounts.init_accounts(c,execute)
        quote_history.init(c,execute)
        exact_designs.init(c,execute)
        supplier_verify.init(c,execute)
        execute(c,'CREATE TABLE IF NOT EXISTS delivery_zones (prefix TEXT PRIMARY KEY, label TEXT NOT NULL, sale_fee INTEGER NOT NULL CHECK(sale_fee>=0), rental_fee INTEGER NOT NULL CHECK(rental_fee>=0), enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))')
        execute(c,"CREATE TABLE IF NOT EXISTS commercial_requests (reference TEXT PRIMARY KEY, request_key TEXT UNIQUE NOT NULL, created_at BIGINT NOT NULL, contact_name TEXT NOT NULL, email TEXT NOT NULL, quotation TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('new','contacted','closed')), notice_status TEXT NOT NULL DEFAULT 'pending')")
        execute(c,"CREATE TABLE IF NOT EXISTS commercial_orders (reference TEXT PRIMARY KEY, request_reference TEXT UNIQUE NOT NULL REFERENCES commercial_requests(reference), created_at BIGINT NOT NULL, snapshot TEXT NOT NULL, total BIGINT NOT NULL, status TEXT NOT NULL CHECK(status IN ('confirmed','completed','cancelled')), tax BIGINT NOT NULL, delivery BIGINT NOT NULL)")
        instant_checkout.init(c,execute)
        business_ops.init(c,execute)
        # New tables are initialized after verified order links below.
        # Every listed product is approved for made-to-order sales by the owner.
        # Keep any subsequent product-specific changes made in the dashboard.
        for pid in BY_ID:
            execute(c,'INSERT INTO made_to_order VALUES (?,1) ON CONFLICT(product_id) DO NOTHING',(pid,))
        execute(c,"CREATE TABLE IF NOT EXISTS manual_payments (reference TEXT PRIMARY KEY, order_reference TEXT NOT NULL REFERENCES commercial_orders(reference), created_at BIGINT NOT NULL, amount BIGINT NOT NULL CHECK(amount>0), method TEXT NOT NULL CHECK(method IN ('cash','etransfer','other')))")
        execute(c,"CREATE TABLE IF NOT EXISTS manual_refunds (reference TEXT PRIMARY KEY, order_reference TEXT NOT NULL REFERENCES commercial_orders(reference), created_at BIGINT NOT NULL, amount BIGINT NOT NULL CHECK(amount>0), method TEXT NOT NULL, reason TEXT NOT NULL)")
        execute(c,"CREATE TABLE IF NOT EXISTS order_notices (reference TEXT PRIMARY KEY, order_reference TEXT NOT NULL REFERENCES commercial_orders(reference), created_at BIGINT NOT NULL, status TEXT NOT NULL)")
        execute(c,'CREATE TABLE IF NOT EXISTS verified_order_links (order_reference TEXT PRIMARY KEY REFERENCES commercial_orders(reference), customer_id TEXT NOT NULL REFERENCES customers(id))')
        storefront_extras.init(c,execute)
        execute(c,'CREATE TABLE IF NOT EXISTS request_pickup (reference TEXT PRIMARY KEY REFERENCES commercial_requests(reference), preferred_date TEXT NOT NULL, preferred_window TEXT NOT NULL)')
        execute(c,'CREATE TABLE IF NOT EXISTS quote_fulfilment (reference TEXT PRIMARY KEY REFERENCES test_quotes(id), method TEXT NOT NULL, postal_code TEXT)')
        execute(c,'CREATE TABLE IF NOT EXISTS quote_delivery_estimates (reference TEXT PRIMARY KEY REFERENCES test_quotes(id), estimate TEXT NOT NULL)')
        execute(c,'CREATE TABLE IF NOT EXISTS pilot_quote_uses (quote_reference TEXT PRIMARY KEY REFERENCES test_quotes(id), reservation_reference TEXT NOT NULL REFERENCES rental_pilot(reference))')
        execute(c,'CREATE TABLE IF NOT EXISTS customer_quote_links (reference TEXT PRIMARY KEY REFERENCES test_quotes(id), customer_id TEXT NOT NULL REFERENCES customers(id))')
        execute(c,'CREATE TABLE IF NOT EXISTS customer_pilot_links (reference TEXT PRIMARY KEY REFERENCES rental_pilot(reference), customer_id TEXT NOT NULL REFERENCES customers(id))')
        execute(c,'CREATE TABLE IF NOT EXISTS pilot_cancel_requests (reference TEXT PRIMARY KEY REFERENCES rental_pilot(reference), created_at BIGINT NOT NULL)')
        execute(c,'CREATE TABLE IF NOT EXISTS product_prices (product_id TEXT PRIMARY KEY, sale INTEGER NOT NULL CHECK(sale > 0), rental INTEGER NOT NULL CHECK(rental > 0))')
        # Apply the approved sale-price update once, preserving existing rental overrides.
        execute(c,'CREATE TABLE IF NOT EXISTS catalogue_migrations (id TEXT PRIMARY KEY)')
        # Apply the owner's Royal Wave exception once; retain later dashboard changes.
        if execute(c,"INSERT INTO catalogue_migrations VALUES ('royal-wave-payment-pause-20261219') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            execute(c,'UPDATE made_to_order SET enabled=0 WHERE product_id=?',(instant_checkout.ROYAL_WAVE,))
        # Apply the owner's confirmed physical count only on the production server,
        # never on Render's LOCAL_TEST build or on subsequent restarts.
        if DB_URL and not LOCAL and execute(c,"INSERT INTO catalogue_migrations VALUES ('owner-shared-inventory-20261230') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            skipped=instant_checkout.enable_owner_shared_inventory(c,execute,SELLABLE,date.today().isoformat())
            print('Owner shared inventory configured: '+str(len(SELLABLE)-len(skipped))+'; conflicts: '+(','.join(skipped) or 'none'),flush=True)
        # Owner explicitly corrected previous stock counts to one each. Retry
        # only products that were not converted by the initial migration.
        if DB_URL and not LOCAL and execute(c,"INSERT INTO catalogue_migrations VALUES ('owner-stock-correction-20261230') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            missing=[pid for pid in SELLABLE if not execute(c,'SELECT product_id FROM shared_stock WHERE product_id=?',(pid,)).fetchone()]
            skipped=instant_checkout.enable_owner_shared_inventory(c,execute,missing,date.today().isoformat())
            print('Owner shared inventory correction: '+str(len(missing)-len(skipped))+'; conflicts: '+(','.join(skipped) or 'none'),flush=True)
        # The initial build ran one isolated stock fixture against this DB before
        # the connection was corrected. It inserted one CS-S without an order.
        # Remove only this known fixture, before automatic checkout can be enabled.
        if DB_URL and os.getenv('INSTANT_PICKUP_ENABLED')!='1' and execute(c,"INSERT INTO catalogue_migrations (id) VALUES ('discard-build-fixture-20261217') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            execute(c,"DELETE FROM sale_inventory WHERE product_id='CS-S' AND quantity=1 AND NOT EXISTS (SELECT 1 FROM instant_pickups)")

        if execute(c,"INSERT INTO catalogue_migrations (id) VALUES ('classic-arch-trio-price-20261216') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            for pid in TRIO_IDS:
                execute(c,'UPDATE product_prices SET sale=? WHERE product_id=?',(BY_ID[pid]['sale'],pid))
        # Apply the market-audit prices once; keep future owner edits intact.
        if execute(c,"INSERT INTO catalogue_migrations (id) VALUES ('market-audit-20261216') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            for pid in ('BP01-S','BP01-M','BP01-L','CS-S','CS-M','CS-L','PB01','CW01','CC01','WS01'):
                execute(c,'UPDATE product_prices SET sale=?, rental=? WHERE product_id=?',(BY_ID[pid]['sale'],BY_ID[pid]['rental'],pid))
        # Owner-approved Royal Wave rental rate; preserve sale and subsequent edits.
        if execute(c,"INSERT INTO catalogue_migrations (id) VALUES ('royal-wave-rental-price-20261230') ON CONFLICT(id) DO NOTHING RETURNING id").fetchone():
            execute(c,'UPDATE product_prices SET rental=? WHERE product_id=?',(BY_ID['BP04']['rental'],'BP04'))
def current_products(c):
    prices={pid:(sale,rental) for pid,sale,rental in execute(c,'SELECT product_id,sale,rental FROM product_prices').fetchall()}
    return [{**p,'sale':prices.get(p['id'],(p['sale'],p['rental']))[0],'rental':prices.get(p['id'],(p['sale'],p['rental']))[1]} for p in PRODUCTS if p['id'] in SELLABLE]
def update_prices(c,pid,sale,rental):
    if not isinstance(pid,str) or pid not in BY_ID or any(type(v) is not int or not 1<=v<=100000000 for v in (sale,rental)): raise ValueError('Invalid price')
    execute(c,'INSERT INTO product_prices(product_id,sale,rental) VALUES (?,?,?) ON CONFLICT(product_id) DO UPDATE SET sale=excluded.sale,rental=excluded.rental',(pid,sale,rental))
DELIVERY_RATE_BANDS=((10,4999),(20,7999),(30,10999))
def indicative_delivery_fee(km):
    if type(km) not in (int,float) or not 0<=km<=30:return None
    return next(fee for limit,fee in DELIVERY_RATE_BANDS if km<=limit)
def rental_deposit_estimate(subtotal):
    return {'reservation_deposit':(subtotal+1)//2,'refundable_damage_deposit_minimum':10000}
def fulfilment(data):
    method=data.get('fulfilment','undecided')
    if method not in ('pickup','delivery','undecided'):raise ValueError('Invalid pickup or delivery option')
    postal=data.get('postal_code','')
    if not isinstance(postal,str):raise ValueError('Invalid postal code')
    postal=postal.upper().replace(' ','')
    if method=='delivery':
        if not re.fullmatch(r'[ABCEGHJ-NPRSTVXY][0-9][ABCEGHJ-NPRSTV-Z][0-9][ABCEGHJ-NPRSTV-Z][0-9]',postal):raise ValueError('Valid Canadian postal code required for delivery')
        postal=postal[:3]+' '+postal[3:]
    else:postal=None
    return {'method':method,'postal_code':postal,'delivery_fee':None if method!='pickup' else 0}

def quote(data,price_products=None):
    price_map=SELLABLE if price_products is None else {p['id']:p for p in price_products}
    if not isinstance(data,dict) or set(data)-{'mode','items','event_date','fulfilment','postal_code'}: raise ValueError('Invalid request')
    mode=data.get('mode'); items=data.get('items'); day=data.get('event_date')
    if mode not in ('sale','rental') or not isinstance(items,list) or not 1<=len(items)<=len(price_map): raise ValueError('Invalid mode or cart')
    if mode=='rental':
        if not isinstance(day,str) or len(day)!=10 or date.fromisoformat(day)<date.today(): raise ValueError('Choose a future event date')
    else: day=None
    clean=[]; total=0; seen=set()
    for item in items:
        if not isinstance(item,dict) or set(item) not in ({'id','qty'},{'id','qty','colour'}): raise ValueError('Invalid item')
        pid=item['id']; q=item['qty']
        if not isinstance(pid,str) or pid not in SELLABLE or pid not in price_map or pid in seen or type(q) is not int or not 1<=q<=(20 if mode=='rental' else 99999999): raise ValueError('Invalid product or quantity')
        seen.add(pid); p=price_map[pid]; code=item.get('colour','001')
        if not isinstance(code,str) or code not in COLOUR_BY_CODE or (mode=='rental' and code not in ('001','002','003','004','005','006')): raise ValueError('Invalid colour')
        unit=p[mode]+((1999 if mode=='rental' else 5999) if code != '001' else 0); total+=unit*q
        clean.append({'id':pid,'qty':q,'unit':unit,'name':p['name'],'colour':code,'colour_name':COLOUR_BY_CODE[code][1],'colour_hex':COLOUR_BY_CODE[code][2]})
    total-=trio_discount(mode,{i['id']:i['qty'] for i in clean},price_map)
    return {'mode':mode,'items':clean,'subtotal':total,'event_date':day,'currency':'CAD','test_only':True,'payments_enabled':False,'fulfilment':fulfilment(data),'rental_deposits':rental_deposit_estimate(total) if mode=='rental' else None}

def init_inventory(c):
    execute(c,'CREATE TABLE IF NOT EXISTS rental_inventory (product_id TEXT PRIMARY KEY, quantity INTEGER NOT NULL CHECK(quantity >= 0))')
    execute(c,'CREATE TABLE IF NOT EXISTS rental_allocations (reference TEXT NOT NULL, product_id TEXT NOT NULL, event_date TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity > 0), PRIMARY KEY(reference,product_id))')
    execute(c,'CREATE INDEX IF NOT EXISTS rental_allocations_day ON rental_allocations(product_id,event_date)')
    execute(c,"CREATE TABLE IF NOT EXISTS rental_pilot (reference TEXT PRIMARY KEY, event_date TEXT NOT NULL, items TEXT NOT NULL, subtotal BIGINT NOT NULL, status TEXT NOT NULL CHECK(status IN ('active','cancelled')), created_at BIGINT NOT NULL)")
def available_inventory(c,day):
    rows=execute(c,'SELECT i.product_id,i.quantity-COALESCE(SUM(a.quantity),0) FROM rental_inventory i LEFT JOIN rental_allocations a ON a.product_id=i.product_id AND a.event_date=? GROUP BY i.product_id,i.quantity',(day,)).fetchall()
    return {pid:max(0,int(qty)) for pid,qty in rows}
def monthly_availability(c,month):
    first=date.fromisoformat(month+'-01')
    if first.strftime('%Y-%m')!=month or first<date.today().replace(day=1) or first>date.today()+timedelta(days=730):raise ValueError('Choose a month within the next two years')
    next_month=(first.replace(day=28)+timedelta(days=4)).replace(day=1)
    stock=dict(execute(c,'SELECT product_id,quantity FROM rental_inventory').fetchall())
    rows=execute(c,'SELECT event_date,product_id,SUM(quantity) FROM rental_allocations WHERE event_date>=? AND event_date<? GROUP BY event_date,product_id',(first.isoformat(),next_month.isoformat())).fetchall()
    used={(day,pid):qty for day,pid,qty in rows}
    return {day.isoformat():{pid:max(0,qty-used.get((day.isoformat(),pid),0)) for pid,qty in stock.items()} for day in (first+timedelta(days=n) for n in range((next_month-first).days)) if day>=date.today()}

def allocate_rental(c,data):
    # Internal transaction only; never exposed to anonymous visitors.
    result=quote(data)
    if result['mode']!='rental': raise ValueError('Rental required')
    items=sorted(result['items'],key=lambda item:item['id'])
    if not DB_URL: execute(c,'BEGIN IMMEDIATE')
    for item in items:
        sql='SELECT quantity FROM rental_inventory WHERE product_id=?'+(' FOR UPDATE' if DB_URL else '')
        if execute(c,sql,(item['id'],)).fetchone() is None: raise ValueError('Stock not configured')
    available=available_inventory(c,result['event_date'])
    if any(available.get(item['id'],0)<item['qty'] for item in items): raise ValueError('Insufficient available stock')
    ref=secrets.token_urlsafe(18)
    for item in items:
        execute(c,'INSERT INTO rental_allocations VALUES (?,?,?,?)',(ref,item['id'],result['event_date'],item['qty']))
    return ref


def pilot_reserve(c,data,transaction_started=False):
    # Private test records; never consume public inventory.
    if not DB_URL and not transaction_started: execute(c,'BEGIN IMMEDIATE')
    result=quote(data,current_products(c))
    if result['mode']!='rental': raise ValueError('Rental required')
    items=sorted(result['items'],key=lambda item:item['id'])
    for item in items:
        sql='SELECT quantity FROM rental_inventory WHERE product_id=?'+(' FOR UPDATE' if DB_URL else '')
        if execute(c,sql,(item['id'],)).fetchone() is None: raise ValueError('Stock not configured')
    available=available_inventory(c,result['event_date'])
    rows=execute(c,"SELECT items FROM rental_pilot WHERE event_date=? AND status='active'",(result['event_date'],)).fetchall()
    for row in rows:
        for item in json.loads(row[0]):
            available[item['id']]=available.get(item['id'],0)-item['qty']
    if any(available.get(item['id'],0)<item['qty'] for item in items): raise ValueError('Insufficient test availability')
    ref='TEST-'+secrets.token_urlsafe(12)
    execute(c,'INSERT INTO rental_pilot VALUES (?,?,?,?,?,?)',(ref,result['event_date'],json.dumps(items),result['subtotal'],'active',int(time.time())))
    return {**result,'reference':ref,'status':'active','test_only':True}
def pilot_cancel(c,ref):
    if not isinstance(ref,str) or not ref.startswith('TEST-') or len(ref)>64: raise ValueError('Invalid test reference')
    row=execute(c,"UPDATE rental_pilot SET status='cancelled' WHERE reference=? AND status='active' RETURNING reference",(ref,)).fetchone()
    if not row: raise ValueError('Active test reservation not found')
    r=execute(c,'SELECT reference,event_date,items,subtotal,status FROM rental_pilot WHERE reference=?',(ref,)).fetchone()
    return {'reference':r[0],'event_date':r[1],'items':json.loads(r[2]),'subtotal':r[3],'status':r[4],'test_only':True}
def pilot_list(c):
    rows=execute(c,'SELECT reference,event_date,items,subtotal,status FROM rental_pilot ORDER BY created_at DESC LIMIT 100').fetchall()
    return [{'reference':r[0],'event_date':r[1],'items':json.loads(r[2]),'subtotal':r[3],'status':r[4]} for r in rows]

def reserve_saved_quote(c,uid,ref):
    if not isinstance(ref,str) or not 1<=len(ref)<=64:raise ValueError('Invalid reference')
    if not DB_URL:execute(c,'BEGIN IMMEDIATE')
    row=execute(c,'SELECT q.mode,q.items,q.event_date,q.total FROM test_quotes q JOIN customer_quote_links l ON l.reference=q.id WHERE q.id=? AND l.customer_id=?'+(' FOR UPDATE OF q' if DB_URL else ''),(ref,uid)).fetchone()
    if not row or row[0]!='rental':raise ValueError('Rental quotation required')
    if execute(c,'SELECT reservation_reference FROM pilot_quote_uses WHERE quote_reference=?',(ref,)).fetchone():raise ValueError('This quotation has already been used; create a new estimate')
    data={'mode':'rental','event_date':row[2],'items':[{'id':i['id'],'qty':i['qty'],'colour':i['colour']} for i in json.loads(row[1])]}
    current=quote(data,current_products(c))
    if current['subtotal']!=row[3]:raise ValueError('Price changed; create a new estimate before reserving')
    result=pilot_reserve(c,data,transaction_started=True)
    if result['subtotal']!=row[3]:raise ValueError('Price changed; create a new estimate before reserving')
    execute(c,'INSERT INTO customer_pilot_links VALUES (?,?)',(result['reference'],uid))
    execute(c,'INSERT INTO pilot_quote_uses VALUES (?,?)',(ref,result['reference']))
    return result

def customer_history(c,uid):
    quotes=execute(c,'SELECT q.id,q.mode,q.items,q.total,q.event_date,u.reservation_reference,f.method,f.postal_code,d.estimate FROM test_quotes q JOIN customer_quote_links l ON q.id=l.reference LEFT JOIN pilot_quote_uses u ON u.quote_reference=q.id LEFT JOIN quote_fulfilment f ON f.reference=q.id LEFT JOIN quote_delivery_estimates d ON d.reference=q.id WHERE l.customer_id=? ORDER BY q.created_at DESC LIMIT 100',(uid,)).fetchall()
    reservations=execute(c,'SELECT p.reference,p.event_date,p.items,p.subtotal,p.status,CASE WHEN x.reference IS NULL THEN 0 ELSE 1 END FROM rental_pilot p JOIN customer_pilot_links l ON p.reference=l.reference LEFT JOIN pilot_cancel_requests x ON p.reference=x.reference WHERE l.customer_id=? ORDER BY p.created_at DESC LIMIT 100',(uid,)).fetchall()
    return {'quotes':[{'reference':r[0],'mode':r[1],'items':json.loads(r[2]),'subtotal':r[3],'event_date':r[4],'reservation_reference':r[5],'fulfilment':json.loads(r[8]) if r[8] else {'method':r[6] or 'undecided','postal_code':r[7]}} for r in quotes],'reservations':[{'reference':r[0],'event_date':r[1],'items':json.loads(r[2]),'subtotal':r[3],'status':r[4],'cancellation_requested':bool(r[5])} for r in reservations],'test_only':True}
def request_pilot_cancellation(c,uid,ref):
    if not isinstance(ref,str) or len(ref)>64:raise ValueError('Invalid reference')
    row=execute(c,"SELECT p.reference FROM rental_pilot p JOIN customer_pilot_links l ON p.reference=l.reference WHERE p.reference=? AND l.customer_id=? AND p.status='active'",(ref,uid)).fetchone()
    if not row:raise ValueError('Active reservation not found')
    execute(c,'INSERT INTO pilot_cancel_requests VALUES (?,?) ON CONFLICT(reference) DO NOTHING',(ref,int(time.time())))
def save_delivery_zone(c,data):
    if not isinstance(data,dict) or set(data)!={'prefix','label','sale_fee','rental_fee','enabled'}:raise ValueError('Invalid zone')
    prefix=data['prefix'];label=data['label']
    if not isinstance(prefix,str) or not re.fullmatch(r'[ABCEGHJ-NPRSTVXY][0-9][ABCEGHJ-NPRSTV-Z]',prefix):raise ValueError('Enter a three-character Canadian postal prefix')
    if not isinstance(label,str) or not 1<=len(label.strip())<=80:raise ValueError('Enter a zone name')
    if any(type(data[k]) is not int or not 0<=data[k]<=100000 for k in ('sale_fee','rental_fee')) or type(data['enabled']) is not bool:raise ValueError('Invalid fee')
    execute(c,'INSERT INTO delivery_zones VALUES (?,?,?,?,?) ON CONFLICT(prefix) DO UPDATE SET label=excluded.label,sale_fee=excluded.sale_fee,rental_fee=excluded.rental_fee,enabled=excluded.enabled',(prefix,label.strip(),data['sale_fee'],data['rental_fee'],int(data['enabled'])))
def list_delivery_zones(c):
    return [{'prefix':r[0],'label':r[1],'sale_fee':r[2],'rental_fee':r[3],'enabled':bool(r[4])} for r in execute(c,'SELECT prefix,label,sale_fee,rental_fee,enabled FROM delivery_zones ORDER BY prefix').fetchall()]
def private_route_estimate(postal,diagnostics=False):
    stage='configuration'
    def fail():
        if diagnostics:print('Delivery routing self-check: '+stage+' unavailable',flush=True)
        return None
    origin=os.environ.get('DELIVERY_DISPATCH_ADDRESS','')
    key=os.environ.get('GEOAPIFY_API_KEY','')
    if not origin or not key:return fail()
    from urllib.request import urlopen
    from urllib.parse import urlencode
    def call(endpoint,params):
        with urlopen('https://api.geoapify.com/v1/'+endpoint+'?'+urlencode({**params,'apiKey':key}),timeout=4) as response:
            return json.load(response)
    def geocode(text,postcode=False):
        params={'text':text,'filter':'countrycode:ca','limit':5}
        if postcode:params['type']='postcode'
        features=call('geocode/search',params).get('features',[])
        for feature in features:
            p=feature.get('properties',{})
            province=str(p.get('state_code','')).upper()
            state=str(p.get('state','')).casefold()
            if p.get('country_code')!='ca' or not (province=='ON' or state=='ontario'):continue
            if postcode:
                if str(p.get('postcode','')).replace(' ','').upper()!=text.replace(' ','').upper():continue
            else:
                # Accept exact house/street matches even when the provider classifies them as amenities or addresses.
                if str(p.get('housenumber','')).strip()!=origin.split()[0]:continue
                def street_normalize(s):
                    return re.sub(r'[^a-z0-9]','',s.casefold().replace('boulevard','blvd'))
                street=origin.split(',')[0].split(' ',1)[1]
                if street_normalize(str(p.get('street','')))!=street_normalize(street):continue
            lat,lon=p.get('lat'),p.get('lon')
            if type(lat) not in (float,int) or type(lon) not in (float,int) or not (43<=lat<=45 and -81<=lon<=-78):continue
            return str(lat)+','+str(lon)
        raise ValueError('No sufficiently precise address match')
    try:
        stage='dispatch geocoding'
        start=geocode(origin)
        stage='destination geocoding'
        end=geocode(postal,True)
        stage='driving route'
        p=call('routing',{'waypoints':start+'|'+end,'mode':'drive','units':'metric'})['features'][0]['properties']
        meters,seconds=p['distance'],p['time']
        if type(meters) not in (float,int) or type(seconds) not in (float,int) or not 0<=meters<=500000 or not 0<=seconds<=86400:return fail()
        # Do not expose coordinates, route geometry or provider errors. Round public estimates to reduce origin inference.
        return {'distance_km':round(meters/1000),'estimated_minutes':max(5,5*round(seconds/300)),'delivery_fee':indicative_delivery_fee(meters/1000),'zone':'Estimated driving distance','distance_basis':'postal_code_approximate'}
    except Exception as exc:
        if diagnostics:print('Delivery routing diagnostic: '+type(exc).__name__+((' HTTP '+str(exc.code)) if hasattr(exc,'code') and isinstance(exc.code,int) else ''),flush=True)
        return fail()

def delivery_price(c,method,postal,mode):
    if mode not in ('sale','rental'):raise ValueError('Invalid mode')
    f=fulfilment({'fulfilment':method,'postal_code':postal})
    if method=='delivery':
        route=private_route_estimate(f['postal_code'])
        if route:return {**f,**route}
        row=execute(c,'SELECT label,sale_fee,rental_fee FROM delivery_zones WHERE prefix=? AND enabled=1',(f['postal_code'][:3],)).fetchone()
        if row:f.update({'zone':row[0],'delivery_fee':row[1] if mode=='sale' else row[2]})
    return f
def pickup_preference(data,method):
    day=data.get('pickup_date','');window=data.get('pickup_window','')
    if not isinstance(day,str) or not isinstance(window,str):raise ValueError('Invalid pickup preference')
    if not day and not window:return None
    if method!='pickup' or len(day)!=10 or date.fromisoformat(day)<date.today() or window not in ('morning','afternoon','evening'):raise ValueError('Invalid pickup preference')
    return {'date':day,'window':window}
def commercial_request(c,data):
    if not isinstance(data,dict) or set(data)-{'name','email','consent','request_key','quotation','pickup_date','pickup_window','payment_preference','delivery_address'} or not {'name','email','consent','request_key','quotation'}<=set(data):raise ValueError('Invalid request')
    name=data['name'];key=data['request_key']
    if not isinstance(name,str) or not 1<=len(name.strip())<=100 or any(ord(ch)<32 for ch in name):raise ValueError('Enter your name')
    if data['consent'] is not True:raise ValueError('Consent required')
    if not isinstance(key,str) or not re.fullmatch(r'[a-zA-Z0-9-]{20,80}',key):raise ValueError('Invalid request key')
    email=accounts.normalize_email(data['email'])
    q=quote(data['quotation'],current_products(c))
    f=q['fulfilment'];q['fulfilment']=delivery_price(c,f['method'],f['postal_code'] or '',q['mode'])
    if f['method']=='delivery' and 'delivery_address' in data:
        address=data['delivery_address']
        if not isinstance(address,str) or not 8<=len(address.strip())<=220 or any(ord(ch)<32 for ch in address):raise ValueError('Enter the full delivery street address and city.')
        q['fulfilment']['address']=address.strip()
    pickup=pickup_preference(data,f['method'])
    if pickup and q['mode']=='rental' and pickup['date']>q['event_date']:raise ValueError('Pickup cannot follow event date')
    q['pickup_preference']=pickup
    preference=data.get('payment_preference','undecided')
    if preference not in ('cash','etransfer','undecided') and not (preference=='card' and storefront_card_available()):raise ValueError('Payment preference not available')
    q['payment_preference']=preference
    ref='REQ-'+secrets.token_urlsafe(15)
    row=execute(c,"INSERT INTO commercial_requests(reference,request_key,created_at,contact_name,email,quotation,status) VALUES (?,?,?,?,?,?,'new') ON CONFLICT(request_key) DO NOTHING RETURNING reference",(ref,key,int(time.time()),name.strip(),email,json.dumps(q))).fetchone()
    if not row:
        # Never reveal stored contact data or quotations on a duplicate token.
        return {'duplicate':True,'status':'already_received'}
    if pickup:execute(c,'INSERT INTO request_pickup VALUES (?,?,?)',(ref,pickup['date'],pickup['window']))
    return {'reference':ref,'name':name.strip(),'email':email,'quotation':q,'status':'new','duplicate':False}
def commercial_list(c):
    rows=execute(c,'SELECT reference,created_at,contact_name,email,quotation,status,notice_status FROM commercial_requests ORDER BY created_at DESC LIMIT 100').fetchall()
    return [{'reference':r[0],'created_at':r[1],'name':r[2],'email':r[3],'quotation':json.loads(r[4]),'status':r[5],'notice_status':r[6]} for r in rows]
def confirm_commercial_order(c,data):
    if not isinstance(data,dict) or set(data)!={'reference','delivery','tax','agreed'} or data['agreed'] is not True:raise ValueError('Confirm agreed terms first')
    ref=data['reference'];delivery=data['delivery'];tax=data['tax']
    if not isinstance(ref,str) or any(type(v) is not int or not 0<=v<=100000000 for v in (delivery,tax)):raise ValueError('Invalid amounts')
    if not DB_URL:execute(c,'BEGIN IMMEDIATE')
    row=execute(c,'SELECT contact_name,email,quotation,status FROM commercial_requests WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
    if not row or row[3]=='closed':raise ValueError('Open inquiry required')
    if execute(c,'SELECT reference FROM commercial_orders WHERE request_reference=?',(ref,)).fetchone():raise ValueError('Order already exists')
    q=json.loads(row[2]);order='ORD-'+secrets.token_urlsafe(12)
    if q['fulfilment']['method']=='pickup' and delivery:raise ValueError('Pickup delivery fee must be zero')
    if q['mode']=='rental':
        if date.fromisoformat(q['event_date'])<date.today():raise ValueError('Event date has passed')
        items=sorted(q['items'],key=lambda i:i['id'])
        for i in items:
            if not execute(c,'SELECT quantity FROM rental_inventory WHERE product_id=?'+(' FOR UPDATE' if DB_URL else ''),(i['id'],)).fetchone():raise ValueError('Stock not configured')
        stock=available_inventory(c,q['event_date'])
        if any(stock.get(i['id'],0)<i['qty'] for i in items):raise ValueError('Insufficient available stock')
        for i in items:execute(c,'INSERT INTO rental_allocations VALUES (?,?,?,?)',(order,i['id'],q['event_date'],i['qty']))
    snap={'name':row[0],'email':row[1],'quotation':q}
    total=q['subtotal']+delivery+tax
    execute(c,"INSERT INTO commercial_orders VALUES (?,?,?,?,?,'confirmed',?,?)",(order,ref,int(time.time()),json.dumps(snap),total,tax,delivery))
    execute(c,"UPDATE commercial_requests SET status='closed' WHERE reference=?",(ref,))
    return order
def prepare_order_notice(c,ref):
    if instant_checkout.is_reserved(c,execute,ref):raise ValueError('Wait for verified card payment before sending an invoice')
    row=execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
    if not row:raise ValueError('Order not found')
    latest=execute(c,'SELECT MAX(created_at) FROM order_notices WHERE order_reference=?',(ref,)).fetchone()[0]
    if latest and time.time()-latest<60:raise ValueError('Wait one minute before resending')
    order=order_details(c,row)
    notice=secrets.token_urlsafe(18)
    execute(c,"INSERT INTO order_notices VALUES (?,?,?,'pending')",(notice,ref,int(time.time())))
    return notice,order
def deliver_order_notice(notice,order):
    status='failed'
    try:accounts.send_order_invoice(order);status='accepted'
    except Exception:pass
    try:
        with db() as c:execute(c,'UPDATE order_notices SET status=? WHERE reference=?',(status,notice))
    except Exception:return 'unknown'
    return status
def link_confirmed_card_orders(c,uid):
    # Only a verified mailbox owner can claim a personally confirmed card order.
    user=execute(c,'SELECT customers.email FROM customers JOIN customer_verified ON customers.id=customer_verified.customer_id WHERE customers.id=?',(uid,)).fetchone()
    if not user:return
    rows=execute(c,"SELECT o.reference,o.snapshot FROM commercial_orders o JOIN commercial_requests r ON r.reference=o.request_reference LEFT JOIN verified_order_links l ON l.order_reference=o.reference WHERE r.email=? AND o.status='confirmed' AND l.order_reference IS NULL AND NOT EXISTS (SELECT 1 FROM instant_pickups i WHERE i.reference=o.reference AND i.status<>'paid')",(user[0],)).fetchall()
    for ref,snapshot in rows:
        order=json.loads(snapshot)
        if order.get('email')==user[0] and order.get('quotation',{}).get('payment_preference')=='card':
            execute(c,'INSERT INTO verified_order_links VALUES (?,?) ON CONFLICT(order_reference) DO NOTHING',(ref,uid))
def customer_order_rows(c,uid,ref=None):
    sql='SELECT o.reference,o.request_reference,o.created_at,o.snapshot,o.total,o.status,o.tax,o.delivery FROM commercial_orders o JOIN verified_order_links l ON l.order_reference=o.reference WHERE l.customer_id=?'
    return execute(c,sql+(' AND o.reference=?' if ref else ' ORDER BY o.created_at DESC LIMIT 100'),(uid,ref) if ref else (uid,)).fetchall()
def commercial_orders(c):
    rows=execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE NOT EXISTS (SELECT 1 FROM instant_pickups i WHERE i.reference=commercial_orders.reference AND i.status<>\'paid\') ORDER BY created_at DESC LIMIT 100').fetchall()
    return [order_details(c,r) for r in rows]
def order_details(c,r):
    payments=execute(c,'SELECT reference,created_at,amount,method FROM manual_payments WHERE order_reference=? ORDER BY created_at',(r[0],)).fetchall()
    refunds=execute(c,'SELECT reference,created_at,amount,method,reason FROM manual_refunds WHERE order_reference=? ORDER BY created_at',(r[0],)).fetchall()
    refunded=sum(p[2] for p in refunds)
    received=sum(p[2] for p in payments)
    card_refunded=sum(p[2] for p in refunds if p[3]=='stripe')
    card_payment=bool(execute(c,"SELECT 1 FROM stripe_live_sessions WHERE order_reference=? AND status='paid' LIMIT 1",(r[0],)).fetchone())
    card_refund_pending=execute(c,"SELECT COALESCE(SUM(r.amount),0) FROM stripe_refund_records r JOIN stripe_live_sessions s ON s.session_id=r.session_id WHERE s.order_reference=? AND r.state IN ('pending','requires_action')",(r[0],)).fetchone()[0]
    paid=received-refunded
    notice=execute(c,'SELECT status FROM order_notices WHERE order_reference=? ORDER BY created_at DESC,reference DESC LIMIT 1',(r[0],)).fetchone()
    return {'reference':r[0],'request_reference':r[1],'created_at':r[2],**json.loads(r[3]),'total':r[4],'status':r[5],'tax':r[6],'delivery':r[7],'production':business_ops.progress(c,execute,r[0]),'notice_status':notice[0] if notice else 'not_sent','paid':paid,'received':received,'refunded':refunded,'card_refunded':card_refunded,'card_refund_pending':card_refund_pending,'has_card_payment':card_payment,'balance':0 if r[5]=='cancelled' else max(0,r[4]-paid-card_refunded),'refunds':[{'reference':p[0],'created_at':p[1],'amount':p[2],'method':p[3],'reason':p[4]} for p in refunds],'payments':[{'reference':p[0],'created_at':p[1],'amount':p[2],'method':p[3]} for p in payments]}
def stripe_pending(c,ref):
    return instant_checkout.is_reserved(c,execute,ref) or bool(execute(c,"SELECT session_id FROM stripe_live_sessions WHERE order_reference=? AND status='pending'",(ref,)).fetchone())
def settle_live_session(c,sid):
    row=execute(c,'SELECT order_reference,amount,status FROM stripe_live_sessions WHERE session_id=?',(sid,)).fetchone()
    if not row:return 'unknown'
    ref,amount,old=row
    execute(c,'SELECT reference FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
    row=execute(c,'SELECT order_reference,amount,status FROM stripe_live_sessions WHERE session_id=?',(sid,)).fetchone()
    if row[2]=='paid':return 'paid'
    status=stripe_live.verify(sid,ref,amount)
    if status=='paid':
        import hashlib
        key='stripe-'+hashlib.sha256(sid.encode()).hexdigest()
        execute(c,"INSERT INTO manual_payments VALUES (?,?,?,?,'other') ON CONFLICT(reference) DO NOTHING",(key,ref,int(time.time()),amount))
    if status=='paid':
        changed=execute(c,"UPDATE instant_pickups SET status='paid' WHERE reference=? AND status='reserved' RETURNING reference",(ref,)).fetchone()
        if changed:execute(c,"INSERT INTO instant_notifications VALUES (?,'pending','pending') ON CONFLICT(reference) DO NOTHING",(ref,))
    elif status=='expired':
        instant_checkout.release(c,sys.modules[__name__],ref)
    execute(c,'UPDATE stripe_live_sessions SET status=? WHERE session_id=?',(status,sid))
    return status
def record_manual_payment(c,data):
    if not isinstance(data,dict) or set(data)!={'reference','amount','method','payment_key'}:raise ValueError('Invalid payment')
    ref=data['reference'];amount=data['amount'];method=data['method'];key=data['payment_key']
    if not isinstance(ref,str) or type(amount) is not int or amount<=0 or method not in ('cash','etransfer','other') or not isinstance(key,str) or not re.fullmatch(r'[a-zA-Z0-9-]{20,80}',key):raise ValueError('Invalid payment')
    if not DB_URL:execute(c,'BEGIN IMMEDIATE')
    row=execute(c,'SELECT total,status FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
    if not row or row[1]=='cancelled':raise ValueError('Active order required')
    if stripe_pending(c,ref):raise ValueError('Resolve pending card checkout first')
    prior=execute(c,'SELECT order_reference,amount,method FROM manual_payments WHERE reference=?',(key,)).fetchone()
    if prior:
        if tuple(prior)!=(ref,amount,method):raise ValueError('Payment key conflict')
        return
    paid=execute(c,'SELECT COALESCE(SUM(amount),0) FROM manual_payments WHERE order_reference=?',(ref,)).fetchone()[0]
    paid-=execute(c,"SELECT COALESCE(SUM(amount),0) FROM manual_refunds WHERE order_reference=? AND method<>'stripe'",(ref,)).fetchone()[0]
    if paid+amount>row[0]:raise ValueError('Payment exceeds balance')
    execute(c,'INSERT INTO manual_payments VALUES (?,?,?,?,?)',(key,ref,int(time.time()),amount,method))
def record_manual_refund(c,data):
    if not isinstance(data,dict) or set(data)!={'reference','amount','method','reason','refund_key'}:raise ValueError('Invalid refund')
    ref,amount,method,reason,key=(data[k] for k in ('reference','amount','method','reason','refund_key'))
    if not isinstance(ref,str) or type(amount) is not int or amount<=0 or method not in ('cash','etransfer','other') or not isinstance(reason,str) or not 1<=len(reason.strip())<=250 or not isinstance(key,str) or not re.fullmatch(r'[a-zA-Z0-9-]{20,80}',key):raise ValueError('Invalid refund')
    if not DB_URL:execute(c,'BEGIN IMMEDIATE')
    row=execute(c,'SELECT status FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
    if not row or row[0]!='confirmed':raise ValueError('Confirmed order required')
    if execute(c,"SELECT 1 FROM stripe_live_sessions WHERE order_reference=? AND status='paid'",(ref,)).fetchone():
        raise ValueError('Issue card refunds in Stripe, then choose Refresh Stripe refunds on this order')
    if stripe_pending(c,ref):raise ValueError('Resolve pending card checkout first')
    prior=execute(c,'SELECT order_reference,amount,method,reason FROM manual_refunds WHERE reference=?',(key,)).fetchone()
    if prior:
        if tuple(prior)!=(ref,amount,method,reason.strip()):raise ValueError('Refund key conflict')
        return
    received=execute(c,'SELECT COALESCE(SUM(amount),0) FROM manual_payments WHERE order_reference=?',(ref,)).fetchone()[0]
    refunded=execute(c,'SELECT COALESCE(SUM(amount),0) FROM manual_refunds WHERE order_reference=?',(ref,)).fetchone()[0]
    if amount>received-refunded:raise ValueError('Refund exceeds net payments')
    execute(c,'INSERT INTO manual_refunds VALUES (?,?,?,?,?,?)',(key,ref,int(time.time()),amount,method,reason.strip()))
def change_order_status(c,data):
    if not isinstance(data,dict) or set(data)!={'reference','status'} or not isinstance(data['reference'],str) or data['status'] not in ('completed','cancelled'):raise ValueError('Invalid status')
    if not DB_URL:execute(c,'BEGIN IMMEDIATE')
    ref=data['reference']
    row=execute(c,'SELECT status,total FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
    if not row or row[0]!='confirmed':raise ValueError('Confirmed order required')
    if stripe_pending(c,ref):raise ValueError('Resolve pending card checkout first')
    paid=execute(c,'SELECT COALESCE(SUM(amount),0) FROM manual_payments WHERE order_reference=?',(ref,)).fetchone()[0]
    paid-=execute(c,'SELECT COALESCE(SUM(amount),0) FROM manual_refunds WHERE order_reference=?',(ref,)).fetchone()[0]
    if data['status']=='cancelled':
        if paid:raise ValueError('Paid order requires separate refund handling')
        execute(c,'DELETE FROM rental_allocations WHERE reference=?',(ref,))
    elif paid+execute(c,"SELECT COALESCE(SUM(amount),0) FROM manual_refunds WHERE order_reference=? AND method='stripe'",(ref,)).fetchone()[0]!=row[1]:raise ValueError('Outstanding balance')
    execute(c,'UPDATE commercial_orders SET status=? WHERE reference=?',(data['status'],ref))
def owner_authorized(header):
    token=os.environ.get('OWNER_DASHBOARD_TOKEN','')
    return len(token)>=32 and isinstance(header,str) and secrets.compare_digest(header.encode(),('Bearer '+token).encode())
def update_inventory(c,pid,qty):
    if not isinstance(pid,str) or pid not in BY_ID or type(qty) is not int or not 0<=qty<=10000: raise ValueError('Invalid inventory')
    if not DB_URL: execute(c,'BEGIN IMMEDIATE')
    execute(c,'INSERT INTO rental_inventory(product_id,quantity) VALUES (?,0) ON CONFLICT(product_id) DO NOTHING',(pid,))
    execute(c,'SELECT quantity FROM rental_inventory WHERE product_id=?'+(' FOR UPDATE' if DB_URL else ''),(pid,)).fetchone()
    peak=execute(c,'SELECT COALESCE(MAX(n),0) FROM (SELECT SUM(quantity) AS n FROM rental_allocations WHERE product_id=? AND event_date>=? GROUP BY event_date) AS totals',(pid,date.today().isoformat())).fetchone()[0]
    if qty<peak: raise ValueError('Quantity below existing allocations')
    execute(c,'UPDATE rental_inventory SET quantity=? WHERE product_id=?',(qty,pid))

RATE=defaultdict(list); MUTEX=Lock()
AUTH_RATE=defaultdict(list); AUTH_WORK=BoundedSemaphore(2)
def storefront_card_available():
    return os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')=='1' and accounts_enabled() and stripe_live.launch_enabled()
def accounts_enabled(): return os.environ.get('CUSTOMER_ACCOUNTS_ENABLED') in ('1','pilot') and accounts.email_configured()
def pilot_email_allowed(email):
    return os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')!='pilot' or accounts.normalize_email(email) in {accounts.normalize_email(os.environ['BREVO_SENDER_EMAIL']),os.environ.get('PILOT_CUSTOMER_EMAIL','').strip().lower()}
def public_index_origin():
    origin=os.environ.get('PUBLIC_ORIGIN','https://tdotbackdrops-test-f87y.onrender.com').rstrip('/')
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+',origin):return 'https://tdotbackdrops-test-f87y.onrender.com'
    return origin
def private_index_path(path):
    return path in ('/owner','/account','/health') or path.startswith('/api/')
class Handler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(15)
        super().setup()
    def log_message(self,*args): pass
    def send(self,status,body,mime='application/json; charset=utf-8',cache='no-store',cookie=None,attachment=None):
        if not isinstance(body,bytes): body=json.dumps(body).encode()
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control',cache); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=(), payment=()')
        self.send_header('Strict-Transport-Security','max-age=31536000')
        if private_index_path(urlsplit(self.path).path):self.send_header('X-Robots-Tag','noindex, nofollow, noarchive')
        if cookie: self.send_header('Set-Cookie',cookie)
        if attachment:self.send_header('Content-Disposition','attachment; filename="'+attachment+'"')
        self.end_headers()
        if self.command!='HEAD':self.wfile.write(body)
    def do_HEAD(self):
        path=urlsplit(self.path).path
        if path in ('/','/policies','/account','/owner','/robots.txt','/sitemap.xml','/style.css','/health'):return self.do_GET()
        return self.send(405,{'error':'Method not allowed'})
    def customer_token(self):
        try:
            jar=SimpleCookie(self.headers.get('Cookie',''))
            return jar['__Host-tdot_session'].value if '__Host-tdot_session' in jar else None
        except Exception:return None
    def pilot_customer_id(self,c):
        if not accounts_enabled():return None
        email=accounts.session_customer(c,execute,self.customer_token())
        if not email or not pilot_email_allowed(email):return None
        row=execute(c,'SELECT id FROM customers WHERE email=?',(email,)).fetchone()
        return row[0] if row else None
    def customer_post(self,path):
        if not accounts_enabled():return self.send(503,{'error':'Customer accounts are not enabled yet'})
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
        if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
        with MUTEX:
            now=time.monotonic()
            for k in list(AUTH_RATE):
                AUTH_RATE[k]=[t for t in AUTH_RATE[k] if now-t<300]
                if not AUTH_RATE[k]:del AUTH_RATE[k]
            key=self.client_address[0]
            if len(AUTH_RATE[key])>=12:return self.send(429,{'error':'Try again later'})
            AUTH_RATE[key].append(now)
        if not AUTH_WORK.acquire(blocking=False):return self.send(429,{'error':'Try again later'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=4096:raise ValueError('Invalid request')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):raise ValueError('Invalid request')
            if path in ('/api/customer/register','/api/customer/login','/api/customer/recover') and not pilot_email_allowed(data.get('email')):return self.send(403,{'error':'Customer accounts are currently in private testing'})
            cookie=None; delivery=None
            with db() as c:
                if path=='/api/customer/logout':
                    accounts.logout(c,execute,self.customer_token())
                    cookie='__Host-tdot_session=; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=0'
                elif path=='/api/customer/register':
                    if set(data)!={'email','password'}:raise ValueError('Invalid request')
                    token=accounts.register(c,execute,data['email'],data['password'])
                    delivery=(data['email'],token,'verify')
                elif path=='/api/customer/recover':
                    if set(data)!={'email'}:raise ValueError('Invalid request')
                    token=accounts.issue_code(c,execute,data['email'],'reset')
                    purpose='reset'
                    if not token:
                        token=accounts.issue_code(c,execute,data['email'],'verify')
                        purpose='verify'
                    delivery=(data['email'],token,purpose)
                elif path in ('/api/customer/verify','/api/customer/reset'):
                    if set(data)!={'token','password'}:raise ValueError('Invalid request')
                    accounts.redeem_code(c,execute,data['token'],path.rsplit('/',1)[1],data['password'])
                elif path=='/api/customer/login':
                    if set(data)!={'email','password'}:raise ValueError('Invalid request')
                    token=accounts.login(c,execute,data['email'],data['password'])
                    if not token:return self.send(401,{'error':'Invalid email or password'})
                    accounts.logout(c,execute,self.customer_token())
                    cookie='__Host-tdot_session='+token+'; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=86400'
            if delivery: accounts.send_code(*delivery)
            return self.send(200,{'ok':True},cookie=cookie)
        except (ValueError,TypeError):return self.send(400,{'error':'Invalid email, password or request'})
        except Exception:return self.send(503,{'error':'Account service unavailable'})
        finally:AUTH_WORK.release()
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in ('/api/reviews','/api/plans','/api/owner/reviews','/api/owner/plans','/api/owner/plan-pdf','/api/customer/plans','/api/customer/plan-pdf','/api/customer/saved-cart'):
            owner=path.startswith('/api/owner/')
            if owner and not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c:
                    uid=self.pilot_customer_id(c) if path.startswith('/api/customer/') else None
                    if path.startswith('/api/customer/') and not uid:return self.send(401,{'error':'Sign in required'})
                    if path.endswith('/reviews'):return self.send(200,{'reviews':storefront_extras.reviews(c,execute,owner)})
                    if path.endswith('/saved-cart'):return self.send(200,{'cart':storefront_extras.get_cart(c,execute,uid,SELLABLE)})
                    if path.endswith('/plan-pdf'):
                        ident=parse_qs(urlsplit(self.path).query).get('id',[''])[0]
                        pdf=storefront_extras.plan_pdf(c,execute,ident,uid,owner)
                        if not pdf:return self.send(404,{'error':'Plan unavailable'})
                        return self.send(200,pdf,'application/pdf',attachment='woodworking-plan.pdf')
                    return self.send(200,{'plans':storefront_extras.plan_list(c,execute,owner,uid)})
            except Exception:return self.send(503,{'error':'Service unavailable'})
        if path in ('/api/owner/material-prices','/api/custom-design/materials'):
            owner=path=='/api/owner/material-prices'
            if owner and not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c:rates=custom_quote.list_rates(c,execute)
                return self.send(200,{'currency':'CAD','materials':rates if owner else [r for r in rates if r['is_extra']], 'usage_rates':custom_quote.usage_rates(rates)})
            except Exception:return self.send(503,{'error':'Material prices unavailable'})
        if path in ('/api/owner/finances','/api/owner/custom-estimate-pdf','/api/customer/custom-estimate-pdf'):
            owner=path.startswith('/api/owner/')
            if owner and not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c:
                    if path.endswith('/finances'):return self.send(200,business_ops.finances(c,execute))
                    ref=parse_qs(urlsplit(self.path).query).get('reference',[''])[0]
                    uid=None if owner else self.pilot_customer_id(c)
                    if not owner and not uid:return self.send(401,{'error':'Sign in required'})
                    row=execute(c,"SELECT project,estimate FROM custom_quote_history WHERE reference=? AND event='estimated'"+('' if owner else ' AND customer_id=?'),(ref,) if owner else (ref,uid)).fetchone()
                    if not row:return self.send(404,{'error':'Estimate not found'})
                from quote_pdf import render_custom_pdf
                return self.send(200,render_custom_pdf(ref,json.loads(row[0]),json.loads(row[1])),'application/pdf')
            except Exception:return self.send(503,{'error':'Record unavailable'})
        if path=='/api/customer/custom-estimates':
            try:
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in required'})
                    rows=execute(c,"SELECT reference,created_at,project,estimate FROM custom_quote_history WHERE customer_id=? AND event='estimated' ORDER BY created_at DESC LIMIT 100",(uid,)).fetchall()
                return self.send(200,{'estimates':[dict(reference=r[0],created_at=r[1],project=json.loads(r[2]),total=json.loads(r[3])['grand_total_cents']) for r in rows]})
            except Exception:return self.send(503,{'error':'Estimate history unavailable'})
        if path in ('/api/owner/design-requests','/api/owner/design-photo'):
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                q=parse_qs(urlsplit(self.path).query)
                with db() as c:
                    if path.endswith('/design-photo'):
                        image=exact_designs.owner_photo(c,execute,q.get('reference',[''])[0])
                        if not image:return self.send(404,{'error':'Photo unavailable'})
                        return self.send(200,image,'image/jpeg')
                    return self.send(200,exact_designs.owner_list(c,execute,int(q.get('offset',['0'])[0])))
            except ValueError as e:return self.send(400,{'error':str(e)})
            except Exception:return self.send(503,{'error':'Design requests unavailable'})
        if path=='/api/owner/custom-quote-history':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                offset=int(parse_qs(urlsplit(self.path).query).get('offset',['0'])[0])
                with db() as c:result=quote_history.report(c,execute,offset)
                return self.send(200,result)
            except ValueError:return self.send(400,{'error':'Invalid page'})
            except Exception:return self.send(503,{'error':'Quote history unavailable'})
        if path=='/api/owner/analytics':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                days=int(parse_qs(urlsplit(self.path).query).get('days',['30'])[0])
                with db() as c:result=visitor_analytics.report(c,execute,days)
                return self.send(200,result)
            except ValueError:return self.send(400,{'error':'Invalid reporting period'})
            except Exception:return self.send(503,{'error':'Analytics unavailable'})
        if path=='/robots.txt':
            body='User-agent: *\nDisallow: /api/\nDisallow: /health\nDisallow: /account\nDisallow: /owner\nSitemap: '+public_index_origin()+'/sitemap.xml\n'
            return self.send(200,body.encode(),'text/plain; charset=utf-8')
        if path=='/sitemap.xml':
            origin=public_index_origin()
            body='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+origin+p+'</loc></url>' for p in ('/','/policies'))+'</urlset>'
            return self.send(200,body.encode(),'application/xml; charset=utf-8')
        if path=='/api/customer/quote-pdf':
            try:
                ref=parse_qs(urlsplit(self.path).query).get('reference',[''])[0]
                if not 1<=len(ref)<=64:return self.send(400,{'error':'Invalid reference'})
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in required'})
                    row=execute(c,'SELECT q.id,q.mode,q.items,q.total,q.event_date FROM test_quotes q JOIN customer_quote_links l ON q.id=l.reference WHERE q.id=? AND l.customer_id=?',(ref,uid)).fetchone()
                if not row:return self.send(404,{'error':'Quotation not found'})
                with db() as c:
                    method=execute(c,'SELECT method,postal_code FROM quote_fulfilment WHERE reference=?',(ref,)).fetchone()
                    saved=execute(c,'SELECT estimate FROM quote_delivery_estimates WHERE reference=?',(ref,)).fetchone()
                fulfilment_info=json.loads(saved[0]) if saved else {'method':method[0],'postal_code':method[1]} if method else {}
                from quote_pdf import render_quote_pdf
                return self.send(200,render_quote_pdf({'reference':row[0],'mode':row[1],'items':json.loads(row[2]),'subtotal':row[3],'event_date':row[4],'fulfilment':fulfilment_info}),'application/pdf')
            except Exception:return self.send(503,{'error':'PDF unavailable'})
        if path=='/api/customer/history':
            try:
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in to your private test account'})
                    result=customer_history(c,uid)
                return self.send(200,result)
            except Exception:return self.send(503,{'error':'History unavailable'})
        if path=='/api/customer/session':
            if not accounts_enabled():return self.send(200,{'enabled':False,'email':None})
            try:
                with db() as c: email=accounts.session_customer(c,execute,self.customer_token())
                return self.send(200,{'enabled':True,'email':email,'pilot':os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')=='pilot'})
            except Exception:return self.send(503,{'error':'Account service unavailable'})
        if path=='/api/delivery-estimate':
            try:
                params=parse_qs(urlsplit(self.path).query)
                mode=params.get('mode',[''])[0];postal=params.get('postal',[''])[0]
                with MUTEX:
                    now=time.monotonic()
                    key='route-global'
                    recent=[t for t in RATE.get(key,[]) if now-t<60]
                    if len(recent)>=10:return self.send(429,{'error':'Delivery lookup busy; request a manual quote'})
                    RATE[key]=recent+[now]
                with db() as c: result=delivery_price(c,'delivery',postal,mode)
                return self.send(200,result)
            except ValueError:return self.send(400,{'error':'Enter a valid Canadian postal code'})
            except Exception:return self.send(503,{'error':'Delivery estimate unavailable'})
        if path=='/api/owner/delivery-zones':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c: zones=list_delivery_zones(c)
                return self.send(200,{'zones':zones})
            except Exception:return self.send(503,{'error':'Delivery settings unavailable'})
        if path in ('/api/customer/orders','/api/customer/order-invoice'):
            try:
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in required'})
                    ref=None
                    if path.endswith('order-invoice'):
                        ref=parse_qs(urlsplit(self.path).query).get('reference',[''])[0]
                        if not re.fullmatch(r'ORD-[A-Za-z0-9_-]{16}',ref):return self.send(404,{'error':'Order not found'})
                    if storefront_card_available():link_confirmed_card_orders(c,uid)
                    rows=customer_order_rows(c,uid,ref)
                    orders=[order_details(c,r) for r in rows]
                if ref:
                    if not orders:return self.send(404,{'error':'Order not found'})
                    from order_invoice import invoice_pdf
                    return self.send(200,invoice_pdf(orders[0]),'application/pdf')
                return self.send(200,{'orders':orders,'stripe_live':stripe_live.launch_enabled(),'stripe_sandbox':stripe_sandbox.enabled() and os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')=='pilot' and not stripe_live.launch_enabled()})
            except Exception:return self.send(503,{'error':'Orders unavailable'})
        if path=='/api/owner/orders':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c:
                    rows=commercial_orders(c)
                    for order in rows:
                        order['stripe_tests']=[{'amount':r[0],'status':r[1],'created_at':r[2]} for r in execute(c,'SELECT amount,status,created_at FROM stripe_sandbox_sessions WHERE order_reference=? ORDER BY created_at DESC LIMIT 20',(order['reference'],)).fetchall()]
                return self.send(200,{'orders':rows})
            except Exception:return self.send(503,{'error':'Orders unavailable'})
        if path=='/api/owner/invoice':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                ref=parse_qs(urlsplit(self.path).query).get('reference',[''])[0]
                with db() as c:
                    row=execute(c,'SELECT reference,request_reference,created_at,snapshot,total,status,tax,delivery FROM commercial_orders WHERE reference=?',(ref,)).fetchone()
                    if not row:return self.send(404,{'error':'Order not found'})
                    order=order_details(c,row)
                from order_invoice import invoice_pdf
                return self.send(200,invoice_pdf(order),'application/pdf')
            except Exception:return self.send(503,{'error':'Invoice unavailable'})
        if path=='/api/owner/requests':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c: rows=commercial_list(c)
                return self.send(200,{'requests':rows})
            except Exception:return self.send(503,{'error':'Requests unavailable'})
        if path=='/api/owner/pilot':
            if not owner_authorized(self.headers.get('Authorization')): return self.send(403,{'error':'Owner access denied'})
            try:
                with db() as c:
                    rows=pilot_list(c)
                    requests={r[0] for r in execute(c,'SELECT reference FROM pilot_cancel_requests').fetchall()}
                    for row in rows:row['cancellation_requested']=row['reference'] in requests
                return self.send(200,{'reservations':rows,'test_only':True})
            except Exception: return self.send(503,{'error':'Test reservations unavailable'})
        if path=='/api/owner/overview':
            if not owner_authorized(self.headers.get('Authorization')): return self.send(403,{'error':'Owner access unavailable or denied'})
            try:
                with db() as c:
                    priced=current_products(c)
                    stock=dict(execute(c,'SELECT product_id,quantity FROM rental_inventory').fetchall())
                    sale_stock=dict(execute(c,'SELECT product_id,quantity FROM sale_inventory').fetchall())
                    combined_sale=instant_checkout.sale_options_stock(c,execute,date.today().isoformat())
                    shared_ids={row[0] for row in execute(c,'SELECT product_id FROM shared_stock').fetchall()}
                    made_to_order=dict(execute(c,'SELECT product_id,enabled FROM made_to_order').fetchall())
                    bookings=execute(c,'SELECT reference,product_id,event_date,quantity FROM rental_allocations WHERE event_date>=? ORDER BY event_date LIMIT 200',(date.today().isoformat(),)).fetchall()
                    estimates=execute(c,"SELECT q.id,q.mode,q.total,q.event_date,COALESCE(f.method,'undecided'),f.postal_code FROM test_quotes q LEFT JOIN quote_fulfilment f ON q.id=f.reference ORDER BY q.created_at DESC LIMIT 50").fetchall()
                return self.send(200,{'inventory':[{'id':p['id'],'name':p['name'],'quantity':stock.get(p['id']),'sale_quantity':sale_stock.get(p['id']),'shared_inventory':p['id'] in shared_ids,'shared_sale_ready':max(0,combined_sale.get(p['id'],0)-sale_stock.get(p['id'],0)),'made_to_order':bool(made_to_order.get(p['id'],0)),'sale':p['sale'],'rental':p['rental']} for p in priced],'allocations':bookings,'estimates':estimates})
            except Exception: return self.send(503,{'error':'Owner data unavailable'})
        if path=='/api/instant-pickup/status':
            sid=parse_qs(urlsplit(self.path).query).get('session',[''])[0]
            if not re.fullmatch(r'cs_live_[A-Za-z0-9_]{8,200}',sid):
                return self.send(400,{'error':'Invalid checkout reference'})
            try:
                with db() as c:
                    row=execute(c,'SELECT reference,status FROM instant_pickups WHERE session_id=?',(sid,)).fetchone()
                    if row and row[1]=='reserved':
                        if not DB_URL:execute(c,'BEGIN IMMEDIATE')
                        settle_live_session(c,sid)
                        row=execute(c,'SELECT reference,status FROM instant_pickups WHERE session_id=?',(sid,)).fetchone()
                if not row:return self.send(404,{'error':'Checkout not found'})
                return self.send(200,{'status':row[1],**({'reference':row[0]} if row[1]=='paid' else {})})
            except Exception:return self.send(503,{'error':'Status temporarily unavailable'})
        if path=='/api/instant-pickup/options':
            if not instant_checkout.enabled():return self.send(200,{'enabled':False})
            try:
                with db() as c:
                    stock=instant_checkout.sale_options_stock(c,execute,date.today().isoformat())
                    made=[r[0] for r in execute(c,'SELECT product_id FROM made_to_order WHERE enabled=1').fetchall()]
                    paused=instant_checkout.paused_products(c,execute)
                for pid in paused:
                    stock.pop(pid,None)
                return self.send(200,{'enabled':bool(stock or made),'stock':stock,'made_to_order':made,'paused':paused,'terms':instant_checkout.terms(),'tax_bps':instant_checkout.tax_bps(),'extended':instant_checkout.extended_rules()})
            except Exception:return self.send(503,{'enabled':False})
        if path=='/api/catalogue':
            try:
                with db() as c: priced=current_products(c)
                return self.send(200,{'products':priced,'colours':COLOURS,'currency':'CAD','test_only':True,'payments_enabled':False,'card_after_confirmation':storefront_card_available()})
            except Exception: return self.send(503,{'error':'Catalogue unavailable'})
        if path=='/api/availability/month':
            try:
                month=parse_qs(urlsplit(self.path).query).get('month',[''])[0]
                with db() as c:days=monthly_availability(c,month)
                return self.send(200,{'month':month,'days':days})
            except ValueError:return self.send(400,{'error':'Invalid month'})
            except Exception:return self.send(503,{'error':'Availability unavailable'})
        if path=='/api/availability':
            try:
                day=parse_qs(urlsplit(self.path).query).get('date',[''])[0]
                if date.fromisoformat(day)<date.today(): raise ValueError('Past date')
            except ValueError: return self.send(400,{'error':'Choose a valid upcoming date'})
            try:
                with db() as c: stock=available_inventory(c,day)
                return self.send(200,{'date':day,'stock':stock,'booking_enabled':instant_checkout.enabled() and instant_checkout.extended_rules()['rental'],'configured':bool(stock)})
            except Exception: return self.send(503,{'error':'Availability unavailable'})
        if path=='/health':
            try:
                with db() as c: execute(c,'SELECT 1').fetchone()
                return self.send(200,{'ok':True,'database':True,'payments_enabled':False})
            except Exception: return self.send(503,{'ok':False})
        # Old public image URLs no longer serve original photos; resolve supported legacy links to the current styled version.
        legacy_gallery={
            'F334A20F-2295-4FF4-A187-2B0DEFEC93FD.png':'collection',
            '33CD7158-0B0F-4C1C-B7DE-E708CF328CC2.png':'classic',
            'C2E18B5B-4065-484F-A1C8-44947DD00364.png':'fluted',
            'C94CD805-E765-46D7-9CFF-A86E89584CC1.png':'cart',
            '528D8990-FAEF-483C-ACE4-82E18A08D4B8.png':'champagne',
            '85DC525A-45C7-45DE-A253-A066D2C526DF.png':'bar',
            '109D5548-9C16-4623-9228-8D6282545E4E.png':'welcome',
        }
        if path.startswith('/gallery/'):
            styled=legacy_gallery.get(path.removeprefix('/gallery/'))
            if not styled:return self.send(404,{'error':'Image retired or not found'})
            return self.send(200,(BASE/'public'/'styled'/(styled+'.webp')).read_bytes(),'image/webp')
        if path=='/layered-rainbow-arch.webp':
            return self.send(200,(BASE/'public'/'styled'/'rainbow.webp').read_bytes(),'image/webp')
        if path=='/royal-wave-triple-arch.webp':
            return self.send(200,(BASE/'public'/path[1:]).read_bytes(),'image/webp',cache='public, max-age=86400')
        if path in { '/styled/'+name+'.webp' for name in ('rectangle','classic','rainbow','square','fluted','bar','champagne','cart','welcome','collection','decoration-photos-v1') }:
            return self.send(200,(BASE/'public'/path[1:]).read_bytes(),'image/webp',cache='public, max-age=86400')
        files={'/custom-design.js':('custom-design.js','application/javascript'),'/custom-design.css':('custom-design.css','text/css'),'/policies':('policies.html','text/html'),'/account':('account.html','text/html'),'/account.js':('account.js','application/javascript'),'/owner':('owner.html','text/html'),'/owner.js':('owner.js','application/javascript'),'/':('index.html','text/html'),'/analytics.js':('analytics.js','application/javascript'),'/app.js':('app.js','application/javascript'),'/product-preview.js':('product-preview.js','application/javascript'),'/language.js':('language.js','application/javascript'),'/style.css':('style.css','text/css')}
        if path in files:
            name,mime=files[path]; versioned=bool(parse_qs(urlsplit(self.path).query).get('v')) and mime in ('application/javascript','text/css'); return self.send(200,(BASE/'public'/name).read_bytes(),mime+'; charset=utf-8',cache='public, max-age=86400' if versioned else 'no-store')
        return self.send(404,{'error':'Not found'})
    def do_POST(self):
        path=urlsplit(self.path).path
        if path in ('/api/customer/review','/api/customer/saved-cart','/api/owner/moderate-review','/api/owner/add-plan','/api/owner/publish-plan','/api/owner/grant-plan'):
            owner=path.startswith('/api/owner/')
            if owner and not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=(2900000 if path.endswith('/add-plan') else 8192):raise ValueError('Invalid size')
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict):raise ValueError('Invalid request')
                with db() as c:
                    uid=None if owner else self.pilot_customer_id(c)
                    if not owner and not uid:return self.send(401,{'error':'Sign in required'})
                    if path.endswith('/review'):storefront_extras.review(c,execute,uid,data)
                    elif path.endswith('/saved-cart'):storefront_extras.save_cart(c,execute,uid,data,SELLABLE,COLOUR_BY_CODE)
                    elif path.endswith('/moderate-review'):storefront_extras.moderate(c,execute,data)
                    elif path.endswith('/add-plan'):storefront_extras.add_plan(c,execute,data)
                    elif path.endswith('/publish-plan'):storefront_extras.publish(c,execute,data)
                    else:storefront_extras.grant(c,execute,data)
                return self.send(200,{'ok':True})
            except (ValueError,TypeError,AttributeError,KeyError) as e:return self.send(400,{'error':str(e)})
            except Exception:return self.send(503,{'error':'Unable to save record'})
        if path in ('/api/owner/expense','/api/owner/production'):
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with db() as c:
                    if path.endswith('/expense'):business_ops.expense(c,execute,data)
                    else:business_ops.set_progress(c,execute,data)
                return self.send(200,{'ok':True})
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid operation'})
            except Exception:return self.send(503,{'error':'Unable to save the record'})
        if path in ('/api/custom-design/submit','/api/custom-design/status','/api/owner/design-quote'):
            owner=path.startswith('/api/owner/')
            if owner and not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            if not owner:
                key='exact-design:'+path+':'+self.client_address[0]
                with MUTEX:
                    now=time.monotonic()
                    prior=[t for t in RATE[key] if now-t<600]
                    if len(prior)>=(12 if path.endswith('/submit') else 90):return self.send(429,{'error':'Please try again later.'})
                    RATE[key]=prior+[now]
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=(1410000 if path.endswith('/submit') else 8192):return self.send(413,{'error':'Request is too large'})
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict):raise ValueError('Invalid request.')
                with db() as c:
                    if owner:result=exact_designs.publish(c,execute,data)
                    elif path.endswith('/submit'):result=exact_designs.submit(c,execute,data)
                    else:result=exact_designs.lookup(c,execute,data.get('reference'))
                if path.endswith('/submit') and result.get('has_photo') and data.get('ai_consent') is True:
                    estimate=photo_estimate.attempt(db,execute,result['reference'])
                    if estimate:result.update(status='estimated',estimate=estimate)
                if result is None:return self.send(404,{'error':'Design request not found.'})
                return self.send(201 if path.endswith('/submit') else 200,result)
            except (ValueError,TypeError,KeyError) as e:return self.send(400,{'error':str(e)})
            except Exception:return self.send(503,{'error':'Design request service unavailable.'})
        if path=='/api/owner/custom-build-estimate':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=8192:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with db() as c:result=custom_quote.make_estimate(data,custom_quote.list_rates(c,execute))
                return self.send(200,result)
            except (ValueError,TypeError,KeyError) as e:return self.send(400,{'error':str(e)})
            except Exception:return self.send(503,{'error':'Unable to calculate build cost'})
        if path=='/api/owner/material-prices':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with db() as c:custom_quote.save_rate(c,execute,data)
                return self.send(200,{'ok':True})
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid material or price. Check the fields and try again.'})
            except Exception:return self.send(503,{'error':'Unable to save material price'})
        if path in ('/api/custom-design/template-estimate','/api/custom-design/estimate','/api/custom-design/history-event'):
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            with MUTEX:
                now=time.monotonic()
                recent=[t for t in RATE.get('custom-quote-history',[]) if now-t<60]
                if len(recent)>=120:return self.send(429,{'error':'Too many requests. Try again shortly.'})
                RATE['custom-quote-history']=recent+[now]
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:return self.send(413,{'error':'Invalid request size'})
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict):return self.send(400,{'error':'Invalid request'})
                with db() as c:
                    email=accounts.session_customer(c,execute,self.customer_token())
                    customer=execute(c,'SELECT id FROM customers WHERE email=?',(email,)).fetchone() if email else None
                    uid=customer[0] if customer else None
                    if path.endswith('/history-event'):
                        event=data.get('event')
                        if event not in ('review_email_opened','estimate_email_opened','copied'):return self.send(400,{'error':'Invalid event'})
                        reference=quote_history.record(c,execute,data,event,uid)
                        result={'ok':True,'reference':reference}
                        response_status=200
                    else:
                        try:
                            rates=custom_quote.list_rates(c,execute)
                            if path.endswith('/template-estimate'):
                                result=design_templates.estimate(data,rates)
                            else:
                                required={'kind','width','height','depth','sections','quantity','complexity'}
                                if not required<=set(data) or set(data)-required-{'extra_id','extra_quantity','plan_confirmed','reference_photo_attached','photo_reference_only','usage','paintable_sqft','labor_hours','finish','opening_width'}:raise ValueError('Invalid request')
                                result=custom_quote.make_estimate(data,rates)
                            reference=quote_history.record(c,execute,data,'estimated',uid,result)
                            result['reference']=reference
                            quote_history.enqueue(c,execute,reference)
                            response_status=200
                        except (ValueError,TypeError,KeyError) as e:
                            quote_history.record(c,execute,data,'needs_review',uid)
                            result={'error':str(e)}
                            response_status=400
                if response_status==200 and 'rows' in result:
                    import base64
                    from quote_pdf import render_custom_pdf
                    try:result['pdf_base64']=base64.b64encode(render_custom_pdf(reference,quote_history.project(data),result)).decode('ascii')
                    except Exception:pass
                return self.send(response_status,result)
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid request'})
            except Exception:return self.send(503,{'error':'Unable to save or calculate this design. Please try again.'})
        if path=='/api/stripe/live-webhook':
            if not stripe_live.enabled() or not os.environ.get('STRIPE_LIVE_WEBHOOK_SECRET','').startswith('whsec_'):return self.send(503,{'error':'Webhook unavailable'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=262144:return self.send(413,{'error':'Invalid size'})
                event=stripe_live.webhook_event(self.rfile.read(length),self.headers.get('Stripe-Signature',''))
                if event.get('type') in ('checkout.session.completed','checkout.session.expired'):
                    with db() as conn:
                        if not DB_URL:execute(conn,'BEGIN IMMEDIATE')
                        status=settle_live_session(conn,event['data']['object']['id'])
                        if status=='unknown':return self.send(503,{'error':'Retry notification'})
                elif event.get('type') in stripe_refunds.REFUND_EVENTS:
                    with db() as conn:
                        if not DB_URL:execute(conn,'BEGIN IMMEDIATE')
                        if not stripe_refunds.sync_event(conn,sys.modules[__name__],event):
                            return self.send(503,{'error':'Retry after payment confirmation'})
                return self.send(200,{'ok':True})
            except (ValueError,TypeError,KeyError,AttributeError):return self.send(400,{'error':'Invalid event'})
            except Exception:return self.send(503,{'error':'Retry notification'})
        if path in ('/api/customer/stripe-live-start','/api/customer/stripe-live-verify'):
            if not stripe_live.launch_enabled():return self.send(503,{'error':'Live checkout not enabled'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            with MUTEX:
                now=time.monotonic()
                recent=[t for t in RATE.get('stripe-live',[]) if now-t<60]
                if len(recent)>=12:return self.send(429,{'error':'Try again later'})
                RATE['stripe-live']=recent+[now]
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with db() as conn:
                    uid=self.pilot_customer_id(conn)
                    if not uid:return self.send(401,{'error':'Sign in required'})
                    if not DB_URL:execute(conn,'BEGIN IMMEDIATE')
                    if path.endswith('verify'):
                        sid=data.get('session_id')
                        if not isinstance(sid,str) or not execute(conn,'SELECT session_id FROM stripe_live_sessions WHERE session_id=? AND customer_id=?',(sid,uid)).fetchone():raise ValueError('Session not found')
                        return self.send(200,{'status':settle_live_session(conn,sid)})
                    ref=data.get('reference')
                    if not isinstance(ref,str) or not re.fullmatch(r'ORD-[A-Za-z0-9_-]{16}',ref):raise ValueError('Invalid order')
                    if not customer_order_rows(conn,uid,ref):raise ValueError('Order not found')
                    if instant_checkout.is_reserved(conn,execute,ref):raise ValueError('Guest checkout already pending')
                    execute(conn,'SELECT reference FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
                    order=order_details(conn,customer_order_rows(conn,uid,ref)[0])
                    prior=execute(conn,"SELECT session_id,amount FROM stripe_live_sessions WHERE order_reference=? AND status='pending' ORDER BY created_at DESC LIMIT 1",(ref,)).fetchone()
                    if prior:
                        status,url=stripe_live.resume(prior[0],ref,prior[1])
                        if status=='pending':return self.send(200,{'url':url})
                        settle_live_session(conn,prior[0])
                        if status=='paid':return self.send(409,{'error':'Previous payment verified. Refresh your order before paying again.'})
                    count=execute(conn,'SELECT COUNT(*) FROM stripe_live_sessions WHERE order_reference=?',(ref,)).fetchone()[0]
                    sid,url,amount=stripe_live.create(order,public_index_origin(),idempotency='tdot-live-'+ref+'-'+str(count))
                    execute(conn,"INSERT INTO stripe_live_sessions VALUES (?,?,?,?,'pending',?)",(sid,ref,uid,amount,int(time.time())))
                return self.send(200,{'url':url})
            except (ValueError,TypeError,AttributeError):return self.send(400,{'error':'Payment request unavailable or invalid'})
            except Exception:return self.send(503,{'error':'Payment service unavailable'})
        if path=='/api/stripe/test-webhook':
            if not stripe_sandbox.enabled() or not os.environ.get('STRIPE_TEST_WEBHOOK_SECRET','').startswith('whsec_'):return self.send(503,{'error':'Sandbox webhook unavailable'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=262144:return self.send(413,{'error':'Invalid size'})
                event=stripe_sandbox.webhook_event(self.rfile.read(length),self.headers.get('Stripe-Signature',''))
                if event.get('type') not in ('checkout.session.completed','checkout.session.expired'):return self.send(200,{'ok':True})
                sid=event['data']['object']['id']
                with db() as conn:
                    row=execute(conn,'SELECT order_reference,amount,status FROM stripe_sandbox_sessions WHERE session_id=?',(sid,)).fetchone()
                    if row and row[2]!='paid':
                        status=stripe_sandbox.verify(sid,row[0],row[1])
                        execute(conn,"UPDATE stripe_sandbox_sessions SET status=? WHERE session_id=? AND status!='paid'",(status,sid))
                return self.send(200,{'ok':True})
            except (ValueError,TypeError,KeyError,AttributeError):return self.send(400,{'error':'Invalid sandbox event'})
            except Exception:return self.send(503,{'error':'Retry notification'})
        if path in ('/api/customer/stripe-test-start','/api/customer/stripe-test-verify'):
            if not stripe_sandbox.enabled() or os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')!='pilot':return self.send(503,{'error':'Private Stripe sandbox unavailable'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            with MUTEX:
                now=time.monotonic()
                recent=[t for t in RATE.get('stripe-sandbox',[]) if now-t<60]
                if len(recent)>=6:return self.send(429,{'error':'Try again later'})
                RATE['stripe-sandbox']=recent+[now]
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in to private test account'})
                    if path.endswith('start'):
                        ref=data.get('reference')
                        rows=customer_order_rows(c,uid,ref) if isinstance(ref,str) and re.fullmatch(r'ORD-[A-Za-z0-9_-]{16}',ref) else []
                        if not rows:raise ValueError('Order not found')
                        if not DB_URL:execute(c,'BEGIN IMMEDIATE')
                        execute(c,'SELECT reference FROM commercial_orders WHERE reference=?'+(' FOR UPDATE' if DB_URL else ''),(ref,)).fetchone()
                        rows=customer_order_rows(c,uid,ref)
                        order=order_details(c,rows[0])
                        amount=stripe_sandbox.amount(order)
                        prior=execute(c,"SELECT session_id,amount,status FROM stripe_sandbox_sessions WHERE order_reference=? AND customer_id=? AND status IN ('pending','paid') ORDER BY created_at DESC LIMIT 1",(ref,uid)).fetchone()
                        if prior:
                            status,url=stripe_sandbox.resume(prior[0],ref,prior[1])
                            execute(c,'UPDATE stripe_sandbox_sessions SET status=? WHERE session_id=?',(status,prior[0]))
                            if status=='paid':return self.send(409,{'error':'Sandbox payment already verified; no additional charge needed'})
                            if status=='pending':
                                if prior[1]!=amount:return self.send(409,{'error':'Existing checkout amount differs; allow it to expire before retrying'})
                                return self.send(200,{'url':url})
                        count=execute(c,'SELECT COUNT(*) FROM stripe_sandbox_sessions WHERE order_reference=? AND customer_id=?',(ref,uid)).fetchone()[0]
                        sid,url,amount=stripe_sandbox.create(order,'https://'+self.headers.get('Host','') if self.headers.get('Host','') in ('tdotbackdrops-test-f87y.onrender.com','tdotbackdrops.com','www.tdotbackdrops.com') else public_index_origin(),idempotency='tdot-test-'+ref+'-'+str(count)+'-'+str(amount))
                        execute(c,"INSERT INTO stripe_sandbox_sessions VALUES (?,?,?,?,'pending',?)",(sid,ref,uid,amount,int(time.time())))
                        return self.send(200,{'url':url})
                    sid=data.get('session_id')
                    if not isinstance(sid,str):raise ValueError('Invalid session')
                    row=execute(c,'SELECT order_reference,amount FROM stripe_sandbox_sessions WHERE session_id=? AND customer_id=?',(sid,uid)).fetchone()
                    if not row:raise ValueError('Session not found')
                    status=stripe_sandbox.verify(sid,row[0],row[1])
                    execute(c,'UPDATE stripe_sandbox_sessions SET status=? WHERE session_id=?',(status,sid))
                return self.send(200,{'status':status,'test_only':True})
            except (ValueError,TypeError,AttributeError):return self.send(400,{'error':'Sandbox request unavailable or invalid'})
            except Exception:return self.send(503,{'error':'Stripe sandbox unavailable'})
        if path=='/api/visitor-event':
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            if self.headers.get('Sec-GPC')=='1' or self.headers.get('DNT')=='1':return self.send(200,{'ok':True})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=1024:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with MUTEX:
                    now=time.monotonic()
                    recent=[t for t in RATE.get('analytics-global',[]) if now-t<60]
                    if len(recent)>=300:return self.send(429,{'error':'Try again later'})
                    RATE['analytics-global']=recent+[now]
                with db() as c:visitor_analytics.record(c,execute,data,BY_ID)
                return self.send(200,{'ok':True})
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid event'})
            except Exception:return self.send(503,{'error':'Analytics unavailable'})
        if path in ('/api/customer/register','/api/customer/login','/api/customer/logout','/api/customer/recover','/api/customer/verify','/api/customer/reset'):return self.customer_post(path)
        if path=='/api/owner/delivery-zones':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                with db() as c:save_delivery_zone(c,data)
                return self.send(200,{'ok':True})
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid zone or fee'})
            except Exception:return self.send(503,{'error':'Unable to save zone'})
        if path in ('/api/owner/order-confirm','/api/owner/order-payment','/api/owner/order-status','/api/owner/order-refund','/api/owner/order-refund-sync','/api/owner/order-link','/api/owner/order-email'):
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length));ref=None
                with db() as c:
                    if path.endswith('order-confirm'):
                        ref=confirm_commercial_order(c,data)
                        notice,order=prepare_order_notice(c,ref)
                    elif path.endswith('order-payment'):record_manual_payment(c,data)
                    elif path.endswith('order-refund'):record_manual_refund(c,data)
                    elif path.endswith('order-refund-sync'):stripe_refunds.owner_sync(c,sys.modules[__name__],data)
                    elif path.endswith('order-link'):
                        if not isinstance(data,dict) or set(data)!={'reference'}:raise ValueError('Invalid link')
                        row=execute(c,'SELECT snapshot FROM commercial_orders WHERE reference=?',(data['reference'],)).fetchone()
                        if not row:raise ValueError('Order not found')
                        email=json.loads(row[0])['email']
                        user=execute(c,'SELECT customers.id FROM customers JOIN customer_verified ON customers.id=customer_verified.customer_id WHERE email=?',(email,)).fetchone()
                        if not user:raise ValueError('Matching verified customer account required')
                        execute(c,'INSERT INTO verified_order_links VALUES (?,?) ON CONFLICT(order_reference) DO NOTHING',(data['reference'],user[0]))
                    elif path.endswith('order-email'):
                        if not isinstance(data,dict) or set(data)!={'reference'}:raise ValueError('Invalid email request')
                        notice,order=prepare_order_notice(c,data['reference'])
                    else:change_order_status(c,data)
                if path.endswith(('order-email','order-confirm')):
                    status=deliver_order_notice(notice,order)
                    return self.send(200,{'ok':True,'reference':ref,'email_status':status})
                return self.send(200,{'ok':True,'reference':ref})
            except ValueError as e:return self.send(400,{'error':str(e)})
            except Exception:return self.send(503,{'error':'Order operation failed; refresh before retrying'})
        if path=='/api/owner/made-to-order':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=1024:raise ValueError()
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict) or set(data)!={'id','enabled'} or data['id'] not in BY_ID or type(data['enabled']) is not bool:raise ValueError()
                with db() as c:
                    execute(c,'INSERT INTO made_to_order VALUES (?,?) ON CONFLICT(product_id) DO UPDATE SET enabled=excluded.enabled',(data['id'],int(data['enabled'])))
                return self.send(200,{'ok':True})
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid production option'})
            except Exception:return self.send(503,{'error':'Unable to save production option'})
        if path=='/api/owner/sale-stock':
            if not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=1024:raise ValueError()
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict) or set(data)!={'id','delta'}:raise ValueError()
                pid,delta=data['id'],data['delta']
                if not isinstance(pid,str) or pid not in BY_ID or type(delta) is not int or not -999<=delta<=999 or delta==0:raise ValueError()
                with db() as c:
                    execute(c,'INSERT INTO sale_inventory VALUES (?,0) ON CONFLICT(product_id) DO NOTHING',(pid,))
                    row=execute(c,'UPDATE sale_inventory SET quantity=quantity+? WHERE product_id=? AND quantity+? BETWEEN 0 AND 999 RETURNING quantity',(delta,pid,delta)).fetchone()
                    if not row:raise ValueError()
                return self.send(200,{'quantity':row[0]})
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid adjustment or not enough unreserved stock'})
            except Exception:return self.send(503,{'error':'Stock update unavailable; reload before trying again'})
        if path=='/api/instant-pickup/start':
            if not instant_checkout.enabled():return self.send(503,{'error':'Instant checkout is not available'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            with MUTEX:
                now=time.monotonic()
                for key in list(RATE):
                    RATE[key]=[t for t in RATE[key] if now-t<60]
                    if not RATE[key]:del RATE[key]
                key='instant:'+self.client_address[0]
                if len(RATE[key])>=3 or len(RATE['instant-global'])>=12:return self.send(429,{'error':'Please try again in a minute'})
                RATE[key].append(now);RATE['instant-global'].append(now)
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=10000:raise ValueError('Invalid checkout request.')
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict):raise ValueError('Invalid checkout request.')
                app=sys.modules[__name__]
                with db() as c:
                    ref=instant_checkout.reserve(c,app,data,int(time.time()))
                with db() as c:
                    instant_checkout.mark_session_attempt(c,app,ref,int(time.time()))
                with db() as c:
                    url=instant_checkout.open_session(c,app,ref,int(time.time()))
                if not url:return self.send(409,{'error':'This checkout closed. Check your payment status before starting another.'})
                return self.send(200,{'url':url})
            except ValueError as e:return self.send(400,{'error':str(e)})
            except Exception:return self.send(503,{'error':'Card checkout is temporarily unavailable. No checkout link was issued; retry this form.'})
        if path in ('/api/order-request','/api/quote-request','/api/owner/request-status'):
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            if path=='/api/owner/request-status' and not owner_authorized(self.headers.get('Authorization')):return self.send(403,{'error':'Owner access denied'})
            if path in ('/api/order-request','/api/quote-request'):
                with MUTEX:
                    now=time.monotonic()
                    for k in list(RATE):
                        RATE[k]=[t for t in RATE[k] if now-t<60]
                        if not RATE[k]:del RATE[k]
                    key='commercial:'+self.client_address[0]
                    if len(RATE.get(key,[]))>=3 or len(RATE.get('commercial-global',[]))>=15:return self.send(429,{'error':'Please try again later'})
                    RATE[key].append(now);RATE['commercial-global'].append(now)
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=10000:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                if path=='/api/owner/request-status':
                    if not isinstance(data,dict) or set(data)!={'reference','status'} or data['status'] not in ('new','contacted','closed') or not isinstance(data['reference'],str):raise ValueError('Invalid status')
                    with db() as c:
                        row=execute(c,'UPDATE commercial_requests SET status=? WHERE reference=? RETURNING reference',(data['status'],data['reference'])).fetchone()
                        if not row:raise ValueError('Request not found')
                    return self.send(200,{'ok':True})
                with db() as c: result=commercial_request(c,data)
                if result['duplicate']:return self.send(200,{'status':'already_received'})
                # Notify business only; do not turn the public form into an arbitrary-recipient email relay.
                notice='failed'
                try:accounts.send_commercial_notice(result);notice='accepted'
                except Exception:pass
                try:
                    with db() as c:execute(c,'UPDATE commercial_requests SET notice_status=? WHERE reference=?',(notice,result['reference']))
                except Exception:pass
                return self.send(201,{'reference':result['reference'],'status':'received','subtotal':result['quotation']['subtotal'],'delivery_fee':result['quotation']['fulfilment']['delivery_fee']})
            except (ValueError,TypeError,KeyError,OverflowError):return self.send(400,{'error':'Check your name, email, equipment, event date, delivery details and consent.'})
            except Exception:return self.send(503,{'error':'Request service unavailable. Please contact tdotbackdrops@gmail.com.'})
        if path=='/api/customer/pilot-reserve':
            if os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')!='pilot':return self.send(403,{'error':'Private test only'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=512:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict) or set(data)!={'reference'} or not isinstance(data['reference'],str):raise ValueError('Invalid request')
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in required'})
                    result=reserve_saved_quote(c,uid,data['reference'])
                try:accounts.send_reservation_test_email(result);result['email_status']='accepted'
                except Exception:result['email_status']='failed'
                return self.send(201,result)
            except ValueError as e:return self.send(400,{'error':str(e) if str(e) in ('Rental quotation required','This quotation has already been used; create a new estimate','Price changed; create a new estimate before reserving','Insufficient test availability','Stock not configured','Choose a future event date') else 'Invalid rental quote'})
            except TypeError:return self.send(400,{'error':'Invalid rental quote'})
            except Exception:return self.send(409,{'error':'Test reservation could not be created; check your history before retrying'})
        if path=='/api/customer/cancellation-request':
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=512:raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict) or set(data)!={'reference'}:raise ValueError('Invalid request')
                with db() as c:
                    uid=self.pilot_customer_id(c)
                    if not uid:return self.send(401,{'error':'Sign in required'})
                    request_pilot_cancellation(c,uid,data['reference'])
                return self.send(200,{'ok':True,'test_only':True})
            except (ValueError,TypeError):return self.send(400,{'error':'Active test reservation not found'})
            except Exception:return self.send(503,{'error':'Cancellation request unavailable'})
        if path in ('/api/owner/pilot/reserve','/api/owner/pilot/cancel'):
            if not owner_authorized(self.headers.get('Authorization')): return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=8192: raise ValueError('Invalid request')
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict):raise ValueError('Invalid request')
                with db() as c:
                    if path.endswith('/reserve'):
                        link=data.pop('link_test_account',False)
                        if type(link) is not bool:raise ValueError('Invalid link')
                        result=pilot_reserve(c,data)
                        if link:
                            email=accounts.normalize_email(os.environ.get('BREVO_SENDER_EMAIL',''))
                            row=execute(c,'SELECT customers.id FROM customers JOIN customer_verified ON customers.id=customer_verified.customer_id WHERE email=?',(email,)).fetchone()
                            if not row or not pilot_email_allowed(email):raise ValueError('Verified test account not found')
                            execute(c,'INSERT INTO customer_pilot_links VALUES (?,?)',(result['reference'],row[0]))
                    else:
                        if set(data)!={'reference'}:raise ValueError('Invalid request')
                        result=pilot_cancel(c,data['reference'])
                # Send only after database commit. Email failure must not undo the reservation or encourage duplicate submissions.
                try:
                    accounts.send_reservation_test_email(result)
                    result['email_status']='accepted'
                except Exception:
                    result['email_status']='failed'
                return self.send(200,result)
            except (ValueError,TypeError):return self.send(400,{'error':'Invalid request, insufficient test availability, or reservation already cancelled'})
            except Exception:return self.send(503,{'error':'Test reservation service unavailable'})
        if path=='/api/owner/email-test':
            if not owner_authorized(self.headers.get('Authorization')): return self.send(403,{'error':'Owner access denied'})
            if self.headers.get('Origin')!='https://'+self.headers.get('Host',''):return self.send(403,{'error':'Origin rejected'})
            if not accounts.email_configured():return self.send(503,{'error':'Email not configured'})
            with MUTEX:
                now=time.monotonic()
                if AUTH_RATE.get('owner-email-test') and now-AUTH_RATE['owner-email-test'][-1]<60:return self.send(429,{'error':'Wait one minute before another test'})
                AUTH_RATE['owner-email-test']=[now]
            try:
                accounts.send_test_email()
                return self.send(200,{'ok':True,'message':'Brevo accepted the test email. Check your sender inbox and spam folder.'})
            except Exception:return self.send(503,{'error':'Brevo did not accept the test email. Check sender and API key configuration.'})
        if path in ('/api/owner/inventory','/api/owner/prices'):
            if not owner_authorized(self.headers.get('Authorization')): return self.send(403,{'error':'Owner access unavailable or denied'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.send(415,{'error':'JSON required'})
            origin=self.headers.get('Origin')
            if origin and urlsplit(origin).netloc!=self.headers.get('Host'): return self.send(403,{'error':'Origin rejected'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=2048: raise ValueError('Invalid size')
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict): raise ValueError('Invalid request')
                with db() as c:
                    if path=='/api/owner/prices':
                        if set(data)!={'id','sale','rental'}: raise ValueError('Invalid price request')
                        update_prices(c,data['id'],data['sale'],data['rental'])
                    else:
                        if set(data)!={'id','quantity'}: raise ValueError('Invalid inventory request')
                        update_inventory(c,data['id'],data['quantity'])
                return self.send(200,{'ok':True})
            except (ValueError,TypeError): return self.send(400,{'error':'Invalid price or quantity, or stock below existing allocations'})
            except Exception: return self.send(503,{'error':'Owner update failed'})
        if path!='/api/test-quotes': return self.send(404,{'error':'Not found; payments disabled'})
        if self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.send(415,{'error':'JSON required'})
        origin=self.headers.get('Origin')
        if origin and urlsplit(origin).netloc!=self.headers.get('Host'): return self.send(403,{'error':'Origin rejected'})
        with MUTEX:
            now=time.monotonic()
            for key in list(RATE):
                RATE[key]=[t for t in RATE[key] if now-t<60]
                if not RATE[key]: del RATE[key]
            key=self.client_address[0]
            if len(RATE[key])>=15: return self.send(429,{'error':'Try again later'})
            RATE[key].append(now)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=8192: return self.send(413,{'error':'Request too large'})
            data=json.loads(self.rfile.read(length))
            with db() as c:
                result=quote(data,current_products(c))
                f=result['fulfilment'];result['fulfilment']=delivery_price(c,f['method'],f['postal_code'] or '',result['mode'])
        except (ValueError,TypeError,OverflowError): return self.send(400,{'error':'Invalid cart or date'})
        except Exception: return self.send(503,{'error':'Pricing unavailable'})
        try:
            ref=secrets.token_urlsafe(18)
            with db() as c:
                execute(c,'INSERT INTO test_quotes VALUES (?,?,?,?,?,?)',(ref,str(time.time()),result['mode'],json.dumps(result['items']),result['subtotal'],result['event_date']))
                execute(c,'INSERT INTO quote_fulfilment VALUES (?,?,?)',(ref,result['fulfilment']['method'],result['fulfilment']['postal_code']))
                execute(c,'INSERT INTO quote_delivery_estimates VALUES (?,?)',(ref,json.dumps(result['fulfilment'])))
                uid=self.pilot_customer_id(c)
                if uid:execute(c,'INSERT INTO customer_quote_links VALUES (?,?)',(ref,uid))
                recipient=execute(c,'SELECT email FROM customers WHERE id=?',(uid,)).fetchone()[0] if uid else None
        except Exception: return self.send(503,{'error':'Database unavailable; quote not saved'})
        email_status='sign_in_required'
        if recipient:
            email_status='not_enabled'
            if os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')=='pilot' and pilot_email_allowed(recipient):
                # Limit private pilot email traffic per account; saving quotes remains independent.
                with MUTEX:
                    key='quote-email:'+uid
                    now=time.monotonic()
                    recent=[t for t in AUTH_RATE.get(key,[]) if now-t<60]
                    allowed=len(recent)<3
                    if allowed:recent.append(now)
                    AUTH_RATE[key]=recent
                if allowed:
                    try:
                        accounts.send_quote_test_email({**result,'reference':ref,'items':[{**i,'size':BY_ID[i['id']]['size']} for i in result['items']]},recipient)
                        email_status='accepted'
                    except Exception:email_status='failed'
                else:email_status='rate_limited'
        return self.send(201,{**result,'reference':ref,'status':'test_quote_not_a_booking','email_status':email_status})
if __name__=='__main__':
    init()
    # One read-only live routing check per process start; no customer records, coordinates or credentials logged.
    from threading import Thread
    def routing_self_check():
        result=private_route_estimate('M6R 2K3',diagnostics=True)
        if result is not None:print('Delivery routing self-check: PASS; valid provider route and server-side pricing',flush=True)
    if os.environ.get('GEOAPIFY_API_KEY') and os.environ.get('DELIVERY_DISPATCH_ADDRESS'):
        Thread(target=routing_self_check,daemon=True).start()
    else:print('Delivery routing self-check: configuration unavailable',flush=True)
    def stripe_self_check():
        try:
            if not stripe_sandbox.enabled():print('Stripe sandbox check: test key unavailable',flush=True);return
            data=stripe_sandbox.api('balance')
            print('Stripe sandbox check: '+('PASS' if data.get('livemode') is False else 'unexpected mode'),flush=True)
        except Exception as exc:print('Stripe sandbox check: '+type(exc).__name__,flush=True)
    def stripe_live_readiness():
        # Read-only account check. Do not create payment intents, sessions, or charges.
        from urllib.request import Request,urlopen
        from urllib.error import HTTPError
        key=os.environ.get('STRIPE_LIVE_SECRET_KEY','').strip()
        if not key.startswith(('sk_live_','rk_live_')):
            print('Stripe live readiness: missing or invalid live key format',flush=True);return
        try:
            req=Request('https://api.stripe.com/v1/account',headers={'Authorization':'Bearer '+key,'Stripe-Version':'2024-06-20'})
            with urlopen(req,timeout=10) as response: account=json.load(response)
            print('Stripe live readiness: authenticated; charges_enabled='+str(account.get('charges_enabled') is True)+'; payouts_enabled='+str(account.get('payouts_enabled') is True)+'; details_submitted='+str(account.get('details_submitted') is True),flush=True)
        except HTTPError as exc:print('Stripe live readiness: HTTP '+str(exc.code),flush=True)
        except Exception as exc:print('Stripe live readiness: '+type(exc).__name__,flush=True)
    print('Card checkout configuration: public_accounts='+str(os.environ.get('CUSTOMER_ACCOUNTS_ENABLED')=='1')+'; email_configured='+str(accounts.email_configured())+'; live_switch='+str(os.environ.get('STRIPE_LIVE_ENABLED')=='1')+'; live_key_configured='+str(stripe_live.enabled())+'; webhook_secret_configured='+str(os.environ.get('STRIPE_LIVE_WEBHOOK_SECRET','').startswith('whsec_')),flush=True)
    Thread(target=stripe_live_readiness,daemon=True).start()
    def reconcile_pickups():
        while True:
            try:
                instant_checkout.reconcile(sys.modules[__name__])
                instant_checkout.deliver_paid_notices(sys.modules[__name__])
            except Exception:print('Instant checkout reconciliation unavailable.',flush=True)
            time.sleep(90)
    Thread(target=reconcile_pickups,daemon=True).start()
    def maintenance():
        while True:
            try:supplier_verify.refresh(sys.modules[__name__])
            except Exception:print('Supplier checks unavailable',flush=True)
            time.sleep(3600)
    def quote_notices():
        while True:
            try:quote_history.deliver(sys.modules[__name__])
            except Exception:print('Custom quote notices unavailable',flush=True)
            time.sleep(60)
    if not LOCAL:
        Thread(target=maintenance,daemon=True).start()
        Thread(target=quote_notices,daemon=True).start()

    def pilot_recovery_check():
        # One explicitly requested recovery attempt per configured nonce, without logging email or tokens.
        nonce=os.environ.get('PILOT_RECOVERY_REQUEST','')
        email=os.environ.get('PILOT_CUSTOMER_EMAIL','').strip()
        if not nonce or not email:return
        try:
            with db() as conn:
                execute(conn,'CREATE TABLE IF NOT EXISTS recovery_diagnostics (request_id TEXT PRIMARY KEY)')
                claimed=execute(conn,'INSERT INTO recovery_diagnostics VALUES (?) ON CONFLICT(request_id) DO NOTHING RETURNING request_id',(nonce,)).fetchone()
                if not claimed:return
                row=execute(conn,'SELECT id FROM customers WHERE email=?',(accounts.normalize_email(email),)).fetchone()
                if not row:
                    print('Pilot recovery check: account not found',flush=True);return
                token=accounts.issue_code(conn,execute,email,'reset')
                purpose='reset'
                if not token:
                    token=accounts.issue_code(conn,execute,email,'verify')
                    purpose='verify'
            if not token:
                print('Pilot recovery check: no recovery code issued',flush=True);return
            accounts.send_code(email,token,purpose)
            print('Pilot recovery check: email accepted by provider; purpose='+purpose,flush=True)
        except Exception as exc:
            print('Pilot recovery check: '+type(exc).__name__+(' HTTP '+str(exc.code) if isinstance(getattr(exc,'code',None),int) else ''),flush=True)
    Thread(target=pilot_recovery_check,daemon=True).start()
    Thread(target=stripe_self_check,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()



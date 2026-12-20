"""Verified customer reviews, private saved carts and approved PDF plan library."""
import base64, binascii, re, secrets, time, json

def init(c,ex):
    ex(c,"CREATE TABLE IF NOT EXISTS shop_reviews (reference TEXT PRIMARY KEY, order_reference TEXT UNIQUE NOT NULL REFERENCES commercial_orders(reference), customer_id TEXT NOT NULL REFERENCES customers(id), display_name TEXT NOT NULL, rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), body TEXT NOT NULL, status TEXT NOT NULL, reason TEXT NOT NULL DEFAULT '', created_at BIGINT NOT NULL)")
    ex(c,"CREATE TABLE IF NOT EXISTS saved_carts (customer_id TEXT PRIMARY KEY REFERENCES customers(id) ON DELETE CASCADE, payload TEXT NOT NULL, updated_at BIGINT NOT NULL)")
    ex(c,"CREATE TABLE IF NOT EXISTS woodworking_plans (id TEXT PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>0), pdf TEXT NOT NULL, published INTEGER NOT NULL CHECK(published IN (0,1)), created_at BIGINT NOT NULL)")
    ex(c,"CREATE TABLE IF NOT EXISTS plan_access (plan_id TEXT NOT NULL REFERENCES woodworking_plans(id), customer_id TEXT NOT NULL REFERENCES customers(id), payment_reference TEXT NOT NULL, created_at BIGINT NOT NULL, PRIMARY KEY(plan_id,customer_id))")

def text(v,n):
    if not isinstance(v,str) or not 1<=len(v.strip())<=n:raise ValueError('Please enter valid details.')
    return v.strip()

def review(c,ex,uid,d):
    ref=text(d.get('order'),80)
    if type(d.get('rating')) is not int or not 1<=d['rating']<=5:raise ValueError('Select a rating from 1 to 5.')
    if not ex(c,"SELECT o.reference FROM commercial_orders o JOIN verified_order_links l ON l.order_reference=o.reference WHERE o.reference=? AND l.customer_id=? AND o.status='completed' AND NOT EXISTS (SELECT 1 FROM instant_pickups i WHERE i.reference=o.reference AND i.status<>'paid')",(ref,uid)).fetchone():raise ValueError('Only verified completed orders can be reviewed.')
    if not ex(c,"INSERT INTO shop_reviews VALUES (?,?,?,?,?,?,'pending','',?) ON CONFLICT(order_reference) DO NOTHING RETURNING reference",('REV-'+secrets.token_hex(10),ref,uid,text(d.get('name'),60),d['rating'],text(d.get('body'),1000),int(time.time()))).fetchone():raise ValueError('A review already exists for this order.')

def reviews(c,ex,owner=False):
    rows=ex(c,"SELECT reference,display_name,rating,body,created_at,status,reason FROM shop_reviews "+("" if owner else "WHERE status='published' ")+"ORDER BY created_at DESC LIMIT 100").fetchall()
    return [dict(zip(('reference','name','rating','body','created_at','status','reason') if owner else ('reference','name','rating','body','created_at'),r if owner else r[:5])) for r in rows]

def moderate(c,ex,d):
    status=d.get('status')
    if status not in ('published','hidden'):raise ValueError('Invalid status.')
    reason='' if status=='published' else text(d.get('reason'),250)
    if not ex(c,'UPDATE shop_reviews SET status=?,reason=? WHERE reference=? RETURNING reference',(status,reason,text(d.get('reference'),80))).fetchone():raise ValueError('Review not found.')

def save_cart(c,ex,uid,d,products,colours):
    if d.get('clear') is True:
        ex(c,'DELETE FROM saved_carts WHERE customer_id=?',(uid,));return
    mode=d.get('mode');items=d.get('items')
    if mode not in ('sale','rental') or not isinstance(items,list) or len(items)>len(products):raise ValueError('Invalid saved cart.')
    result=[];seen=set()
    for i in items:
        pid=i.get('id');qty=i.get('qty');colour=i.get('colour','001')
        if pid not in products or pid in seen or type(qty) is not int or not 1<=qty<=(20 if mode=='rental' else 99999999) or colour not in colours or (mode=='rental' and int(colour)>6):raise ValueError('Invalid saved item.')
        seen.add(pid);result.append(dict(id=pid,qty=qty,colour=colour))
    ex(c,'INSERT INTO saved_carts VALUES (?,?,?) ON CONFLICT(customer_id) DO UPDATE SET payload=excluded.payload,updated_at=excluded.updated_at',(uid,json.dumps(dict(mode=mode,items=result)),int(time.time())))

def get_cart(c,ex,uid,products):
    row=ex(c,'SELECT payload,updated_at FROM saved_carts WHERE customer_id=?',(uid,)).fetchone()
    if not row:return None
    d=json.loads(row[0]);d['items']=[i for i in d['items'] if i['id'] in products];d['updated_at']=row[1];return d

def add_plan(c,ex,d):
    title=text(d.get('title'),120);description=text(d.get('description'),1500);price=d.get('price')
    if type(price) is not int or not 1<=price<=1000000:raise ValueError('Enter a valid CAD price.')
    pdf=d.get('pdf')
    if not isinstance(pdf,str) or len(pdf)>2800000:raise ValueError('PDF must be under 2 MB.')
    try:raw=base64.b64decode(pdf,validate=True)
    except (ValueError,binascii.Error):raise ValueError('Invalid PDF.')
    if not raw.startswith(b'%PDF-') or len(raw)>2000000 or b'%%EOF' not in raw[-1024:]:raise ValueError('Upload a completed PDF under 2 MB.')
    ident='PLAN-'+secrets.token_hex(10)
    ex(c,'INSERT INTO woodworking_plans VALUES (?,?,?,?,?,0,?)',(ident,title,description,price,pdf,int(time.time())))
    return ident

def plan_list(c,ex,owner=False,uid=None):
    if uid:
        rows=ex(c,'SELECT p.id,p.title,p.description,p.price,p.published FROM woodworking_plans p JOIN plan_access a ON a.plan_id=p.id WHERE a.customer_id=? ORDER BY p.created_at DESC',(uid,)).fetchall()
    else:rows=ex(c,'SELECT id,title,description,price,published FROM woodworking_plans '+('' if owner else 'WHERE published=1 ')+'ORDER BY created_at DESC LIMIT 100').fetchall()
    return [dict(zip(('id','title','description','price','published'),r)) for r in rows]

def publish(c,ex,d):
    if type(d.get('published')) is not bool:raise ValueError('Confirm publication.')
    if not ex(c,'UPDATE woodworking_plans SET published=? WHERE id=? RETURNING id',(int(d['published']),text(d.get('id'),80))).fetchone():raise ValueError('Plan not found.')

def grant(c,ex,d):
    import accounts
    plan=text(d.get('id'),80);email=accounts.normalize_email(d.get('email'));payment=text(d.get('payment_reference'),150)
    row=ex(c,'SELECT c.id FROM customers c JOIN customer_verified v ON v.customer_id=c.id WHERE c.email=?',(email,)).fetchone()
    if not row or not ex(c,'SELECT id FROM woodworking_plans WHERE id=? AND published=1',(plan,)).fetchone():raise ValueError('Published plan and verified customer required.')
    ex(c,'INSERT INTO plan_access VALUES (?,?,?,?) ON CONFLICT(plan_id,customer_id) DO NOTHING',(plan,row[0],payment,int(time.time())))

def plan_pdf(c,ex,ident,uid=None,owner=False):
    row=ex(c,'SELECT p.pdf FROM woodworking_plans p WHERE p.id=?'+('' if owner else ' AND EXISTS (SELECT 1 FROM plan_access a WHERE a.plan_id=p.id AND a.customer_id=?)'),(ident,) if owner else (ident,uid)).fetchone()
    return base64.b64decode(row[0]) if row else None

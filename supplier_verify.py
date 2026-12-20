"""Conservative scheduled checks of fixed supplier product URLs; never guess prices."""
import json, re, time
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

class Structured(HTMLParser):
    def __init__(self):
        super().__init__(); self.active=False; self.buf=[]; self.docs=[]
    def handle_starttag(self,tag,attrs):
        if tag=='script' and dict(attrs).get('type')=='application/ld+json':self.active=True;self.buf=[]
    def handle_data(self,data):
        if self.active:self.buf.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self.active:
            self.active=False
            try:self.docs.append(json.loads(''.join(self.buf)))
            except ValueError:pass

def walk(obj):
    if isinstance(obj,list):
        for x in obj:yield from walk(x)
    elif isinstance(obj,dict):
        if obj.get('@type')=='Product' or isinstance(obj.get('@type'),list) and 'Product' in obj['@type']:yield obj
        for v in obj.values():yield from walk(v)

def extract(html,url):
    # The product identifier must match the exact retail listing, not merely a
    # name search or generic category page. No aggregate/multi-variant prices.
    match=re.search(r'(?:/|-)(\d{7,})(?:/)?$',urlsplit(url).path)
    if not match:raise ValueError('No exact supplier product identifier')
    ident=match.group(1); parser=Structured();parser.feed(html)
    candidates=[]
    for doc in parser.docs:
        for p in walk(doc):
            if not any(str(p.get(k,''))==ident for k in ('sku','productID','mpn')):continue
            offers=p.get('offers')
            if isinstance(offers,list):
                if len(offers)!=1:continue
                offers=offers[0]
            if not isinstance(offers,dict) or offers.get('@type')!='Offer' or offers.get('priceCurrency')!='CAD':continue
            if str(offers.get('availability','')).split('/')[-1]!='InStock':continue
            try:
                d=Decimal(str(offers['price']))*100
                if d.is_finite() and d==d.to_integral_value() and 0<d<=1000000:candidates.append(int(d))
            except (InvalidOperation,KeyError,ValueError):continue
    if len(set(candidates))!=1:raise ValueError('Exact CAD in-stock offer could not be verified')
    return candidates[0]

def check(url):
    if not re.search(r'(?:/|-)\d{7,}/?$',urlsplit(url).path):raise ValueError('Manual verification required')
    req=Request(url,headers={'User-Agent':'TdotBackdrops supplier price checker (business price verification)','Accept':'text/html'})
    with urlopen(req,timeout=8) as response:
        if urlsplit(response.geturl()).hostname!=urlsplit(url).hostname or urlsplit(response.geturl()).path.rstrip('/')!=urlsplit(url).path.rstrip('/'):raise ValueError('Listing redirected')
        raw=response.read(2000001)
        if len(raw)>2000000:raise ValueError('Listing too large')
    return extract(raw.decode('utf-8',errors='replace'),url)

def init(c,execute):
    execute(c,'CREATE TABLE IF NOT EXISTS supplier_checks (id TEXT PRIMARY KEY, checked_at BIGINT NOT NULL, status TEXT NOT NULL, cents INTEGER)')

def refresh(app):
    import custom_quote
    for key,(_,url,_) in custom_quote.SOURCES.items():
        now=int(time.time())
        with app.db() as c:
            claimed=app.execute(c,"INSERT INTO supplier_checks VALUES (?,?,'checking',NULL) ON CONFLICT(id) DO UPDATE SET checked_at=excluded.checked_at,status='checking' WHERE supplier_checks.checked_at<? RETURNING id",(key,now,now-86400)).fetchone()
        if not claimed:continue
        try:price=check(url);status='verified'
        except Exception:price=None;status='unverified'
        with app.db() as c:
            app.execute(c,'UPDATE supplier_checks SET checked_at=?,status=?,cents=? WHERE id=?',(int(time.time()),status,price,key))
            if price is not None:
                app.execute(c,'UPDATE custom_design_rates SET unit_cents=CASE WHEN unit_cents<? THEN ? ELSE unit_cents END WHERE id=?',(price,price,key))

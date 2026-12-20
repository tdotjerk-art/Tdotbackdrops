"""Live checkout primitives. Creation disabled until explicit launch configuration."""
import os,json,re
from urllib.request import Request,urlopen
from urllib.parse import urlencode,urlsplit
def enabled():
    return os.environ.get('STRIPE_LIVE_SECRET_KEY','').strip().startswith(('sk_live_','rk_live_'))
def api(path,params=None,idempotency=None):
    key=os.environ.get('STRIPE_LIVE_SECRET_KEY','').strip()
    if not enabled():raise ValueError('Stripe live unavailable')
    req=Request('https://api.stripe.com/v1/'+path,data=urlencode(params).encode() if params is not None else None,headers={'Authorization':'Bearer '+key,'Stripe-Version':'2024-06-20'})
    if idempotency:req.add_header('Idempotency-Key',idempotency)
    with urlopen(req,timeout=10) as r:return json.load(r)
def launch_enabled():
    return enabled() and os.environ.get('STRIPE_LIVE_ENABLED')=='1' and os.environ.get('STRIPE_LIVE_WEBHOOK_SECRET','').startswith('whsec_')
def amount(order):
    if order['status']!='confirmed' or order['balance']<=0:raise ValueError('Confirmed unpaid order required')
    q=order['quotation']
    deposit=(q['subtotal']+1)//2
    target=order['total'] if q['mode']=='sale' or q.get('instant_pickup') or order['paid']+order.get('card_refunded',0)>=deposit else deposit
    cents=min(order['balance'],max(0,target-order['paid']-order.get('card_refunded',0)))
    if cents<50 or cents>99999999:raise ValueError('No eligible deposit or purchase balance')
    return cents
def create(order,origin,idempotency=None,instant_expiry=None):
    if not launch_enabled():raise ValueError('Live checkout not enabled')
    cents=amount(order)
    ref=order['reference']
    params={'mode':'payment','payment_method_types[0]':'card','line_items[0][price_data][currency]':'cad','line_items[0][price_data][product_data][name]':'T Dot Backdrops '+('rental payment' if order['quotation']['mode']=='rental' else 'purchase'),'line_items[0][price_data][unit_amount]':cents,'line_items[0][quantity]':1,'customer_email':order['email'],'client_reference_id':ref,'metadata[order_reference]':ref,'success_url':origin+'/account?stripe_live_session={CHECKOUT_SESSION_ID}','cancel_url':origin+'/account?stripe_live_cancel=1'}
    if instant_expiry is not None:
        params['expires_at']=instant_expiry
        params['payment_intent_data[receipt_email]']=order['email']
        params['adaptive_pricing[enabled]']='false'
        params['success_url']=origin+'/?pickup_payment={CHECKOUT_SESSION_ID}#cart'
        params['cancel_url']=origin+'/?pickup_unpaid=1#cart'
    d=api('checkout/sessions',params,idempotency=idempotency)
    url=d.get('url','');sid=d.get('id','')
    if d.get('livemode') is not True or urlsplit(url).scheme!='https' or urlsplit(url).hostname!='checkout.stripe.com' or not re.fullmatch(r'cs_live_[A-Za-z0-9_]+',sid):raise ValueError('Invalid live session')
    return sid,url,cents
def verify(sid,ref,cents):
    if not isinstance(sid,str) or not re.fullmatch(r'cs_live_[A-Za-z0-9_]+',sid):raise ValueError('Invalid session')
    d=api('checkout/sessions/'+sid)
    if d.get('id')!=sid or d.get('livemode') is not True or d.get('client_reference_id')!=ref or d.get('metadata',{}).get('order_reference')!=ref or d.get('amount_total')!=cents or d.get('currency')!='cad':raise ValueError('Payment details mismatch')
    if d.get('payment_status')=='paid' and d.get('status')=='complete':return 'paid'
    if d.get('status')=='expired':return 'expired'
    return 'pending'

def resume(sid,ref,cents):
    status=verify(sid,ref,cents)
    if status!='pending':return status,None
    d=api('checkout/sessions/'+sid)
    url=d.get('url') or ''
    if d.get('status')!='open' or urlsplit(url).scheme!='https' or urlsplit(url).hostname!='checkout.stripe.com':raise ValueError('Existing checkout is not available')
    return status,url

def webhook_event(raw,header,now=None):
    import hmac,hashlib,time
    key=os.environ.get('STRIPE_LIVE_WEBHOOK_SECRET','')
    if not enabled() or not key.startswith('whsec_'):raise ValueError('Webhook not configured')
    parts=[p.split('=',1) for p in (header or '').split(',') if '=' in p]
    stamps=[v for k,v in parts if k=='t']
    if len(stamps)!=1 or not stamps[0].isdigit():raise ValueError('Invalid timestamp')
    stamp=int(stamps[0])
    if abs((time.time() if now is None else now)-stamp)>300:raise ValueError('Expired signature')
    expected=hmac.new(key.encode(),stamps[0].encode()+b'.'+raw,hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected,v) for k,v in parts if k=='v1'):raise ValueError('Invalid signature')
    event=json.loads(raw)
    if event.get('livemode') is not True:raise ValueError('Not live event')
    return event


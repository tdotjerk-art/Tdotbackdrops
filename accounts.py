import hashlib, hmac, secrets, re, time, os, json
from html import escape
from urllib.request import Request, urlopen
from datetime import datetime, timezone
def init_accounts(c,execute):
    execute(c,'CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at BIGINT NOT NULL)')
    execute(c,'CREATE TABLE IF NOT EXISTS customer_sessions (digest TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(id) ON DELETE CASCADE, expires BIGINT NOT NULL)')
    execute(c,'CREATE INDEX IF NOT EXISTS customer_session_expiry ON customer_sessions(expires)')
    execute(c,'CREATE TABLE IF NOT EXISTS customer_verified (customer_id TEXT PRIMARY KEY REFERENCES customers(id) ON DELETE CASCADE)')
    execute(c,'CREATE TABLE IF NOT EXISTS customer_codes (digest TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(id) ON DELETE CASCADE, purpose TEXT NOT NULL, expires BIGINT NOT NULL)')
def normalize_email(email):
    if not isinstance(email,str): raise ValueError('Invalid email')
    email=email.strip().lower()
    if len(email)>254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise ValueError('Invalid email')
    return email
def password_hash(password):
    if not isinstance(password,str) or not 12<=len(password)<=128 or len(password.encode())>512: raise ValueError('Use 12–128 characters')
    salt=secrets.token_bytes(16)
    return salt.hex()+':'+hashlib.scrypt(password.encode(),salt=salt,n=32768,r=8,p=1,maxmem=67108864).hex()
def password_matches(password,stored):
    if not isinstance(password,str) or not 12<=len(password)<=128 or len(password.encode())>512:return False
    salt,expected=stored.split(':')
    actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=32768,r=8,p=1,maxmem=67108864).hex()
    return hmac.compare_digest(actual,expected)
def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()
def register(c,execute,email,password):
    email=normalize_email(email); hashed=password_hash(password); uid=secrets.token_urlsafe(24)
    execute(c,'INSERT INTO customers VALUES (?,?,?,?) ON CONFLICT(email) DO NOTHING',(uid,email,hashed,int(time.time())))
    return issue_code(c,execute,email,'verify')
def login(c,execute,email,password):
    email=normalize_email(email)
    execute(c,'UPDATE customers SET email=email WHERE email=?',(email,))
    row=execute(c,'SELECT id,password_hash FROM customers WHERE email=?',(email,)).fetchone()
    dummy='00'*16+':'+'00'*64
    valid=password_matches(password,row[1] if row else dummy)
    if not row or not valid:return None
    if not execute(c,'SELECT customer_id FROM customer_verified WHERE customer_id=?',(row[0],)).fetchone():return None
    token=secrets.token_urlsafe(32);now=int(time.time())
    execute(c,'DELETE FROM customer_sessions WHERE expires<=?',(now,))
    execute(c,'INSERT INTO customer_sessions VALUES (?,?,?)',(digest(token),row[0],now+86400))
    return token
def session_customer(c,execute,token):
    if not isinstance(token,str) or not 20<=len(token)<=128:return None
    row=execute(c,'SELECT customers.email FROM customer_sessions JOIN customers ON customers.id=customer_sessions.customer_id WHERE digest=? AND expires>?',(digest(token),int(time.time()))).fetchone()
    return row[0] if row else None
def logout(c,execute,token):
    if isinstance(token,str) and 20<=len(token)<=128:execute(c,'DELETE FROM customer_sessions WHERE digest=?',(digest(token),))

def issue_code(c,execute,email,purpose):
    email=normalize_email(email)
    execute(c,'UPDATE customers SET email=email WHERE email=?',(email,))
    row=execute(c,'SELECT id FROM customers WHERE email=?',(email,)).fetchone()
    if not row:return None
    verified=execute(c,'SELECT customer_id FROM customer_verified WHERE customer_id=?',(row[0],)).fetchone()
    if (purpose=='verify' and verified) or (purpose=='reset' and not verified):return None
    token=secrets.token_urlsafe(32)
    now=int(time.time())
    execute(c,'DELETE FROM customer_codes WHERE expires<=?',(now,))
    execute(c,'INSERT INTO customer_codes VALUES (?,?,?,?)',(digest(token),row[0],purpose,now+1800))
    return token
def redeem_code(c,execute,token,purpose,password=None):
    if not isinstance(token,str) or not 20<=len(token)<=128:raise ValueError('Invalid or expired code')
    if purpose not in ('verify','reset'):raise ValueError('Invalid purpose')
    hashed=password_hash(password)
    candidate=execute(c,'SELECT customer_id FROM customer_codes WHERE digest=? AND purpose=? AND expires>?',(digest(token),purpose,int(time.time()))).fetchone()
    if not candidate:raise ValueError('Invalid or expired code')
    execute(c,'UPDATE customers SET email=email WHERE id=?',(candidate[0],))
    row=execute(c,'DELETE FROM customer_codes WHERE digest=? AND purpose=? AND expires>? RETURNING customer_id',(digest(token),purpose,int(time.time()))).fetchone()
    if not row:raise ValueError('Invalid or expired code')
    uid=row[0]
    if purpose=='verify':
        if execute(c,'SELECT customer_id FROM customer_verified WHERE customer_id=?',(uid,)).fetchone():raise ValueError('Already verified')
        execute(c,'INSERT INTO customer_verified VALUES (?)',(uid,))
    execute(c,'UPDATE customers SET password_hash=? WHERE id=?',(hashed,uid))
    execute(c,'DELETE FROM customer_sessions WHERE customer_id=?',(uid,))
    execute(c,'DELETE FROM customer_codes WHERE customer_id=?',(uid,))
def email_configured():
    return bool(os.environ.get('BREVO_API_KEY') and os.environ.get('BREVO_SENDER_EMAIL') and os.environ.get('PUBLIC_ORIGIN','').startswith('https://'))
def send_code(email,token,purpose):
    if not token:return
    if not email_configured():raise RuntimeError('Email not configured')
    origin=os.environ['PUBLIC_ORIGIN'].rstrip('/')
    payload={'sender':{'name':'Tdot Backdrops','email':normalize_email(os.environ['BREVO_SENDER_EMAIL'])},'to':[{'email':normalize_email(email)}],'subject':'Tdot Backdrops — '+('Verify your email' if purpose=='verify' else 'Reset your password'),'textContent':'Open this link to set your password: '+origin+'/account#'+purpose+'='+token+'\nThis link expires in 30 minutes. If you did not request it, ignore this email.'}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def send_test_email():
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    payload={'sender':{'name':'Tdot Backdrops','email':sender},'to':[{'email':sender}],'subject':'Tdot Backdrops — Email connection test','textContent':'Your Tdot Backdrops website successfully requested this test email. No customer account or booking was created.'}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def reservation_email_text(reservation):
    cancelled=reservation['status']=='cancelled'
    title='Cancellation confirmation' if cancelled else 'Reservation confirmation'
    lines=['TEST ONLY — '+title,'T Dot Backdrops','Reference: '+reservation['reference'],'Event date: '+reservation['event_date'],'Status: '+reservation['status']]
    for item in reservation['items']:
        lines.append(item['name']+' | Quantity: '+str(item['qty'])+' | Colour: '+item['colour_name']+' | CAD $'+format(item['unit']/100,'.2f')+' per unit')
    lines.extend(['Rental subtotal: CAD $'+format(reservation['subtotal']/100,'.2f')+' before tax','Pickup or delivery: not arranged; requires separate confirmation.','Cancellation: owner dashboard test controls only.','Contact: '+normalize_email(os.environ['BREVO_SENDER_EMAIL']),'This is a private test; no real booking, payment or customer notification was made.'])
    return '[TEST] T Dot Backdrops — '+title, '\n'.join(lines)

def reservation_email_html(reservation):
    subject,body=reservation_email_text(reservation)
    rows=''.join('<tr><td style="padding:10px;border-bottom:1px solid #ddd">'+escape(line)+'</td></tr>' for line in body.splitlines()[2:-1])
    return '<html><body style="margin:0;background:#f4f1eb;font-family:Arial,sans-serif;color:#272727"><table role="presentation" width="100%" cellpadding="18"><tr><td align="center"><table role="presentation" width="100%" style="max-width:600px;background:white"><tr><td style="background:#21483f;color:white;padding:24px;font-size:23px;font-weight:bold">T DOT BACKDROPS</td></tr><tr><td style="padding:22px"><h2>'+escape(subject)+'</h2><table width="100%" style="border-collapse:collapse">'+rows+'</table><p style="background:#eee;padding:12px">'+escape(body.splitlines()[-1])+'</p></td></tr></table></td></tr></table></body></html>'

def send_reservation_test_email(reservation):
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    subject,body=reservation_email_text(reservation)
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':sender}],'subject':subject,'textContent':body,'htmlContent':reservation_email_html(reservation)}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def send_quote_test_email(quotation,recipient):
    # Private pilot: never send quotation mail to arbitrary addresses.
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    if normalize_email(recipient)!=sender:raise ValueError('Private test recipient only')
    subject='[TEST] T Dot Backdrops — '+('Purchase' if quotation['mode']=='sale' else 'Rental')+' quotation confirmation'
    lines=['Your quotation has been saved.','Reference: '+quotation['reference'],'Type: '+('Purchase' if quotation['mode']=='sale' else 'Rental'),'Event date: '+(quotation['event_date'] or 'Not selected')]
    for item in quotation['items']:
        fee=(0 if item['colour']=='001' else (5999 if quotation['mode']=='sale' else 1999))
        lines.append(item['name']+' | '+item.get('size','')+' | '+item['colour_name']+' | Quantity: '+str(item['qty'])+' | Base CAD $'+format((item['unit']-fee)/100,'.2f')+' + colour CAD $'+format(fee/100,'.2f')+' per unit | Line total CAD $'+format(item['qty']*item['unit']/100,'.2f'))
    lines.extend(['Estimated subtotal: CAD $'+format(quotation['subtotal']/100,'.2f')+' before tax','Grab & Go or delivery: '+('Grab & Go' if quotation.get('fulfilment',{}).get('method')=='pickup' else quotation.get('fulfilment',{}).get('method','undecided'))+(' to '+quotation['fulfilment']['postal_code'] if quotation.get('fulfilment',{}).get('postal_code') else '')+'. Fees and arrangements require separate confirmation.','My account: '+os.environ['PUBLIC_ORIGIN'].rstrip('/')+'/account','Contact: '+sender,'Business notification: this signed-in test quotation has been saved for review.','TEST ONLY — No booking, paid order or payment was made.'])
    if quotation['mode']=='rental':lines.insert(-1,'Estimated reservation deposit: CAD ;border-bottom:1px solid #ded5c7">'+escape(line)+'</td></tr>' for line in lines[:-1])
    html='<html><body style="background:#f4f1eb;font-family:Arial,sans-serif;color:#272727"><table role="presentation" width="100%" cellpadding="16"><tr><td align="center"><table role="presentation" width="100%" style="max-width:600px;background:white"><tr><td style="background:#21483f;color:white;font-size:22px;padding:24px;font-weight:bold">T DOT BACKDROPS</td></tr><tr><td style="padding:20px"><h2>Quotation confirmation</h2><table width="100%" style="border-collapse:collapse">'+rows+'</table><p><a href="'+escape(os.environ['PUBLIC_ORIGIN'].rstrip('/')+'/account',quote=True)+'" style="color:#21483f">View my account</a></p><p style="background:#eee;padding:12px">'+escape(lines[-1])+'</p></td></tr></table></td></tr></table></body></html>'
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':sender}],'subject':subject,'textContent':'\n'.join(lines),'htmlContent':html}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def send_commercial_notice(r):
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    q=r['quotation']
    f=q['fulfilment']
    pickup=q.get('pickup_preference')
    lines=['New customer quotation request: '+r['reference'],'Name: '+r['name'],'Email: '+r['email'],'Type: '+q['mode'],'Event date: '+(q['event_date'] or 'Not selected')]
    lines.extend(i['name']+' x '+str(i['qty'])+' | '+i['colour_name'] for i in q['items'])
    lines.extend(['Estimated subtotal CAD $'+format(q['subtotal']/100,'.2f'),'Fulfilment: '+f['method']+' '+(f['postal_code'] or ''),'Estimated delivery: '+('CAD $'+format(f['delivery_fee']/100,'.2f') if f['delivery_fee'] is not None else 'To be quoted'),'Pickup preference: '+(pickup['date']+' '+pickup['window'] if pickup else 'Not scheduled'),'Review in your owner dashboard. Not a confirmed booking or order.'])
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':sender}],'subject':'New quotation request — '+r['reference'],'textContent':'\n'.join(lines)}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def send_order_invoice(order):
    import base64
    from order_invoice import invoice_pdf
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    recipient=normalize_email(order['email'])
    text='T Dot Backdrops invoice '+order['reference']+'\nOrder status: '+order['status']+'\nTotal CAD $'+format(order['total']/100,'.2f')+'\nNet payments CAD $'+format(order['paid']/100,'.2f')+'\nBalance CAD $'+format(order['balance']/100,'.2f')+'\nPlease see attached invoice. No online payment has been taken. Contact '+sender+' to arrange payment using the agreed method and confirm pickup or delivery. Do not send card or bank details by email.'
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':recipient}],'subject':'T Dot Backdrops invoice '+order['reference'],'textContent':text,'attachment':[{'content':base64.b64encode(invoice_pdf(order)).decode('ascii'),'name':order['reference']+'.pdf'}]}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email request failed')
+format(((quotation['subtotal']+1)//2)/100,'.2f')+'; separate refundable damage deposit from CAD $100.00. Final terms require confirmation.')
    rows=''.join('<tr><td style="padding:12px;border-bottom:1px solid #ded5c7">'+escape(line)+'</td></tr>' for line in lines[:-1])
    html='<html><body style="background:#f4f1eb;font-family:Arial,sans-serif;color:#272727"><table role="presentation" width="100%" cellpadding="16"><tr><td align="center"><table role="presentation" width="100%" style="max-width:600px;background:white"><tr><td style="background:#21483f;color:white;font-size:22px;padding:24px;font-weight:bold">T DOT BACKDROPS</td></tr><tr><td style="padding:20px"><h2>Quotation confirmation</h2><table width="100%" style="border-collapse:collapse">'+rows+'</table><p><a href="'+escape(os.environ['PUBLIC_ORIGIN'].rstrip('/')+'/account',quote=True)+'" style="color:#21483f">View my account</a></p><p style="background:#eee;padding:12px">'+escape(lines[-1])+'</p></td></tr></table></td></tr></table></body></html>'
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':sender}],'subject':subject,'textContent':'\n'.join(lines),'htmlContent':html}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def send_commercial_notice(r):
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    q=r['quotation']
    f=q['fulfilment']
    pickup=q.get('pickup_preference')
    lines=['New customer quotation request: '+r['reference'],'Name: '+r['name'],'Email: '+r['email'],'Type: '+q['mode'],'Event date: '+(q['event_date'] or 'Not selected')]
    lines.extend(i['name']+' x '+str(i['qty'])+' | '+i['colour_name'] for i in q['items'])
    lines.extend(['Estimated subtotal CAD $'+format(q['subtotal']/100,'.2f'),'Fulfilment: '+f['method']+' '+(f['postal_code'] or ''),'Estimated delivery: '+('CAD $'+format(f['delivery_fee']/100,'.2f') if f['delivery_fee'] is not None else 'To be quoted'),'Pickup preference: '+(pickup['date']+' '+pickup['window'] if pickup else 'Not scheduled'),'Review in your owner dashboard. Not a confirmed booking or order.'])
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':sender}],'subject':'New quotation request — '+r['reference'],'textContent':'\n'.join(lines)}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email delivery request failed')

def send_order_invoice(order):
    import base64
    from order_invoice import invoice_pdf
    if not email_configured():raise RuntimeError('Email not configured')
    sender=normalize_email(os.environ['BREVO_SENDER_EMAIL'])
    recipient=normalize_email(order['email'])
    text='T Dot Backdrops invoice '+order['reference']+'\nOrder status: '+order['status']+'\nTotal CAD $'+format(order['total']/100,'.2f')+'\nNet payments CAD $'+format(order['paid']/100,'.2f')+'\nBalance CAD $'+format(order['balance']/100,'.2f')+'\nPlease see attached invoice. No online payment has been taken. Contact '+sender+' to arrange payment using the agreed method and confirm pickup or delivery. Do not send card or bank details by email.'
    payload={'sender':{'name':'T Dot Backdrops','email':sender},'to':[{'email':recipient}],'subject':'T Dot Backdrops invoice '+order['reference'],'textContent':text,'attachment':[{'content':base64.b64encode(invoice_pdf(order)).decode('ascii'),'name':order['reference']+'.pdf'}]}
    req=Request('https://api.brevo.com/v3/smtp/email',data=json.dumps(payload).encode(),headers={'api-key':os.environ['BREVO_API_KEY'],'Content-Type':'application/json','Accept':'application/json'},method='POST')
    with urlopen(req,timeout=10) as response:
        if response.status!=201:raise RuntimeError('Email request failed')

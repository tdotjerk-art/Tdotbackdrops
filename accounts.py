import hashlib, hmac, secrets, re, time
from datetime import datetime, timezone
def init_accounts(c,execute):
    execute(c,'CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at BIGINT NOT NULL)')
    execute(c,'CREATE TABLE IF NOT EXISTS customer_sessions (digest TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(id) ON DELETE CASCADE, expires BIGINT NOT NULL)')
    execute(c,'CREATE INDEX IF NOT EXISTS customer_session_expiry ON customer_sessions(expires)')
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
    # Same response for existing and new accounts; no automatic login.
def login(c,execute,email,password):
    email=normalize_email(email)
    row=execute(c,'SELECT id,password_hash FROM customers WHERE email=?',(email,)).fetchone()
    dummy='00'*16+':'+'00'*64
    valid=password_matches(password,row[1] if row else dummy)
    if not row or not valid:return None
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

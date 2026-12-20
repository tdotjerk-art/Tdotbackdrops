"""Owner-only operating records and conservative cash reporting."""
import time,secrets,json
from datetime import date,datetime,timedelta
from zoneinfo import ZoneInfo
STAGES=('awaiting_payment','scheduled','in_production','finishing','ready','out_for_delivery','collected','returned')
def init(c,ex):
    ex(c,'CREATE TABLE IF NOT EXISTS order_progress (reference TEXT PRIMARY KEY REFERENCES commercial_orders(reference),stage TEXT NOT NULL,updated_at BIGINT NOT NULL)')
    ex(c,'CREATE TABLE IF NOT EXISTS business_expenses (reference TEXT PRIMARY KEY,expense_date TEXT NOT NULL,category TEXT NOT NULL,description TEXT NOT NULL,amount BIGINT NOT NULL CHECK(amount>0))')
def progress(c,ex,ref):
    row=ex(c,'SELECT stage,updated_at FROM order_progress WHERE reference=?',(ref,)).fetchone()
    return dict(stage=row[0],updated_at=row[1]) if row else None
def set_progress(c,ex,data):
    if not isinstance(data,dict) or data.get('stage') not in STAGES:raise ValueError('Choose a production stage')
    ref=data.get('reference')
    if not ex(c,"SELECT reference FROM commercial_orders WHERE reference=? AND status='confirmed' AND NOT EXISTS (SELECT 1 FROM instant_pickups WHERE reference=? AND status<>'paid')",(ref,ref)).fetchone():raise ValueError('Active order not found')
    ex(c,'INSERT INTO order_progress VALUES (?,?,?) ON CONFLICT(reference) DO UPDATE SET stage=excluded.stage,updated_at=excluded.updated_at',(ref,data['stage'],int(time.time())))
def expense(c,ex,d):
    if not isinstance(d,dict):raise ValueError('Invalid expense')
    day=date.fromisoformat(d.get('date','')); desc=d.get('description',''); category=d.get('category'); amount=d.get('amount'); key=d.get('key')
    if category not in ('materials','labour','delivery','rent','utilities','processing','other') or not isinstance(desc,str) or not 1<=len(desc.strip())<=200 or type(amount) is not int or not 0<amount<=100000000 or not isinstance(key,str) or not 16<=len(key)<=80:raise ValueError('Enter valid expense details')
    if day>datetime.now(ZoneInfo('America/Toronto')).date():raise ValueError('Expense date cannot be in the future')
    ex(c,'INSERT INTO business_expenses VALUES (?,?,?,?,?) ON CONFLICT(reference) DO NOTHING',(key,day.isoformat(),category,desc.strip(),amount))
def finances(c,ex):
    # Lifetime records; paid revenue excludes taxes and deposits. Partial payments
    # and refunds are conservatively applied against revenue only after non-revenue portions.
    rows=ex(c,"SELECT o.reference,o.snapshot,o.total,o.tax,o.status FROM commercial_orders o WHERE NOT EXISTS (SELECT 1 FROM instant_pickups i WHERE i.reference=o.reference AND i.status<>'paid')").fetchall()
    sales=rentals=receipts=refunds=deposit=0
    for ref,snapshot,total,tax,status in rows:
        q=json.loads(snapshot).get('quotation',{}); damage=int(q.get('damage_deposit') or 0)
        received=int(ex(c,'SELECT COALESCE(SUM(amount),0) FROM manual_payments WHERE order_reference=?',(ref,)).fetchone()[0])
        refunded=int(ex(c,'SELECT COALESCE(SUM(amount),0) FROM manual_refunds WHERE order_reference=?',(ref,)).fetchone()[0])
        receipts+=received;refunds+=refunded
        net=max(0,received-refunded); deposit+=min(net,damage)
        earned=max(0,min(total-tax-damage,net-tax-damage))
        if q.get('mode')=='rental':rentals+=earned
        else:sales+=earned
    expenses=int(ex(c,'SELECT COALESCE(SUM(amount),0) FROM business_expenses').fetchone()[0])
    recent=ex(c,'SELECT reference,expense_date,category,description,amount FROM business_expenses ORDER BY expense_date DESC,reference DESC LIMIT 100').fetchall()
    return dict(sales=sales,rentals=rentals,receipts=receipts,refunds=refunds,deposit=deposit,expenses=expenses,net=sales+rentals-expenses,records=[dict(zip(('reference','date','category','description','amount'),r)) for r in recent])

"""Private business records of custom estimator usage, not payments."""
import json
import math
import secrets
import time

KINDS={'arch','open_arch','panel','plinth','bar','cubby','layered_arch','learning_tower','other'}
EVENTS={'estimated','needs_review','review_email_opened','estimate_email_opened','copied'}

def init(c,execute):
    execute(c,'CREATE TABLE IF NOT EXISTS custom_quote_history (reference TEXT PRIMARY KEY, created_at BIGINT NOT NULL, event TEXT NOT NULL, customer_id TEXT REFERENCES customers(id) ON DELETE SET NULL, project TEXT NOT NULL, estimate TEXT, estimate_reference TEXT)')
    execute(c,'CREATE INDEX IF NOT EXISTS custom_quote_history_created ON custom_quote_history(created_at DESC, reference DESC)')

def project(data):
    # Never retain arbitrary payloads, credentials, photos, or free-text input.
    if not isinstance(data,dict):return {}
    out={}
    for key,allowed in [('kind',KINDS),('complexity',{'simple','detailed'}),('finish',{'raw','white','custom'})]:
        v=data.get(key)
        if isinstance(v,str) and v in allowed:out[key]=v
    for key in ('width','height','depth','quantity','sections','opening_width'):
        v=data.get(key)
        if type(v) in (float,int) and 0<v<=1e15 and math.isfinite(v):out[key]=v
    if out.get('kind') in ('arch','open_arch','panel'):out.pop('depth',None)
    if out.get('kind')!='cubby':out.pop('sections',None)
    return out

def record(c,execute,data,event,customer_id=None,result=None):
    assert event in EVENTS
    reference='CQ-'+secrets.token_hex(12).upper()
    related=data.get('estimate_reference') if isinstance(data,dict) else None
    # Only associate an actual generated estimate, not arbitrary user input.
    if not isinstance(related,str) or len(related)!=27 or not execute(c,"SELECT reference FROM custom_quote_history WHERE reference=? AND event='estimated' AND (customer_id IS NULL OR customer_id=?)",(related,customer_id)).fetchone():related=None
    execute(c,'INSERT INTO custom_quote_history (reference,created_at,event,customer_id,project,estimate,estimate_reference) VALUES (?,?,?,?,?,?,?)',
            (reference,int(time.time()),event,customer_id,json.dumps(project(data)),json.dumps(result,allow_nan=False) if result is not None else None,related))
    return reference

def report(c,execute,offset=0):
    if not 0<=offset<=1000000:raise ValueError('Invalid offset')
    total=execute(c,'SELECT COUNT(*) FROM custom_quote_history').fetchone()[0]
    rows=execute(c,'SELECT h.reference,h.created_at,h.event,h.project,h.estimate,h.estimate_reference,u.email FROM custom_quote_history h LEFT JOIN customers u ON h.customer_id=u.id ORDER BY h.created_at DESC,h.reference DESC LIMIT 50 OFFSET ?',(offset,)).fetchall()
    return {'total':total,'offset':offset,'records':[dict(reference=r[0],created_at=r[1],event=r[2],project=json.loads(r[3]),estimate=json.loads(r[4]) if r[4] is not None else None,estimate_reference=r[5],customer_email=r[6]) for r in rows]}

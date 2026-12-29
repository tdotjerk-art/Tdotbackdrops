"""Electronic rental paperwork. Separate from inventory reservations and payment processing."""
import json, time, secrets, hashlib, os, re
from datetime import date

VERSION = "2026-12-draft-1"
TERMS = """Full rental fees and the agreed refundable security deposit are due before release.
Equipment remains the property of T Dot Backdrops. No transfer, subletting, alteration or unauthorized relocation.
Safeguard equipment while in your possession or control. Report loss or suspected theft promptly; report suspected theft to police. The renter is responsible for reasonable documented replacement or repair costs attributable to them under the agreement and law, excluding ordinary wear. Deposit deductions are credited against those costs; the deposit does not cap liability.
Do not climb, lean on, hang from, drill, paint or modify equipment. Keep equipment dry and away from flames. Follow safety instructions; outdoor use and moving professionally installed equipment require written approval.
Premium and oversized equipment requires professional delivery, installation and collection. Provide safe level installation space and access.
Return equipment at the agreed time. Customer-caused late returns may incur the agreed daily rate; no charge for supplier-caused delay. Extensions require approval.
Contact T Dot Backdrops for cancellation, refunds and rescheduling; the booking-specific terms and statutory rights apply. Refunds for undelivered equipment or services are subject to applicable law.
Deposit balance is refundable within five business days after inspection, less justified documented deductions. Additional card charges require separate authorization. Customer information is used for rental administration, verification and lawful recovery.
Each party remains responsible for its own negligence and legal obligations. Nothing limits non-waivable consumer rights. Ontario and Canadian law apply."""
def enabled():
    return os.environ.get("RENTAL_PAPERWORK_ENABLED") == "1"
def init(c, ex):
    ex(c, """CREATE TABLE IF NOT EXISTS rental_paperwork (
        reference TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
        created_at BIGINT NOT NULL, state TEXT NOT NULL, application TEXT NOT NULL,
        offer TEXT, signed TEXT, release_record TEXT, release_signed TEXT,
        return_record TEXT, return_signed TEXT)""")
    ex(c,"CREATE TABLE IF NOT EXISTS rental_invites (reference TEXT PRIMARY KEY REFERENCES rental_paperwork(reference), token_hash TEXT UNIQUE NOT NULL, email TEXT NOT NULL, expires BIGINT NOT NULL)")
def dump(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",",":"))
def digest(obj):
    return hashlib.sha256(dump(obj).encode()).hexdigest()
def string(v, n=250):
    if not isinstance(v,str) or not v.strip() or len(v)>n: raise ValueError("Complete all required fields")
    return v.strip()
def cents(v):
    if type(v) is not int or not 0<=v<=100000000: raise ValueError("Invalid amount")
    return v
def quantity(v):
    if type(v) is not int or not 0<=v<=10000: raise ValueError("Invalid quantity")
    return v
def invite(c,ex,data):
    email=string(data.get("email"),254)
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email):raise ValueError("Enter a valid email")
    ref="RA-"+secrets.token_hex(12);token=secrets.token_urlsafe(32)
    ex(c,"INSERT INTO rental_paperwork (reference,customer_id,created_at,state,application) VALUES (?,?,?,?,?)",(ref,ref,int(time.time()),"invited",dump({"email":email})))
    ex(c,"INSERT INTO rental_invites VALUES (?,?,?,?)",(ref,hashlib.sha256(token.encode()).hexdigest(),email,int(time.time())+60*60*24*365))
    return {"reference":ref,"token":token}
def reissue(c,ex,data):
    ref=string(data.get("reference"),60);token=secrets.token_urlsafe(32)
    if not ex(c,"UPDATE rental_invites SET token_hash=?,expires=? WHERE reference=? RETURNING reference",(hashlib.sha256(token.encode()).hexdigest(),int(time.time())+60*60*24*365,ref)).fetchone():raise ValueError("Record not found")
    return {"reference":ref,"token":token}
def invite_ref(c,ex,token):
    if not isinstance(token,str) or not 40<=len(token)<=100:return None
    row=ex(c,"SELECT reference FROM rental_invites WHERE token_hash=? AND expires>?",(hashlib.sha256(token.encode()).hexdigest(),int(time.time()))).fetchone()
    return row[0] if row else None
def application(c,ex,uid,data):
    state,prev,*_=get(c,ex,uid,uid)
    if state!="invited":raise ValueError("Application already submitted")
    fields={"name":120,"phone":60,"billing_address":400,"event_address":400,"equipment":1000,"start":40,"end":40}
    obj={k:string(data.get(k),v) for k,v in fields.items()}
    if date.fromisoformat(obj["start"][:10])<date.today() or obj["end"]<obj["start"]:raise ValueError("Choose valid rental dates")
    obj["company"]=str(data.get("company",""))[:120];obj["email"]=prev["email"]
    transition(c,ex,uid,state,"applied","application",obj)
    return uid
def records(c,ex,uid=None):
    sql="SELECT reference,state,application,offer,signed,release_record,release_signed,return_record,return_signed,created_at FROM rental_paperwork"
    rows=ex(c,sql+(" WHERE customer_id=?" if uid else "")+" ORDER BY created_at DESC LIMIT 100",(uid,) if uid else ()).fetchall()
    keys=("reference","state","application","offer","signed","release_record","release_signed","return_record","return_signed","created_at")
    return [{k:(json.loads(v) if k not in ("reference","state","created_at") and v else v) for k,v in zip(keys,r)} for r in rows]
def get(c,ex,ref,uid=None):
    row=ex(c,"SELECT state,application,offer,signed,release_record,release_signed,return_record,return_signed FROM rental_paperwork WHERE reference=?"+(" AND customer_id=?" if uid else ""),(ref,uid) if uid else (ref,)).fetchone()
    if not row:raise ValueError("Record not found")
    return row[0],*[json.loads(v) if v else None for v in row[1:]]
def transition(c,ex,ref,state,new,field,obj):
    # field is chosen only by fixed code below; compare-and-set prevents double signing.
    if not ex(c,f"UPDATE rental_paperwork SET state=?,{field}=? WHERE reference=? AND state=? RETURNING reference",(new,dump(obj),ref,state)).fetchone():raise ValueError("Record changed; reload")
def owner_action(c,ex,data):
    ref=string(data.get("reference"),60); action=data.get("action")
    state,app,offer,signed,release,release_sig,returned,return_sig=get(c,ex,ref)
    if action=="offer" and state=="applied":
        amounts={k:cents(data.get(k)) for k in ("rental","delivery","setup","tax","deposit","daily_late")}
        items=data.get("items")
        if not isinstance(items,list) or not 1<=len(items)<=100:raise ValueError("Add the itemized inventory")
        items=[{"name":string(i.get("name"),120),"quantity":quantity(i.get("quantity")),"replacement":cents(i.get("replacement"))} for i in items]
        if any(i["quantity"]<1 or i["replacement"]<1 for i in items):raise ValueError("Enter quantities and replacement values")
        offer={"version":VERSION,"terms":TERMS,"application":app,"amounts":amounts,"total":sum(amounts[k] for k in ("rental","delivery","setup","tax","deposit")),"items":items,
          "replacement_total":sum(i["quantity"]*i["replacement"] for i in items),
          "supplier":{k:string(data.get(k),400) for k in ("business_name","business_address","business_phone","business_email","representative")},
          "cancellation":string(data.get("cancellation"),2000),"fulfilment":string(data.get("fulfilment"),1000),"payment_terms":string(data.get("payment_terms"),1000)}
        transition(c,ex,ref,state,"offered","offer",offer)
    elif action in ("release","return"):
        expected="signed" if action=="release" else "released"
        if state!=expected:raise ValueError("Complete the previous signature first")
        counts=data.get("counts")
        if not isinstance(counts,list) or len(counts)!=len(offer["items"]):raise ValueError("Enter all item quantities")
        counts=[quantity(v) for v in counts]
        if action=="release" and counts!=[i["quantity"] for i in offer["items"]]:raise ValueError("Release must match agreed inventory")
        if action=="return" and any(n>i["quantity"] for n,i in zip(counts,offer["items"])):raise ValueError("Returned quantity exceeds release")
        checks=data.get("checks")
        if not isinstance(checks,dict) or set(checks)!=set(CHECKS) or any(v not in ("OK","Issue","N/A") for v in checks.values()):raise ValueError("Complete condition checks")
        obj={"counts":counts,"checks":checks,"notes":str(data.get("notes",""))[:4000],"representative":string(data.get("representative"),120),"recorded_at":int(time.time())}
        if action=="return":
            obj["charges"]={k:cents(data.get(k)) for k in ("repair","missing","late")}
            total=sum(obj["charges"].values())
            if total and not obj["notes"].strip():raise ValueError("Document deductions in notes")
            obj["deposit"]=offer["amounts"]["deposit"];obj["refund"]=max(0,obj["deposit"]-total);obj["outstanding"]=max(0,total-obj["deposit"])
        transition(c,ex,ref,state,action+"_pending",action+"_record",obj)
    else:raise ValueError("Action not available")
CHECKS=("Wooden surfaces","Paint and finish","Structural connections","Supports and bases","Electrical connections","LED lighting","Hardware","Clean and dry","Condition photographs")
def sign(c,ex,uid,data):
    ref=string(data.get("reference"),60)
    state,app,offer,signed,release,release_sig,returned,return_sig=get(c,ex,ref,uid)
    phases={"offered":("signed","signed",offer),"release_pending":("released","release_signed",release),"return_pending":("returned","return_signed",returned)}
    if state not in phases:raise ValueError("No signature pending")
    new,field,obj=phases[state]
    if data.get("consent") is not True or data.get("digest")!=digest(obj):raise ValueError("Review the current record and consent")
    name=string(data.get("name"),120)
    if name.casefold()!=app["name"].casefold():raise ValueError("Sign using your application name")
    transition(c,ex,ref,state,new,field,{"name":name,"document_sha256":digest(obj),"signed_at":int(time.time()),"consent":True,"version":VERSION})
def handle(h,app,path,post):
    if not enabled():return h.send(503,{"error":"Online rental paperwork is not enabled yet"})
    owner=path.startswith("/api/owner/")
    if owner and not app.owner_authorized(h.headers.get("Authorization")):return h.send(403,{"error":"Owner access denied"})
    try:
        data=None
        if post:
            if h.headers.get("Origin")!="https://"+h.headers.get("Host",""):return h.send(403,{"error":"Origin rejected"})
            if h.headers.get("Content-Type","").split(";")[0]!="application/json":return h.send(415,{"error":"JSON required"})
            n=int(h.headers.get("Content-Length","0"))
            if not 0<n<=40000:raise ValueError("Invalid request size")
            data=json.loads(h.rfile.read(n))
            if not isinstance(data,dict):raise ValueError("Invalid request")
        with app.db() as c:
            uid=None if owner else invite_ref(c,app.execute,h.headers.get("X-Rental-Invite",""))
            if not owner and not uid:return h.send(401,{"error":"This private link is invalid or expired"})
            if not post:
                out=records(c,app.execute,uid)
                for r in out:
                    target={"offered":"offer","release_pending":"release_record","return_pending":"return_record"}.get(r["state"])
                    if target:r["pending_digest"]=digest(r[target])
                result={"records":out,"checks":CHECKS}
            elif owner:
                if data.get("action")=="invite":result=invite(c,app.execute,data)
                elif data.get("action")=="reissue":result=reissue(c,app.execute,data)
                else:owner_action(c,app.execute,data);result={"ok":True}
            elif data.get("action")=="apply":
                result={"reference":application(c,app.execute,uid,data)}
            elif data.get("action")=="sign":
                sign(c,app.execute,uid,data);result={"ok":True}
            else:raise ValueError("Invalid action")
        return h.send(200,result)
    except (ValueError,TypeError,KeyError,AttributeError) as e:return h.send(400,{"error":str(e)})
    except Exception:return h.send(503,{"error":"Paperwork service unavailable"})

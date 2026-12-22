"""Private exact-design requests and separate provisional photo estimates."""
import base64
import binascii
import json
import math
import re
import secrets
import photo_estimate
import time
from io import BytesIO
from PIL import Image, ImageOps

REF=re.compile(r'DQ-[A-F0-9]{32}')
KINDS={'arch','open_arch','panel','plinth','bar','cubby','layered_arch','learning_tower','other'}
def init(c,execute):
    execute(c,"CREATE TABLE IF NOT EXISTS exact_design_requests (reference TEXT PRIMARY KEY, created_at BIGINT NOT NULL, email TEXT NOT NULL, project TEXT NOT NULL, image_b64 TEXT, quote_cents INTEGER, quote_notes TEXT, quoted_at BIGINT)")
    photo_estimate.init(c,execute)
def ref(value):
    if not isinstance(value,str) or not REF.fullmatch(value):raise ValueError('Invalid design reference.')
    return value
def clean_text(v,limit,required=False):
    if not isinstance(v,str) or len(v)>limit or (required and not v.strip()):raise ValueError('Check the design information.')
    return v.strip()
def photo(v):
    if not v:return None
    if not isinstance(v,str) or len(v)>1400000:raise ValueError('Photo is too large.')
    try:
        raw=base64.b64decode(v,validate=True)
        if len(raw)>1000000:raise ValueError('Photo is too large.')
        with Image.open(BytesIO(raw)) as im:
            if im.format not in ('JPEG','PNG','WEBP') or max(im.size)>2400 or im.width*im.height>5000000:raise ValueError('Invalid photo dimensions.')
            im.load()
            im=ImageOps.exif_transpose(im).convert('RGB')
            out=BytesIO()
            im.save(out,format='JPEG',quality=90)
            if out.tell()>1000000:raise ValueError('Photo is too large.')
            return base64.b64encode(out.getvalue()).decode('ascii')
    except (OSError,ValueError,TypeError,binascii.Error,Image.DecompressionBombError):raise ValueError('Choose a valid JPEG, PNG or WebP reference photo.') from None
def submit(c,execute,data):
    if not isinstance(data,dict):raise ValueError('Invalid request.')
    if data.get('consent') is not True:raise ValueError('Confirm permission to save the design for quoting.')
    email=clean_text(data.get('email',''),254,True)
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):raise ValueError('Enter a valid email address.')
    kind=data.get('kind') or 'other'
    if kind not in KINDS:raise ValueError('Choose a design type or Not sure.')
    project={'kind':kind,'notes':clean_text(data.get('notes',''),500),'finish':clean_text(data.get('finish',''),120)}
    for k in ('width','height','depth','opening_width'):
        v=data.get(k)
        if v in (0,None,''):continue
        if type(v) not in (int,float) or not math.isfinite(v) or not 0<v<=1000000:raise ValueError('Check the dimensions.')
        project[k]=v
    q=data.get('quantity')
    if type(q) is not int or not 1<=q<=10:raise ValueError('Choose 1 to 10 items.')
    project['quantity']=q
    if data.get('ai_consent') is True:project['ai_consent']=True
    if kind=='cubby':
        n=data.get('sections')
        if type(n) is not int or not 2<=n<=10:raise ValueError('Choose 2 to 10 compartments.')
        project['sections']=n
    image=photo(data.get('image'))
    if not image and not project['notes'] and kind=='other':raise ValueError('Add a reference photo or describe your design.')
    reference='DQ-'+secrets.token_hex(16).upper()
    execute(c,'INSERT INTO exact_design_requests(reference,created_at,email,project,image_b64) VALUES (?,?,?,?,?)',(reference,int(time.time()),email,json.dumps(project),image))
    return {'reference':reference,'status':'pending','has_photo':bool(image)}
def lookup(c,execute,reference):
    row=execute(c,'SELECT reference,quote_cents,quote_notes,quoted_at FROM exact_design_requests WHERE reference=?',(ref(reference),)).fetchone()
    if not row:return None
    amount=row[1]
    result={'reference':row[0],'status':'quoted' if amount is not None else 'pending','quote_cents':amount,'hst_cents':(amount*13+50)//100 if amount is not None else None,'quote_notes':row[2],'quoted_at':row[3]}
    estimate=photo_estimate.get(c,execute,reference)
    if estimate and amount is None:result.update(status='estimated',estimate=estimate)
    return result
def owner_list(c,execute,offset=0):
    if not 0<=offset<=1000000:raise ValueError('Invalid page.')
    rows=execute(c,'SELECT reference,created_at,email,project,CASE WHEN image_b64 IS NULL THEN 0 ELSE 1 END,quote_cents,quote_notes FROM exact_design_requests ORDER BY created_at DESC,reference DESC LIMIT 30 OFFSET ?',(offset,)).fetchall()
    return {'records':[{'reference':r[0],'created_at':r[1],'email':r[2],'project':json.loads(r[3]),'has_photo':bool(r[4]),'quote_cents':r[5],'quote_notes':r[6],'photo_estimate':photo_estimate.get(c,execute,r[0])} for r in rows]}
def owner_photo(c,execute,reference):
    r=execute(c,'SELECT image_b64 FROM exact_design_requests WHERE reference=?',(ref(reference),)).fetchone()
    return base64.b64decode(r[0]) if r and r[0] else None
def publish(c,execute,data):
    reference=ref(data.get('reference'))
    amount=data.get('quote_cents')
    if type(amount) is not int or not 1<=amount<=100000000:raise ValueError('Enter a valid quote price.')
    notes=clean_text(data.get('notes',''),1000)
    row=execute(c,'UPDATE exact_design_requests SET quote_cents=?,quote_notes=?,quoted_at=? WHERE reference=? RETURNING reference',(amount,notes,int(time.time()),reference)).fetchone()
    if not row:raise ValueError('Design request was not found.')
    return lookup(c,execute,reference)

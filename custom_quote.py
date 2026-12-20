"""Custom design estimates: local preview and owner-managed CAD rate card."""
import math
import secrets
import time
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING

# Canadian supplier listings checked 2026-12-19, before tax.
# Pack quantities are conservative planning allowances, not a cutting list.
RATES = {
    "ply_half": ("1/2-inch premium sanded aspen plywood, 4 x 8 ft", "sheet", 7298),
    "ply_threequarter": ("3/4-inch premium sanded aspen plywood, 4 x 8 ft", "sheet", 8698),
    "frame": ("2 x 4 x 8 ft kiln-dried SPF framing lumber", "piece", 650),
    "bend": ("3/8-inch Flexiform short-grain bending plywood, 4 x 8 ft", "sheet", 7499),
    "short_screws": ("Paulin #8 x 1-1/4 inch wood screws, 100 count", "pack", 695),
    "long_screws": ("Paulin #8 x 2 inch construction screws, 100 count", "pack", 1438),
    "glue": ("Titebond II wood glue, 473 mL", "bottle", 1295),
    "primer": ("Zinsser Bulls Eye 1-2-3 primer, 3.78 L", "can", 4997),
    "paint": ("BEHR Premium Plus Ultra Pure White semi-gloss, 3.79 L", "can", 5147),
    "sandpaper": ("Richard 120-grit 5-inch sanding sheets, 5 count", "pack", 599),
    "filler": ("DAP Wood Pro natural wood filler, 170 g", "container", 1519),
    "labor": ("Cutting, fabrication, assembly and finishing", "hour", 5000),
}
SOURCES = {
    "ply_half": ("Home Depot Canada", "https://www.homedepot.ca/product/purebond-1-2-inch-x-4-feet-x-8-feet-sanded-aspen-plywood/1000861472", 7298),
    "ply_threequarter": ("Home Depot Canada", "https://www.homedepot.ca/product/purebond-3-4-inch-x-4-feet-x-8-feet-sanded-aspen-plywood/1000861471", 8698),
    "frame": ("RONA", "https://www.rona.ca/en/product/kiln-dried-spf-stud-grade-d4s-lumber-2-in-x-4-in-x-8-ft-ep248s-0971047", 426),
    "bend": ("RONA", "https://www.rona.ca/en/product/3-8-in-x-4-ft-x-8-ft-flexiform-short-grain-plywood-n45976035480-8664017", 7499),
    "short_screws": ("Home Depot Canada", "https://www.homedepot.ca/product/paulin-8x1-1-4-vis-a-bois/1000141297", 695),
    "long_screws": ("Home Depot Canada", "https://www.homedepot.ca/product/paulin-8-x-2-inch-flat-head-square-drive-construction-screws-in-yellow-zinc-100pcs/1000174535", 1438),
    "glue": ("Ardec", "https://ardec.ca/en/p/518/titebond-ii-premium-wood-glue", 1295),
    "primer": ("Home Depot Canada", "https://www.homedepot.ca/product/1000123375", 4997),
    "paint": ("Home Depot Canada", "https://www.homedepot.ca/s/en/home/categories/decor/paint/interior-paints/behr-premium-plus-ultra-pure-white", 5147),
    "filler": ("RONA", "https://www.rona.ca/en/product/dap-wood-pro-170-g-natural-latex-all-purpose-wood-filler-7079874288-04915193", 1519),
    "sandpaper": ("RONA", "https://www.rona.ca/en/product/richard-5-pack-120-grit-5-in-radial-sanding-sheets-18151-5-02715603", 599),
}
def source_details(key, cents):
    if key not in SOURCES:
        return {"price_status": "owner-set; not a supplier listing"}
    supplier, url, listed = SOURCES[key]
    status = "supplier listed" if cents == listed else ("budget above supplier listing" if cents > listed else "owner-set below supplier listing; review")
    return {"supplier":supplier, "source_url":url, "listed_cents":listed,
            "checked_on":"2026-12-19", "price_status":status}
CATEGORIES = ("arch", "open_arch", "layered_arch", "panel", "plinth", "bar", "cubby")
LEVELS = ("simple", "detailed")
def init(c, execute):
    import supplier_verify
    supplier_verify.init(c,execute)
    execute(c, """CREATE TABLE IF NOT EXISTS custom_design_rates (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL,
        unit_cents INTEGER NOT NULL CHECK(unit_cents BETWEEN 1 AND 1000000),
        is_extra INTEGER NOT NULL CHECK(is_extra IN (0,1)))""")
    for key, (name, unit, cents) in RATES.items():
        execute(c, "INSERT INTO custom_design_rates VALUES (?,?,?,?,0) ON CONFLICT(id) DO NOTHING",
                (key, name, unit, cents))
    # Apply the supplier audit to existing installations, not just fresh DBs.
    # Keep higher owner budgets, and do not overwrite later edits on restart.
    execute(c, """CREATE TABLE IF NOT EXISTS custom_design_rate_migrations (id TEXT PRIMARY KEY)""")
    applied = execute(c, "INSERT INTO custom_design_rate_migrations VALUES (?) ON CONFLICT(id) DO NOTHING",
                      ("supplier-audit-2026-12-19",)).rowcount
    if applied == 1:
        execute(c, "UPDATE custom_design_rates SET unit_cents=5000 WHERE id='labor'")
        for key, (name, unit, cents) in RATES.items():
            execute(c, "UPDATE custom_design_rates SET name=?,unit=?,unit_cents=CASE WHEN unit_cents<? THEN ? ELSE unit_cents END WHERE id=?",
                    (name,unit,cents,cents,key))

def list_rates(c, execute):
    rows = execute(c, "SELECT id,name,unit,unit_cents,is_extra FROM custom_design_rates ORDER BY is_extra,id").fetchall()
    by_id = {row[0]: dict(zip(("id","name","unit","unit_cents","is_extra"), row)) for row in rows}
    result = [by_id[key] for key in RATES] + [v for k,v in by_id.items() if k not in RATES and v["is_extra"]]
    for row in result:
        row.update(source_details(row["id"], row["unit_cents"]))
    checks={r[0]:r[1:] for r in execute(c,'SELECT id,checked_at,status,cents FROM supplier_checks').fetchall()}
    for row in result:
        if row['id'] not in SOURCES:continue
        check=checks.get(row['id'])
        if check:
            stamp,state,price=check
            row['last_attempt']=datetime.fromtimestamp(stamp,timezone.utc).strftime('%Y-%m-%d')
            if state=='verified' and price is not None and time.time()-stamp<=86400:
                row['listed_cents']=price
                row['checked_on']=row['last_attempt']
                row['unit_cents']=max(row['unit_cents'],price)
                row['price_status']='verified CAD in-stock listing; budget at or above listing'
            else:row['price_status']='automatic verification unavailable or stale; saved budget, review before order'
        else:row['price_status']='automatic verification pending; saved budget, review before order'
    return result

def save_rate(c, execute, data):
    if not isinstance(data, dict):
        raise ValueError("Invalid material.")
    action = data.get("action")
    if action == "remove":
        if set(data) != {"action","id"} or not isinstance(data["id"],str):
            raise ValueError("Invalid material.")
        if execute(c,"DELETE FROM custom_design_rates WHERE id=? AND is_extra=1",(data["id"],)).rowcount != 1:
            raise ValueError("Only additional materials can be removed.")
        return
    price = data.get("unit_cents")
    if type(price) is not int or not 1 <= price <= 1000000:
        raise ValueError("Enter a positive CAD price up to $10,000.")
    if action == "update" and set(data) == {"action","id","unit_cents"} and isinstance(data["id"],str):
        if execute(c,"UPDATE custom_design_rates SET unit_cents=? WHERE id=?",(price,data["id"])).rowcount != 1:
            raise ValueError("Material not found.")
    elif action == "add" and set(data) == {"action","name","unit","unit_cents"}:
        name, unit = data["name"], data["unit"]
        if not isinstance(name,str) or not 1 <= len(name.strip()) <= 100 or not isinstance(unit,str) or not 1 <= len(unit.strip()) <= 30:
            raise ValueError("Enter a material name and unit.")
        if any(ord(ch)<32 or ord(ch)==127 for ch in name+unit):
            raise ValueError("Invalid material name or unit.")
        if execute(c,"SELECT COUNT(*) FROM custom_design_rates WHERE is_extra=1").fetchone()[0]>=100:
            raise ValueError("Additional material limit reached.")
        execute(c,"INSERT INTO custom_design_rates VALUES (?,?,?,?,1)",("extra_"+secrets.token_hex(12),name.strip(),unit.strip(),price))
    else:
        raise ValueError("Invalid material request.")

# Retail prices stay in the owner rate card. The estimate bills only the
# confirmed consumed fraction of the package or sheet.
USAGE = {
    "ply_half": ("sheet", 1), "ply_threequarter": ("sheet", 1),
    "frame": ("8-ft piece", 1), "bend": ("sheet", 1),
    "short_screws": ("screw", 100), "long_screws": ("screw", 100),
    "glue": ("mL", 473), "primer": ("mL", 3780), "paint": ("mL", 3790),
    "sandpaper": ("sanding sheet", 5), "filler": ("g", 170),
}
WHOLE_UNITS = {"short_screws","long_screws","sandpaper"}
def usage_rates(rates):
    return [dict(r, usage_unit=USAGE[r["id"]][0], package_quantity=USAGE[r["id"]][1],
                 whole_units=r["id"] in WHOLE_UNITS) for r in rates if r["id"] in USAGE]

def make_estimate(data, rates=None):
    # No photograph inference, no guessed bill of materials or automatic photo quote.
    if not isinstance(data,dict) or data.get("plan_confirmed") is not True or (data.get("reference_photo_attached") is not False and not (data.get("reference_photo_attached") is True and data.get("photo_reference_only") is True)):
        raise ValueError("A reference photo or unverified design requires T Dot Backdrops to review the material list first.")
    kind = data.get("kind")
    if kind not in CATEGORIES:
        raise ValueError("This design requires manual review, including child-use and load-bearing products.")
    if data.get("complexity") not in LEVELS:
        raise ValueError("Choose a design detail.")
    prices = RATES if rates is None else {r["id"]:(r["name"],r["unit"],r["unit_cents"]) for r in rates}
    qty=data.get("quantity")
    if type(qty) is not int or not 1<=qty<=10:
        raise ValueError("Choose a quantity from 1 to 10.")
    def number(value,label,zero=False):
        if isinstance(value,bool) or type(value) not in (int,float):
            raise ValueError("Enter a valid "+label+".")
        try:
            d=Decimal(str(value))
        except (ValueError,ArithmeticError):
            raise ValueError("Enter a valid "+label+".") from None
        if not d.is_finite() or d<0 or (not zero and d==0) or d>Decimal("1e15"):
            raise ValueError("Enter a valid "+label+".")
        return d
    for field in ("width","height"):
        number(data.get(field),field)
    if kind in ("layered_arch","plinth","bar","cubby"):
        number(data.get("depth"),"depth")
    if kind=="cubby" and (type(data.get("sections")) is not int or not 2<=data["sections"]<=10):
        raise ValueError("Choose the number of compartments.")
    paintable=number(data.get("paintable_sqft"),"total paintable surface",True)
    labor_hours=number(data.get("labor_hours"),"total labour hours")
    usage=data.get("usage")
    if not isinstance(usage,dict) or not usage or set(usage)-set(USAGE):
        raise ValueError("Enter confirmed material quantities. Unlisted materials require review.")
    confirmed={k:number(v,k,True) for k,v in usage.items()}
    if not any(v>0 for v in confirmed.values()):
        raise ValueError("Enter the material quantities from the cutting plan.")
    for k in WHOLE_UNITS:
        if k in confirmed and confirmed[k] != confirmed[k].to_integral_value():
            raise ValueError("Screws and sanding sheets must be counted individually.")
    if confirmed.get("paint",0)>0 and paintable<=0:
        raise ValueError("Enter the total painted surface for the entire order.")
    if confirmed.get("paint",0)==0 and paintable>0:
        raise ValueError("Enter the amount of paint required, or set painted area to zero.")
    if not confirmed.get("paint",0) and confirmed.get("primer",0):
        raise ValueError("Primer is only charged on painted projects.")
    if paintable>=150 and not confirmed.get("primer",0):
        raise ValueError("Projects requiring paint at 150 sq ft or more must specify primer usage for review.")
    if data.get("extra_id") or data.get("extra_quantity",0):
        raise ValueError("Additional unverified materials require manual review.")
    primer_waived=paintable<150
    # Ten or fewer screws in the entire order are included, across screw types.
    screw_count=sum(confirmed.get(k,0) for k in ("short_screws","long_screws"))
    rows=[]
    def cents(v): return int(v.to_integral_value(rounding=ROUND_CEILING))
    for k,(unit,pack_size) in USAGE.items():
        n=confirmed.get(k,0)
        if not n or (k=="primer" and primer_waived):
            continue
        label, retail_unit, price=prices[k]
        amount=0 if k in ("short_screws","long_screws") and screw_count<=10 else cents(n*price/pack_size)
        row={"name":label,"unit":unit,"quantity":float(n),"unit_cents":price,
             "retail_unit":retail_unit,"package_quantity":pack_size,"total_cents":amount,
             "included":amount==0,**(next(({x:y for x,y in r.items() if x in ("supplier","source_url","listed_cents","checked_on","price_status","last_attempt")} for r in rates if r["id"]==k),source_details(k,price)) if rates is not None else source_details(k,price))}
        rows.append(row)
    material=sum(r["total_cents"] for r in rows)
    labor=cents(labor_hours*prices["labor"][2])
    cost=material+labor
    # Cost-only planning estimate. No automatic profit or miscellaneous surcharge.
    selling=cost
    hst=(selling*13+50)//100
    if selling+hst>9007199254740991:
        raise ValueError("Estimate is too large for an automatic calculation.")
    return {"rows":rows,"material_cents":material,"labor_hours":float(labor_hours),
            "labor_rate_cents":prices["labor"][2],"labor_cents":labor,"total_cents":cost,
            "incidentals_cents":0,"gross_margin_percent":0,"selling_cents":selling,
            "hst_cents":hst,"grand_total_cents":selling+hst,"currency":"CAD",
            "estimated_paintable_sqft":float(paintable),"primer_charge_waived":primer_waived,
            "estimate_only":True,
            "review_notice":"Cost estimate only, based on your confirmed whole-order material quantities and labour (not photo analysis). Supplier verification status is shown per material. Unverified or stale prices are saved budget rates, not live quotes. T Dot Backdrops must verify the cut list, offcuts, safety, current supplier availability and final selling price before any order. Ten or fewer screws are included; primer is included for painted areas under 150 sq ft."}


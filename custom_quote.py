"""Custom design estimates: local preview and owner-managed CAD rate card."""
import math
import secrets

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
    "sandpaper": ("RONA", "https://www.rona.ca/en/product/richard-5-pack-120-grit-5-in-radial-sanding-sheets-18151-5-02715603", 599),
}
def source_details(key, cents):
    if key not in SOURCES:
        return {"price_status": "owner-set; not a supplier listing"}
    supplier, url, listed = SOURCES[key]
    status = "supplier listed" if cents == listed else ("budget above supplier listing" if cents > listed else "owner-set below supplier listing; review")
    return {"supplier":supplier, "source_url":url, "listed_cents":listed,
            "checked_on":"2026-12-19", "price_status":status}
CATEGORIES = ("arch", "panel", "plinth", "bar", "cubby")
LEVELS = ("simple", "detailed")
def init(c, execute):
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

def make_estimate(data, rates=None):
    prices = RATES if rates is None else {r["id"]:(r["name"],r["unit"],r["unit_cents"]) for r in rates}
    extras = {} if rates is None else {r["id"]:r for r in rates if r["is_extra"]}
    kind = data.get("kind")
    level = data.get("complexity")
    if kind not in CATEGORIES or level not in LEVELS:
        raise ValueError("Choose a supported design type and complexity.")
    def dim(name):
        value = data.get(name)
        if isinstance(value, bool) or not isinstance(value, (int,float)):
            raise ValueError("Enter positive dimensions in inches.")
        try:
            value = float(value)
        except (ValueError, OverflowError):
            raise ValueError("Enter valid dimensions in inches.") from None
        if not math.isfinite(value) or value <= 0:
            raise ValueError("Enter positive dimensions in inches.")
        return value
    w, h = dim("width"), dim("height")
    d = dim("depth") if kind in ("plinth","bar","cubby") else 0
    # Guard numeric overflow only; there is no physical maximum dimension.
    if not all(math.isfinite(v) for v in (w*h*100, w*d*100, h*d*100, (w+h+d)*100)):
        raise ValueError("Measurements are too large for an automatic estimate.")
    qty = data.get("quantity")
    if type(qty) is not int or not 1 <= qty <= 10:
        raise ValueError("Quantity must be between 1 and 10.")
    sections = data.get("sections",5)
    if kind == "cubby" and (type(sections) is not int or not 2 <= sections <= 10):
        raise ValueError("Choose between 2 and 10 cubby compartments.")
    face = w*h
    # Primer waiver uses estimated actual paintable panel area, not purchased stock/waste.
    # Like the finishing allowance, count both faces and all pieces in the order.
    panel_area = face
    # Conservative sheet allowance, not a cutting plan. 15% waste; standard 48 x 96 sheets.
    sheets = lambda area: max(1, math.ceil(area*1.15/4608))
    if kind in ("arch","panel"):
        plywood = sheets(face)
        plywood = max(plywood, min(math.ceil(w/48)*math.ceil(h/96), math.ceil(w/96)*math.ceil(h/48)))
        items = {"ply_half":plywood,"frame":max(2,math.ceil((2*h+w+24)/96)) }
        hours = 3 + face/1800
        if kind=="arch" and level=="detailed":
            items["bend"]=sheets(face*.30); panel_area += face*.30; hours+=2
    elif kind=="plinth":
        items={"ply_threequarter":sheets(2*w*d),"bend":sheets(2*(w+d)*h),"frame":max(2,math.ceil(4*h/96)) }
        panel_area = 2*w*d + 2*(w+d)*h
        hours=4+face/1800
    elif kind=="bar":
        items={"ply_threequarter":sheets(2*w*d),"ply_half":sheets((w+2*d)*h),"frame":max(3,math.ceil((4*h+4*w+4*d)/96)) }
        panel_area = 2*w*d + (w+2*d)*h
        hours=5+(w+2*d)*h/1800
    else:
        # Rectangular cubby: perimeter, one full-width shelf, vertical dividers, and backing. No engineered load rating.
        items={"ply_threequarter":sheets(3*w*d+(sections+1)*h*d),"ply_half":sheets(face) }
        panel_area = 3*w*d + (sections+1)*h*d + face
        hours=4+sections*.7+face/2400
    if level=="detailed": hours*=1.4
    # Allow whole retail packages per unit, and paint both exposed sides of
    # the sheet stock. 300 sq ft per gallon per coat, vs typical 400 sq ft.
    sheet_count = sum(items.get(k, 0) for k in ("ply_half","ply_threequarter","bend"))
    surface = sheet_count * 64
    items.update({"short_screws":max(1,math.ceil(sheet_count/2)),
                  "long_screws":max(1,math.ceil((items.get("frame",0)+sheet_count)/5)),
                  "glue":max(1,math.ceil(sheet_count/3)),
                  "paint":max(1,math.ceil(2*surface/300)),
                  "sandpaper":max(1,math.ceil(sheet_count/2))})
    project_area_sqft = panel_area * 2 * qty / 144
    primer_waived = project_area_sqft < 150
    if not primer_waived:
        items["primer"] = max(1, math.ceil(surface/300))
    rows=[]
    for key, units in items.items():
        label, unit, price = prices[key]; units*=qty
        rows.append({"name":label,"unit":unit,"quantity":units,"unit_cents":price,"total_cents":units*price,**source_details(key,price)})
    extra_id = data.get("extra_id", "")
    extra_qty = data.get("extra_quantity", 0)
    if not isinstance(extra_id,str) or type(extra_qty) is not int:
        raise ValueError("Invalid additional material.")
    if extra_id:
        if extra_id not in extras or not 1 <= extra_qty <= 1000:
            raise ValueError("Choose a valid additional material and quantity.")
        label, unit, price = prices[extra_id]
        rows.append({"name":label,"unit":unit,"quantity":extra_qty,"unit_cents":price,"total_cents":extra_qty*price,**source_details(extra_id,price)})
    elif extra_qty != 0:
        raise ValueError("Choose an additional material.")
    material=sum(row["total_cents"] for row in rows)
    labor_hours=math.ceil(hours*2)/2*qty
    labor=round(labor_hours*prices["labor"][2])
    # Separate unverified incidentals reserve (not a supplier price).
    cost = material + labor
    reserve = (material + 9) // 10
    # 30% gross margin = cost / 0.70; round selling price UP to a cent.
    selling = ((cost + reserve) * 100 + 69) // 70
    hst = (selling * 13 + 50) // 100
    if selling+hst > 9007199254740991:
        raise ValueError("Estimate is too large for an automatic calculation.")
    return {"rows":rows,"material_cents":material,"labor_hours":labor_hours,
            "labor_rate_cents":prices["labor"][2],"labor_cents":labor,"total_cents":cost,
            "incidentals_cents":reserve,"gross_margin_percent":30,"selling_cents":selling,
            "hst_cents":hst,"grand_total_cents":selling+hst,
            "currency":"CAD","estimate_only":True,
            "estimated_paintable_sqft":project_area_sqft,"primer_charge_waived":primer_waived,
            "review_notice":"Supplier listings checked Dec 19, 2026; stock, exact materials, cutting yield, special hardware, labour, delivery and site requirements must be confirmed before any binding quote. Includes 15% sheet waste and a 10% material incidentals reserve; the reserve is a planning allowance, not a verified price. Primer is not charged when the estimated total paintable surface (both faces, all units, excluding waste) is under 150 sq ft."}

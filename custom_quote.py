"""Custom design estimates: local preview and owner-managed CAD rate card."""
import math
import secrets

# Initial Canadian estimate rates; saved owner edits take precedence.
RATES = {
    "ply_half": ("1/2-inch premium sanded aspen plywood, 4 x 8 ft", "sheet", 7298),
    "ply_threequarter": ("3/4-inch premium sanded aspen plywood, 4 x 8 ft", "sheet", 8698),
    "frame": ("Framing lumber, 8 ft", "piece", 650),
    "bend": ("Flexible facing material, 4 x 8 ft", "sheet", 6000),
    "hardware": ("Fasteners, glue and hardware", "allowance", 2500),
    "finish": ("Primer, paint and finishing supplies", "allowance", 3500),
    "labor": ("Cutting, fabrication, assembly and finishing", "hour", 5000),
}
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

def list_rates(c, execute):
    rows = execute(c, "SELECT id,name,unit,unit_cents,is_extra FROM custom_design_rates ORDER BY is_extra,id").fetchall()
    by_id = {row[0]: dict(zip(("id","name","unit","unit_cents","is_extra"), row)) for row in rows}
    return [by_id[key] for key in RATES] + [v for k,v in by_id.items() if k not in RATES]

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
    # Conservative sheet allowance, not a cutting plan. 15% waste; standard 48 x 96 sheets.
    sheets = lambda area: max(1, math.ceil(area*1.15/4608))
    if kind in ("arch","panel"):
        plywood = sheets(face)
        if w>48: plywood = max(plywood, math.ceil(w/48))
        items = {"ply_half":plywood,"frame":max(2,math.ceil((2*h+w+24)/96)),"hardware":1,"finish":max(1,math.ceil(face/4608))}
        hours = 3 + face/1800
        if kind=="arch" and level=="detailed":
            items["bend"]=sheets(face*.30); hours+=2
    elif kind=="plinth":
        items={"ply_threequarter":sheets(2*w*d),"bend":sheets(2*(w+d)*h),"frame":max(2,math.ceil(4*h/96)),"hardware":1,"finish":1}
        hours=4+face/1800
    elif kind=="bar":
        items={"ply_threequarter":sheets(2*w*d),"ply_half":sheets((w+2*d)*h),"frame":max(3,math.ceil((4*h+4*w+4*d)/96)),"hardware":2,"finish":2}
        hours=5+(w+2*d)*h/1800
    else:
        # Rectangular cubby: perimeter, vertical dividers, and backing. No engineered load rating.
        items={"ply_threequarter":sheets(2*w*d+(sections+1)*h*d),"ply_half":sheets(face),"hardware":2,"finish":2}
        hours=4+sections*.7+face/2400
    if level=="detailed": hours*=1.4
    rows=[]
    for key, units in items.items():
        label, unit, price = prices[key]; units*=qty
        rows.append({"name":label,"unit":unit,"quantity":units,"unit_cents":price,"total_cents":units*price})
    extra_id = data.get("extra_id", "")
    extra_qty = data.get("extra_quantity", 0)
    if not isinstance(extra_id,str) or type(extra_qty) is not int:
        raise ValueError("Invalid additional material.")
    if extra_id:
        if extra_id not in extras or not 1 <= extra_qty <= 1000:
            raise ValueError("Choose a valid additional material and quantity.")
        label, unit, price = prices[extra_id]
        rows.append({"name":label,"unit":unit,"quantity":extra_qty,"unit_cents":price,"total_cents":extra_qty*price})
    elif extra_qty != 0:
        raise ValueError("Choose an additional material.")
    material=sum(row["total_cents"] for row in rows)
    labor_hours=math.ceil(hours*2)/2*qty
    labor=round(labor_hours*prices["labor"][2])
    # Currency totals must remain exact when represented as JavaScript numbers.
    if material+labor > 9007199254740991:
        raise ValueError("Estimate is too large for an automatic calculation.")
    return {"rows":rows,"material_cents":material,"labor_hours":labor_hours,"labor_rate_cents":prices["labor"][2],"labor_cents":labor,"total_cents":material+labor,"currency":"CAD","estimate_only":True}

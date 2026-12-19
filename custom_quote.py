"""Custom design estimates: local preview and fixed CAD rate card."""
import math

# Provisional retail estimate inputs. Owner must approve or replace these before launch.
RATES = {
    "ply_half": ("1/2-inch premium plywood, 4 x 8 ft", "sheet", 6000),
    "ply_threequarter": ("3/4-inch premium plywood, 4 x 8 ft", "sheet", 9000),
    "frame": ("Framing lumber, 8 ft", "piece", 650),
    "bend": ("Flexible facing material, 4 x 8 ft", "sheet", 6000),
    "hardware": ("Fasteners, glue and hardware", "allowance", 2500),
    "finish": ("Primer, paint and finishing supplies", "allowance", 3500),
    "labor": ("Cutting, fabrication, assembly and finishing", "hour", 5000),
}
CATEGORIES = ("arch", "panel", "plinth", "bar", "cubby")
LEVELS = ("simple", "detailed")
def make_estimate(data):
    kind = data.get("kind")
    level = data.get("complexity")
    if kind not in CATEGORIES or level not in LEVELS:
        raise ValueError("Choose a supported design type and complexity.")
    def dim(name, low, high):
        value = data.get(name)
        if isinstance(value, bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError("Enter valid dimensions in inches.")
        return value
    w, h = dim("width",12,120), dim("height",12,96)
    d = dim("depth",6,48) if kind in ("plinth","bar","cubby") else 0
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
        label, unit, price = RATES[key]; units*=qty
        rows.append({"name":label,"unit":unit,"quantity":units,"unit_cents":price,"total_cents":units*price})
    material=sum(row["total_cents"] for row in rows)
    labor_hours=math.ceil(hours*2)/2*qty
    labor=round(labor_hours*RATES["labor"][2])
    return {"rows":rows,"material_cents":material,"labor_hours":labor_hours,"labor_rate_cents":RATES["labor"][2],"labor_cents":labor,"total_cents":material+labor,"currency":"CAD","estimate_only":True}

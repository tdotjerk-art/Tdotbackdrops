"""Explicit standard designs. No photograph inference, no speculative material prices."""
from decimal import Decimal as D, ROUND_CEILING
from collections import Counter
import custom_quote

SUPPORTED = ('arch','open_arch','panel','plinth','bar','cubby')
# Standard fabrication assumptions; only decorative faces/shells, not structural certification.
STANDARD_MATERIAL = {'arch':'ply_half','open_arch':'ply_half','panel':'ply_half','plinth':'ply_threequarter','bar':'ply_threequarter','cubby':'ply_threequarter'}
KERF = D('0.125')
def ceil(n): return int(n.to_integral_value(rounding=ROUND_CEILING))
def dim(data,key):
    value=data.get(key)
    if type(value) not in (int,float): raise ValueError('Enter the '+key+' in inches.')
    v=D(str(value))
    if not v.is_finite() or v<=0 or v>D('1000000'):
        raise ValueError('Enter a positive '+key+' in inches.')
    return v

def sheets(parts):
    """Conservative guillotine nesting; try both rectangle orientations and sort orders."""
    best=None
    for order in (lambda x:x[0]*x[1],lambda x:max(x),lambda x:min(x)):
        bins=[]
        for w,h in sorted(parts,key=order,reverse=True):
            choices=[]
            for bi,rects in enumerate(bins):
                for ri,(rw,rh) in enumerate(rects):
                    for a,b in {(w,h),(h,w)}:
                        if a<=rw and b<=rh: choices.append((rw*rh-a*b,bi,ri,a,b))
            if not choices:
                bins.append([(D(48),D(96))])
                bi=len(bins)-1;ri=0
                a,b=(w,h) if w<=48 and h<=96 else (h,w)
                if a>48 or b>96: raise ValueError('Internal cutting layout is invalid.')
            else: _,bi,ri,a,b=min(choices)
            rw,rh=bins[bi].pop(ri)
            # Cut along the longer useful remainder first. No overlapping rectangles.
            candidates=[[(rw-a-KERF,rh),(a,rh-b-KERF)],[(rw,rh-b-KERF),(rw-a-KERF,b)]]
            leftovers=max(candidates,key=lambda rs:max((x*y for x,y in rs if x>0 and y>0),default=0))
            bins[bi].extend((x,y) for x,y in leftovers if x>0 and y>0)
        if best is None or len(bins)<best: best=len(bins)
    return best

def divide(length, maximum, balanced=False):
    n=ceil(length/maximum)
    if balanced:
        # Subtract the final remainder rather than accumulating decimal rounding.
        step=length/n
        return [step]*(n-1)+[length-step*(n-1)]
    return [D(maximum)]*(n-1)+[length-maximum*(n-1)]

def section_plan(w,h):
    """Choose rectangular blank sections, minimizing sheet count then joints."""
    if (w<=48 and h<=96) or (w<=96 and h<=48):
        return [(w,h)],[],0
    candidates=[]
    for maxw,maxh in ((48,96),(96,48)):
        nw,nh=ceil(w/D(maxw)),ceil(h/D(maxh))
        if nw*nh>400:continue
        for balanced in (False,True):
            ws,hs=divide(w,D(maxw),balanced),divide(h,D(maxh),balanced)
            if any(a>maxw for a in ws) or any(b>maxh for b in hs):continue
            rects=[(a,b) for a in ws for b in hs]
            # Backing sections follow each seam; intersections allow conservative overlap.
            seams=hs*(nw-1)+ws*(nh-1)
            candidates.append((sheets(rects),sum(seams),len(rects),rects,seams))
    if not candidates:
        raise ValueError('This exceptionally large project needs a production layout before an estimate can be issued.')
    _,_,_,rects,seams=min(candidates,key=lambda x:x[:3])
    return rects,seams,len(rects)-1

def lumber_count(lengths):
    """Pack seam backing cuts into 8-ft stock, including saw kerf."""
    stock=[]
    for length in sorted(lengths,reverse=True):
        for i,remaining in enumerate(stock):
            if length<=remaining:
                stock[i]=remaining-length-KERF
                break
        else:stock.append(D(96)-length-KERF)
    return len(stock)

def estimate(data,rates=None):
    if not isinstance(data,dict) or data.get('template_confirmed') is not True:
        raise ValueError('Confirm the pictured design matches the selected construction description.')
    kind=data.get('kind')
    if kind not in SUPPORTED or data.get('complexity')!='simple':
        raise ValueError('This design needs a construction review or an itemized cutting list.')
    qty=data.get('quantity')
    if type(qty) is not int or not 1<=qty<=10: raise ValueError('Choose a quantity from 1 to 10.')
    material=STANDARD_MATERIAL[kind]
    if 'material' in data and data['material']!=material:
        raise ValueError('Nonstandard material requires design review.')
    finish=data.get('finish')
    if finish not in ('raw','white'):raise ValueError('Choose unfinished or standard white.')
    t=D('0.5') if material=='ply_half' else D('0.75')
    w,h=dim(data,'width'),dim(data,'height')
    d=dim(data,'depth') if kind in ('plinth','bar','cubby') else D(0)
    parts=[]
    def part(name,a,b,n=1):
        if min(a,b)<=0:raise ValueError('The dimensions are too small for this construction.')
        parts.extend([(name,a,b)]*n)
    joint=D(0)
    if kind in ('arch','open_arch','panel'):
        if kind in ('arch','open_arch') and h<w/2:raise ValueError('A semicircular arch needs a height at least half its width.')
        if kind=='open_arch':
            opening=dim(data,'opening_width')
            if opening>=w or (w-opening)/2<t:raise ValueError('Opening needs a positive border on both sides.')
            # Concentric semicircular opening, straight legs to floor.
            part('Open arch face blank',w,h)
        else:part('Solid arch blank' if kind=='arch' else 'Rectangular panel',w,h)
        description=('Single flat solid arch face with rounded top.' if kind=='arch' else 'Single flat rectangular plywood face.')+' No stands, bracing, hinges or mounting hardware.'
        if kind=='open_arch':description='Flat concentric open arch face; opening '+str(opening)+' in wide, straight legs. Cut from rectangular blank. No feet, supports or backing.'
    elif kind=='plinth':
        part('Top',w,d);part('Front and back',w,h-t,2);part('Sides',d-2*t,h-t,2)
        joint=4*(h-t)+2*(w+d)
        description='Rectangular decorative shell, four sides and top, open bottom. No internal reinforcement; not a rated load-bearing stand.'
    elif kind=='bar':
        part('Top',w,d);part('Front',w,h-t);part('Side',d-t,h-t,2)
        joint=2*(h-t)+w+2*d
        description='Simple three-sided decorative shell with a top, open back. No shelving, doors, framing or service equipment.'
    else:
        n=data.get('sections')
        if type(n) is not int or not 2<=n<=10:raise ValueError('Choose 2 to 10 compartments.')
        part('Top and bottom',w,d,2);part('Vertical side and divider',h-2*t,d,n+1)
        if w<=t*(n+1):raise ValueError('Not enough width for the selected dividers.')
        joint=2*d*(n+1)
        description='Single row of open-back storage compartments, fixed vertical dividers; no backing, shelves, hooks or wall anchors. Not a child-use product.'
    if min(w,h)<t or (d and d<t):raise ValueError('Dimensions must exceed the selected thickness.')
    sections=[]
    seams=[]
    for name,a,b in parts:
        rects,backing,extra=section_plan(a,b)
        sections.extend((name+' section' if extra else name,x,y) for x,y in rects)
        seams.extend(backing)
    if len(sections)*qty>600:
        raise ValueError('This exceptionally large order needs a production layout before an estimate can be issued.')
    rectangles=[(a,b) for _,a,b in sections]*qty
    count=sheets(rectangles)
    # Charge whole sheets required by a feasible cutting layout, not estimated area alone.
    # Unsuitable offcuts are not assumed reusable. Owner can use the detailed calculator for existing stock.
    usage={material:count}
    # Optional separately confirmed flexible plywood stock; never infer a curved skin from a flat template.
    bend_sheets=data.get('bend_sheets',0)
    if type(bend_sheets) is not int or not 0<=bend_sheets<=600:
        raise ValueError('Enter a whole-order flexible plywood sheet count from 0 to 600.')
    if bend_sheets:
        usage['bend']=bend_sheets
        description+=' Includes '+str(bend_sheets)+' separately specified 4 × 8 ft flexible plywood sheets as a material allowance; curved cutting, fastening, finishing and additional labour require confirmation.'
    # Count estimated fastening consumables only for joined templates.
    seam_length=sum(seams,D(0))
    if joint or seams:
        # Both sides of each backed seam, with an allowance at both ends.
        usage['short_screws']=(ceil(joint/D(8))+sum(2*(ceil(length/D(8))+1) for length in seams))*qty
        usage['glue']=ceil((joint+seam_length)*qty*D('0.5'))
    if seams:
        usage['frame']=lumber_count(seams*qty)
        description+=' Oversized blanks are priced as joined sections with seam backing; no freestanding supports are included.'

    # Include two faces and exposed edge allowance; rounded arch is conservatively
    # budgeted as a rectangular blank, not underpriced on optimistic surface area.
    area=sum((2*a*b+2*(a+b)*t for _,a,b in parts),D(0))*qty/D(144)
    if kind=='open_arch':
        pi=D('3.141592653589793')
        straight=h-w/2
        face=(w-opening)*straight+pi*(w*w-opening*opening)/8
        edge=4*straight+pi*(w+opening)/2+w-opening
        area=(2*face+edge*t)*qty/D(144)
    area+=sum((length*D('6.5')+D('10.5') for length in seams),D(0))*qty/D(144)
    painted=area if finish=='white' else D(0)
    if painted:
        # Behr Premium Plus coverage 250–400 sq ft per US gallon per coat.
        # Budget at 250, two coats. Primer coverage uses conservative planning rate of 250.
        usage['paint']=ceil(painted*2*D(3790)/250)
        usage['primer']=ceil(painted*D(3780)/250)
    # Explicit provisional shop-time assumptions, not measured production times.
    hours=(D(1)+D('0.40')*len(sections)+D('0.30')*(kind in ('arch','open_arch')))*qty
    hours+=(D('0.25')*len(seams)+seam_length/D(96)*D('0.5'))*qty
    if painted:hours+=painted/D(35)
    hours=D(ceil(hours*4))/4
    usage['sandpaper']=max(1,ceil(area/60))
    payload=dict(data,plan_confirmed=True,reference_photo_attached=False,usage=usage,
                 paintable_sqft=float(painted),labor_hours=float(hours))
    result=custom_quote.make_estimate(payload,rates)
    result['template_description']=description
    result['standard_material']=material
    result['cut_list']=[{'name':name,'width':float(a),'height':float(b),'quantity':n*qty} for (name,a,b),n in Counter(sections+[('2 × 4 seam backing',D('3.5'),length) for length in seams]).items()]
    result['review_notice']=('Automatic estimate for the selected standard construction only; the photo was not analyzed. Plywood thickness is selected by the standard construction formula, not the customer. '
        'Sheet count uses a feasible rectangular cut layout with a 1/8-inch kerf; offcuts are not credited unless reusable stock is confirmed. '
        'Estimated labour uses 1 hr setup/handling per unit, 0.4 hr per cut part, 0.3 hr extra per arch and 35 sq ft/hr for painting, rounded up to 15 minutes. '
        'Oversized blanks are divided to fit standard sheets, with provisional seam backing, screws, glue and added joining labour (15 min per backing cut plus 30 min per 8 ft of seam). Seam allowances are not a structural design; supports and join details must be verified. Joined designs include provisional screw/glue consumption; finish is two white coats on both faces using manufacturer low-end coverage. '
        'Supplier verification status is shown per material; unverified or stale prices are saved budget rates. Confirm construction, support, quantities, finishing, supplier prices and shop time before issuing a final selling price.')
    if bend_sheets:
        result['review_notice']+=' Flexible plywood is priced as separately specified whole sheets; the standard cut list and labour/paint quantities exclude custom curved work.'
    return result

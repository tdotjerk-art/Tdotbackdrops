from io import BytesIO
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter

def render_quote_pdf(q):
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=letter,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42,title='T Dot Backdrops — Test quotation')
    styles=getSampleStyleSheet()
    styles['Title'].textColor=colors.HexColor('#21483f')
    p=lambda s:Paragraph(escape(str(s)),styles['BodyText'])
    story=[Paragraph('T DOT BACKDROPS',styles['Title']),p('TEST QUOTATION — not a booking or paid order'),Spacer(1,14),p('Reference: '+q['reference']),p('Type: '+q['mode']),p('Event date: '+(q['event_date'] or 'Not selected')),Spacer(1,16)]
    rows=[[p('Equipment / colour'),p('Qty'),p('Unit CAD'),p('Total CAD')]]
    for i in q['items']:
        rows.append([p(i['name']+' / '+i['colour_name']),p(i['qty']),p(format(i['unit']/100,'.2f')),p(format(i['qty']*i['unit']/100,'.2f'))])
    savings=sum(i['qty']*i['unit'] for i in q['items'])-q['subtotal']
    if savings>0: rows.append([p('Package savings'),p(''),p(''),p('-'+format(savings/100,'.2f'))])
    t=Table(rows,colWidths=[258,48,100,122],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8e1')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),9),('LINEBELOW',(0,0),(-1,-1),0.5,colors.HexColor('#dddddd'))]))
    story.extend([t,Spacer(1,18),Paragraph('Estimated subtotal: CAD $'+format(q['subtotal']/100,',.2f'),styles['Heading2']),p('Before tax. Fulfilment: '+('Grab & Go' if q.get('fulfilment',{}).get('method')=='pickup' else q.get('fulfilment',{}).get('method','undecided'))+((' to '+q['fulfilment']['postal_code']) if q.get('fulfilment',{}).get('postal_code') else '')+'. Delivery fees and arrangements require separate confirmation.'),p('Prices and availability are subject to review. No payment or inventory reservation made.')])
    fee=q.get('fulfilment',{}).get('delivery_fee')
    if type(fee) is int:story.extend([p('Estimated fulfilment fee: CAD $'+format(fee/100,'.2f')),p('Equipment plus fulfilment before tax: CAD $'+format((q['subtotal']+fee)/100,'.2f'))])
    if q['mode']=='rental':story.extend([Spacer(1,12),p('Estimated reservation deposit (50% of equipment subtotal): CAD $'+format(((q['subtotal']+1)//2)/100,'.2f')),p('Separate refundable damage deposit: from CAD $100.00. Final terms require confirmation.')])
    doc.build(story)
    return out.getvalue()


def render_custom_pdf(reference,project,result):
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=letter,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42,title='T Dot Backdrops — Custom build estimate')
    styles=getSampleStyleSheet()
    p=lambda s:Paragraph(escape(str(s)),styles['BodyText'])
    money=lambda v:'CAD $'+format(v/100,',.2f')
    story=[Paragraph('T DOT BACKDROPS',styles['Title']),p('CUSTOM BUILD ESTIMATE — not a binding quotation'),p(reference),p('Design: '+str(project.get('kind','')).replace('_',' ')),p('Dimensions (inches): '+ ' × '.join(str(project[k]) for k in ('width','height','depth') if project.get(k))),p('Quantity: '+str(project.get('quantity',''))),Spacer(1,12)]
    rows=[[p('Material'),p('Quantity'),p('Amount')]]
    for r in result['rows']:rows.append([p(r['name']),p(str(r['quantity'])+' '+r['unit']),p(money(r['total_cents']))])
    t=Table(rows,colWidths=[300,115,113],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8e1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),0.5,colors.lightgrey)]))
    story.extend([t,Spacer(1,12),p('Materials: '+money(result['material_cents'])),p('Labour: '+money(result['labor_cents'])),p('Before tax: '+money(result['total_cents'])),p('HST: '+money(result['hst_cents'])),p('Total: '+money(result['grand_total_cents']))])
    if result.get('cut_list'):
        story.extend([Spacer(1,12),Paragraph('Estimated cutting list',styles['Heading2'])])
        for cut in result['cut_list']:story.append(p(str(cut['quantity'])+' × '+cut['name']+' — '+str(cut['width'])+' × '+str(cut['height'])+' in'))
    story.extend([Spacer(1,12),p(result.get('review_notice','')),p('Contact tdotbackdrops@gmail.com for final price and construction confirmation.')])
    doc.build(story);return out.getvalue()

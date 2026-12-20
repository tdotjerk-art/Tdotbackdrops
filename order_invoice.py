from io import BytesIO
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from datetime import datetime, timezone

def invoice_pdf(o):
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=letter,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet()
    styles['Title'].textColor=colors.HexColor('#21483f')
    p=lambda s:Paragraph(escape(str(s)),styles['BodyText'])
    money=lambda n:'CAD $'+format(n/100,',.2f')
    q=o['quotation']
    story=[Paragraph('T DOT BACKDROPS',styles['Title']),Paragraph('Invoice',styles['Heading1']),p('Invoice reference: '+o['reference']),p('Issued: '+datetime.fromtimestamp(o['created_at'],timezone.utc).strftime('%Y-%m-%d')),p('Customer: '+o['name']+' | '+o['email']),p('Status: '+o['status']),p('Type: '+q['mode']+' | Event date: '+(q['event_date'] or 'Not applicable')),Spacer(1,16)]
    rows=[[p('Equipment / colour'),p('Qty'),p('Unit CAD'),p('Line CAD')]]
    for i in q['items']:rows.append([p(i['name']+' / '+i['colour_name']),p(i['qty']),p(format(i['unit']/100,'.2f')),p(format(i['unit']*i['qty']/100,'.2f'))])
    savings=sum(i['qty']*i['unit'] for i in q['items'])-q['subtotal']
    if savings>0: rows.append([p('Package savings'),p(''),p(''),p('-'+format(savings/100,'.2f'))])
    t=Table(rows,colWidths=[258,48,100,122],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8e1')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,-1),.5,colors.lightgrey)]))
    story.extend([t,Spacer(1,16),p('Equipment subtotal: '+money(q['subtotal'])),p('Delivery: '+money(o['delivery'])),p('Applicable tax recorded: '+money(o['tax'])),p('Refundable damage deposit: '+money(q.get('damage_deposit',0))),Paragraph('Total: '+money(o['total']),styles['Heading2']),p('Payments received: '+money(o.get('received',o['paid']))),p('Refunds recorded: '+money(o.get('refunded',0))),p('Net payments: '+money(o['paid'])),p('Balance: '+money(o['balance'])),p('Contact: tdotbackdrops@gmail.com'),p('Card payment verified by Stripe.' if q.get('instant_pickup') and o['paid']>0 else 'Payment status as recorded by T Dot Backdrops.')])
    if q.get('instant_pickup'):
        terms=q.get('terms') or {}
        story.extend([p('Supplier: '+terms.get('name','T Dot Backdrops')),p('Business address: '+terms.get('address','')),p('Telephone: '+terms.get('phone','')),p('Cancellation and refund terms: '+terms.get('refund_policy','')),p('Fulfilment: '+q.get('fulfilment',{}).get('method','pickup')+'; contact the supplier to arrange times.')])
        if q.get('event_date'):story.append(p('Rental event date: '+q['event_date']))
        if q.get('fulfilment',{}).get('address'):story.append(p('Delivery: '+q['fulfilment']['address']+' '+q['fulfilment']['postal_code']))
        if q.get('production_business_days'):
            a,b=q['production_business_days']
            story.append(p(f'Estimated production: {a}–{b} business days.'))
    doc.build(story)
    return out.getvalue()



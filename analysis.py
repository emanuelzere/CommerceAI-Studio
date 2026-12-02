import csv, io, time
from collections import defaultdict, Counter
from algorithms import apriori,eclat,rules_from_itemsets

LIMIT_BYTES=12*1024*1024

def parse_csv(content):
    if isinstance(content,bytes): content=content.decode('utf-8-sig')
    reader=csv.DictReader(io.StringIO(content))
    if not reader.fieldnames: raise ValueError('Skedari CSV nuk ka header.')
    cols={x.lower().strip():x for x in reader.fieldnames}
    order=next((cols[x] for x in ['order_id','order ref','order_ref','receipt number'] if x in cols),None)
    product=next((cols[x] for x in ['produkti','order lines/full product name','order lines/product','product','product_name'] if x in cols),None)
    quantity=next((cols[x] for x in ['sasia','order lines/quantity','quantity','qty'] if x in cols),None)
    if not order or not product: raise ValueError('Mungon kolona e porosisë ose produktit. Përdor Order_ID/Produkti ose Order Ref/Order Lines/Full Product Name.')
    grouped=defaultdict(set); previous_order=''; count=0; excluded=0; names=Counter()
    for row in reader:
        count+=1
        order_id=(row.get(order) or '').strip()
        if order_id: previous_order=order_id
        else: order_id=previous_order # Odoo export may omit repeated parent keys
        name=(row.get(product) or '').strip()
        if not order_id or not name: excluded+=1; continue
        try: qty=float((row.get(quantity) or '1').replace(',','.')) if quantity else 1
        except ValueError: excluded+=1; continue
        if qty<=0: excluded+=1; continue
        grouped[order_id].add(name); names[name]+=1
    if not grouped: raise ValueError('Nuk ka porosi të vlefshme pas pastrimit.')
    return list(grouped.values()), {'rows':count,'orders':len(grouped),'products':len(set().union(*grouped.values())),
       'multi_item_orders':sum(len(v)>=2 for v in grouped.values()),'excluded_rows':excluded,
       'top_products':names.most_common(10)}

def analyze(content,support=.015,confidence=.25,lift=1.0):
    baskets,stats=parse_csv(content)
    results={}; itemsets={}
    for name,algorithm in [('Apriori',apriori),('Eclat',eclat)]:
        start=time.perf_counter(); found=algorithm(baskets,support,3)
        results[name]={'seconds':round(time.perf_counter()-start,5),'itemsets':len(found)}
        itemsets[name]=found
    stats['algorithms']=results
    stats['same_itemsets']=itemsets['Apriori']==itemsets['Eclat']
    stats['rules']=rules_from_itemsets(itemsets['Apriori'],len(baskets),confidence,lift)[:100]
    stats['parameters']={'support':support,'confidence':confidence,'lift':lift}
    return stats

import csv, io, json, sqlite3, os, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from collections import Counter, defaultdict
from analysis import analyze, parse_csv, LIMIT_BYTES
from algorithms import apriori, rules_from_itemsets
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'workspaces'
DATA.mkdir(exist_ok=True)
BUSINESSES={'tech':'Teknologji','grocery':'Supermarket','fashion':'Modë','furniture':'Mobileri','beauty':'Kozmetikë','sports':'Sport','pets':'Kafshë shtëpiake','custom':'Biznes i personalizuar (demo fillestare)'}
ACTIVE='tech'
DB=DATA/'tech.sqlite3' 
LOCK=threading.RLock()
MODEL={}
PARAMS={}
def connect():
    return sqlite3.connect(DB)
def init():
    with connect() as db:
        db.executescript('CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT UNIQUE, kind TEXT NOT NULL DEFAULT "unknown", category TEXT NOT NULL DEFAULT "Të tjera"); CREATE TABLE IF NOT EXISTS order_items(order_id TEXT, product_id INTEGER REFERENCES products(id), PRIMARY KEY(order_id,product_id)); CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);')
def replace_csv(raw):
    baskets,stats=parse_csv(raw)
    content=raw.decode('utf-8-sig') if isinstance(raw,bytes) else raw
    kinds={}; categories={}
    for row in csv.DictReader(io.StringIO(content)):
        name=(row.get('product') or '').strip()
        kind=(row.get('kind') or '').strip().lower()
        if name:
            if kind in ('device','accessory','product'): kinds[name]=kind
            categories[name]=(row.get('category') or 'Të tjera').strip() or 'Të tjera'
    with connect() as db:
        db.execute('DELETE FROM order_items'); db.execute('DELETE FROM products')
        names=sorted(set().union(*baskets)); db.executemany('INSERT INTO products(name,kind,category) VALUES(?,?,?)',[(n,kinds.get(n,'unknown' if ACTIVE=='tech' else 'product') if ACTIVE=='tech' else 'product',categories.get(n,'Të tjera')) for n in names]); ids=dict(db.execute('SELECT name,id FROM products'))
        db.executemany('INSERT INTO order_items VALUES(?,?)',[(str(i),ids[n]) for i,b in enumerate(baskets) for n in b])
    return stats
def demo():
    import random
    rng=random.Random(42); out=io.StringIO(); w=csv.writer(out);w.writerow(['order_id','product','quantity'])
    groups=[['Laptop','Mouse','Tastierë','Çantë laptopi'],['Telefon','Kover','Xham mbrojtës','Karikues'],['PC','Monitor','Tastierë','Mouse'],['Kufje','Kabllo USB','Karikues']]
    for i in range(600):
        g=rng.choice(groups); items=[g[0]] if rng.random()<.65 else [];items += [x for x in g[1:] if rng.random()<.65]
        for n in set(items or [g[-1]]):w.writerow([i,n,1])
    replace_csv(out.getvalue());
    with connect() as db:
        db.execute("UPDATE products SET kind='device' WHERE name IN ('Laptop','Telefon','PC','Monitor')");db.execute("UPDATE products SET kind='accessory' WHERE kind='unknown'")
def train(s=.002,c=.2,l=1):
    with connect() as db:
        rows=db.execute('SELECT o.order_id,p.name FROM order_items o JOIN products p ON p.id=o.product_id').fetchall()
        products=[dict(id=i,name=n,kind=k,category=cat) for i,n,k,cat in db.execute('SELECT id,name,kind,category FROM products ORDER BY name')]
        db.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',('parameters',json.dumps([s,c,l])))
    out=io.StringIO();w=csv.writer(out);w.writerow(['order_id','product']);w.writerows(rows)
    stats=analyze(out.getvalue(),s,c,l); baskets,_=parse_csv(out.getvalue()); rules=rules_from_itemsets(apriori(baskets,s),len(baskets),c,l)
    MODEL.clear();MODEL.update(stats=stats,products=products,rules=rules)
    return snapshot()
def snapshot():return dict(stats=MODEL['stats'],products=MODEL['products'],rule_count=len(MODEL['rules']),business=ACTIVE,businesses=BUSINESSES)
def switch(key, reset=False):
    global ACTIVE,DB
    if key not in BUSINESSES: raise ValueError('Biznes i pavlefshëm')
    ACTIVE=key; DB=DATA/(key+'.sqlite3'); init()
    with connect() as db:
        empty=not db.execute('SELECT 1 FROM order_items LIMIT 1').fetchone()
        saved=db.execute("SELECT value FROM settings WHERE key='parameters'").fetchone()
    if empty or reset:
        path=ROOT/'datasets'/((key if key!='custom' else 'fashion')+'.csv')
        replace_csv(path.read_bytes())
    return train(*(json.loads(saved[0]) if saved and not reset else [.002,.2,1]))
def recommend(ids):
    products={p['name']:p for p in MODEL['products']}; cart={p['name'] for p in products.values() if p['id'] in ids}; found={}
    for r in MODEL['rules']:
        if not set(r['left'])<=cart or len(r['right'])!=1:continue
        n=r['right'][0];p=products[n]
        if n in cart or (ACTIVE=='tech' and p['kind']!='accessory'):continue
        score=r['confidence']*r['lift']
        if n not in found or score>found[n]['score']:found[n]=dict(p,score=score,confidence=r['confidence'],lift=r['lift'],support=r['support'],because=r['left'])
    return sorted(found.values(),key=lambda x:-x['score'])[:8]
class Handler(BaseHTTPRequestHandler):
    def send(self,obj,code=200,html=False):
        b=obj.encode() if html else json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','text/html; charset=utf-8' if html else 'application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        with LOCK:
            if self.path=='/':return self.send((ROOT/'templates/index.html').read_text(encoding='utf-8'),html=True)
            if self.path=='/api/state':return self.send(snapshot())
            if self.path=='/health':return self.send({'status':'ok'})
            self.send({'error':'Not found'},404)
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<=size<=LIMIT_BYTES:raise ValueError('Maksimumi 12 MB')
            raw=self.rfile.read(size)
            with LOCK:
                if self.path!='/api/business' and self.headers.get('X-Workspace',ACTIVE)!=ACTIVE: raise ValueError('Biznesi aktiv ka ndryshuar; rifresko faqen.')
                if self.path=='/api/import':replace_csv(raw);return self.send(train())
                data=json.loads(raw or b'{}')
                if self.path=='/api/business':return self.send(switch(data['business']))
                if self.path=='/api/train':
                    s,c,l=[float(data[k]) for k in ('support','confidence','lift')]
                    if not .001<=s<=1 or not 0<=c<=1 or not 0<=l<=100:raise ValueError('Pragje të pavlefshme')
                    return self.send(train(s,c,l))
                if self.path=='/api/recommend':return self.send(recommend(data['cart']))
                if self.path=='/api/category':
                    if data['kind'] not in ('device','accessory','unknown','product'):raise ValueError('Kategori e pavlefshme')
                    with connect() as db:db.execute('UPDATE products SET kind=? WHERE id=?',(data['kind'],data['id']))
                    for p in MODEL['products']:
                        if p['id']==data['id']:p['kind']=data['kind']
                    return self.send(snapshot())
                if self.path=='/api/demo':return self.send(switch(ACTIVE,True))
                self.send({'error':'Not found'},404)
        except Exception as e:self.send({'error':str(e)},400)
if __name__=='__main__':
    switch('tech');port=int(os.getenv('PORT','8000'));print(f'http://127.0.0.1:{port}',flush=True);ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()

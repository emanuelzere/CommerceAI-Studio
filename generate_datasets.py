import csv, random
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'datasets'
GROUPS={
'fashion': [('Kostume','Zara kostum navy slim fit','Mango këmishë e bardhë','Massimo Dutti kravatë navy','Clarks këpucë Oxford','Rrip lëkure i zi'),('Veshje casual','Levi’s 501 Original Jeans','Uniqlo T-shirt Cotton','Converse Chuck Taylor','Rrip lëkure kafe'),('Veshje sportive','Nike Dri-FIT T-shirt','Nike Club Shorts','Nike Everyday Socks','Nike Brasilia çantë'),('Veshje dimërore','The North Face Nuptse Jacket','Uniqlo Heattech bluzë','Shall leshi gri','Doreza termike'),('Fustane','Mango fustan midi satin','Zara çantë e vogël','Sandale me takë beige','Vathë minimalistë'),('Këpucë','Adidas Samba OG','Adidas çorape crew','Crep Protect Spray','Lidhëse të bardha')],
'furniture':[('Dhomë gjumi','Krevat Oslo 160x200','Dyshek pocket 160x200','Komodinë Oslo','Set çarçafësh 160x200','Mbrojtëse dysheku 160x200'),('Dhomë ndenjeje','Divan Luna 3-vendësh','Tavolinë mesi Luna','Qilim beige 160x230','Jastëk dekorativ sage'),('Zyrë','Tavolinë pune Nordic 120cm','Karrige ergonomike Mesh','Llambë tavoline LED','Organizues kabllosh'),('Ngrënie','Tavolinë Milano 140cm','Karrige Milano oak','Mbulesë tavoline 140cm','Set pjatash qeramike'),('Magazinim','Dollap Verona 4 dyer','Varëse druri set 10','Kuti organizimi tekstili','Pasqyrë e gjatë'),('Ndriçim','Llambë dyshemeje Arc','Llambë LED E27 9W','Tavolinë anësore oak','Qilim gri 120x170')],
'beauty':[('Flokë','L’Oréal Elvive Dream Length Shampoo','L’Oréal Elvive Dream Length Conditioner','Elvive Dream Length Mask','Furçë flokësh Tangle Teezer'),('Fytyrë','CeraVe Hydrating Cleanser','CeraVe Moisturising Cream','La Roche-Posay Anthelios SPF50','Peshqir fytyre pambuku'),('Makeup','Maybelline Fit Me Foundation','Maybelline Fit Me Powder','Real Techniques Makeup Sponge','Garnier Micellar Water'),('Thonj','Essie Ballet Slippers','Essie Base Coat','Essie Top Coat','Limë thonjsh'),('Trup','Dove Deeply Nourishing Body Wash','Nivea Body Lotion','Dove Original Deodorant','Sfungjer dushi'),('Mjekër','Gillette Fusion5 Razor','Gillette Fusion5 Blades','Gillette Sensitive Shaving Gel','Nivea Men After Shave Balm')],
'sports':[('Tenis','Wilson Blade 98','Wilson US Open Tennis Balls','Wilson Pro Overgrip','Wilson Team Tennis Bag'),('Fitness','Dumbbell 10kg','Domyos Fitness Mat','Resistance Band Medium','Shishe uji 750ml'),('Vrap','Asics Gel-Cumulus 26','Nike Running Socks','Running Belt','Shishe uji 500ml'),('Çiklizëm','Trek Marlin 5','Giro Fixture Helmet','Topeak Mini Pump','Kryptonite Bike Lock'),('Futboll','Adidas Tiro League Ball','Adidas Shin Guards','Nike Football Socks','Pompa topi'),('Not','Speedo Biofuse 2.0 Goggles','Speedo Swim Cap','Peshqir mikrofibër','Çantë waterproof')],
'pets':[('Qen','Royal Canin Medium Adult 4kg','Pedigree Dentastix Medium','Lodër Kong Classic M','Qese higjienike qeni'),('Mace','Royal Canin Indoor 2kg','Whiskas Temptations Chicken','Lodër mace me pendë','Trixie tas mace'),('Higjienë mace','Catsan Hygiene 10L','Trixie litter tray','Lopatë për rërë','Qese për mbetje mace'),('Akuarium','Tetra Starter Line 54L','Tetra AquaSafe 100ml','TetraMin Flakes 100ml','Termometër akuariumi'),('Zogj','Versele-Laga Prestige Budgies 1kg','Trixie perch druri','Trixie tas zogjsh','Bllok mineral zogjsh'),('Brejtës','Versele-Laga Complete Cuni Adult','Shtrojë letre 10L','Shishe uji 250ml','Lodër druri brejtës')]
}
def generate():
 ROOT.mkdir(exist_ok=True)
 for idx,(key,groups) in enumerate(GROUPS.items()):
  rng=random.Random(840+idx)
  with (ROOT/f'{key}.csv').open('w',encoding='utf-8',newline='') as f:
   w=csv.writer(f);w.writerow(['order_id','product','quantity','kind','category'])
   for i in range(5000):
    g=rng.choice(groups); chosen=[g[1]] if rng.random()<.72 else []
    chosen += [p for p in g[2:] if rng.random()<.48]
    if not chosen:chosen=[rng.choice(g[1:])]
    if rng.random()<.10:
     other=rng.choice(groups); extra=rng.choice(other[1:]); chosen.append(extra)
    for p in sorted(set(chosen)):
     cat=next(a[0] for a in groups if p in a[1:]);w.writerow([f'{key.upper()}-{i+1:05}',p,1,'product',cat])
if __name__=='__main__':generate()

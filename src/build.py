"""Usage: python3 -I src/build.py CLIWOC21.tsv ne_110m_land.geojson   -> index.html"""
import sys, json, re, datetime as D, pathlib
import pandas as pd
here=pathlib.Path(__file__).resolve().parent
d=pd.read_csv(sys.argv[1],sep='\t',dtype=str,encoding_errors='replace')
d=d[(d.Year=='1790')&(d.ShipName!='MIÑO')]   # MIÑO's own transcriber says that voyage is really 1794
MEMO=['BiologyMemo','LifeOnBoard','CargoMemo','WarsAndFightsMemo','ShipAndRigMemo']
doy=lambda m,x:(D.date(1790,int(m),int(x))-D.date(1790,1,1)).days
T={}
for l in (here/'translations.txt').read_text().splitlines():
    if l and l[0]!='#':
        k,s,t=l.split('|',2); key=(s,doy(k[:2],k[2:])); assert key not in T,key; T[key]=t
NAMES={'DESCONOCIDO-18':'A Spanish squadron','GOUVERNEUR GENERAAL DE KLERK':'Gouverneur Generaal de Klerk','EARL OF MANSFIELD':'Earl of Mansfield','MARQUIS OF LANSDOWNE':'Marquis of Lansdowne','LA DESCUBIERTA Y ATREVIDA':'La Descubierta y Atrevida','EL AGUILA':'El Águila','EL CORTES':'El Cortés','EL PINZON':'El Pinzón','EL PATAGON':'El Patagón'}
ROUTE={'DESCONOCIDO-18':'Cádiz, on manoeuvres','EENSGEZINDHEID':'Texel to Paramaribo, then St Eustatius','EL AGUILA':'La Coruña – Montevideo','EL CORTES':'La Coruña – Havana mail','EL GRIMALDI':'La Coruña – Havana mail','EL PATAGON':'La Coruña – Havana mail','EL PINZON':'to Havana','PRINCIPE':'La Coruña – Havana mail','FAIRY':'Spithead, West Africa, St Thomas and home','FRANKENDAAL':'whaling, Rotterdam to Spitsbergen','HOOP':'whaling, Schiedam to Spitsbergen','GUARDIAN':'for the Cape, sinking since 24 December','HAVICK':'Trincomalee to Malacca','LA ATREVIDA':"Malaspina's expedition, coast of Chile",'LA DESCUBIERTA Y ATREVIDA':"Malaspina's expedition, Cádiz to Lima",'LA CAPRICIENSE':'Rochefort – Saint-Domingue','LA GRACIENSE':'Martinique to Rochefort','LA CANTABRIA':'Montevideo to La Coruña','LA DIANA':'La Coruña – Montevideo','LA LIEBRE':'Cádiz to Callao','VERGENOEGEN':'slave ship, Elmina to Suriname, then Middelburg','VREEDENBURG':'Surat, Ceylon and Cochin','SAN CARLOS':'exploring the coast of Alaska','YSTROOM':'Middelburg to the Cape','ZWAAN':'Middelburg to the Cape','CANDIA':'Hellevoetsluis to Batavia','UNIE':'Middelburg to Ceylon','GOEDE TROUW':'Vlissingen to the Cape','VEERE':'Batavia to Middelburg','GOUVERNEUR GENERAAL DE KLERK':'Batavia to Middelburg','SEAHORSE':'Gravesend – York Factory, Hudson Bay','THAMES':'Spithead to the East Indies','EARL TALBOT':'the Downs to China','EARL OF MANSFIELD':'Java to the Downs','GENERAL ELLIOT':'Java to the Downs','ELIZA':'Jamaica to Plymouth','MARQUIS OF LANSDOWNE':'the Downs to Java','POMONA':'Portland – Barbados','ROYAL CHARLOTTE':'the Downs to Sumatra','THISBE':'Spithead to Halifax','TRUSTY':'Plymouth to Barbados'}
WAY={'SAN CARLOS':[('0203',21.5,-105.5),('0324',49.8,-127.2),('0504',49.6,-126.6),('0524',60.5,-146.2),('0630',60.3,-147.3),('0704',59.4,-151.9),('0808',59.4,-151.9),('0815',57.2,-153.1),('0824',55,-143),('0901',49.6,-129),('0914',36.6,-122),('1025',36.6,-122)]}  # approximate, from the places the log names
ships=[];used=set()
for name,g in d.groupby('ShipName'):
    days={};known=[]
    for k,r in g.groupby([g.Month.astype(int),g.Day.astype(int)]):
        i=doy(*k); pos=r[['latitude','longitude']].astype(float).dropna()
        p=None
        if len(pos): p=[round(float(v),2) for v in pos.iloc[-1]]; known.append((i,*p))
        en=T.get((name,i)); cols=MEMO+(['EncRem','OtherRem'] if en else [])
        orig=[]
        for c in cols:
            for v in r[c].dropna():
                v=re.sub(r'\s+',' ',v).strip()
                if v and v not in orig: orig.append(v)
        if name=='GUARDIAN' and orig: auto=' '.join(orig).capitalize()+'.'; en=auto+(' '+en if en else '')
        if name=='FRANKENDAAL' and not en: orig=[]
        if en: used.add((name,i))
        elif orig: print('untranslated',name,k,orig)
        w=next((re.sub(r'\s+',' ',x).strip() for x in r.AllWindForces.dropna()),None)
        days[i]=[p,w,en,' · '.join(orig) or None]
    if name in WAY: known=[(doy(a[:2],a[2:]),b,c) for a,b,c in WAY[name]]
    known.sort()
    for i,v in days.items():
        if v[0]: v[0].append(1); continue
        b=[q for q in known if q[0]<=i]; a=[q for q in known if q[0]>=i]
        if a and b and a[0][0]-b[-1][0]<=(60 if name in WAY else 12) and a[0][0]!=b[-1][0]:
            t=(i-b[-1][0])/(a[0][0]-b[-1][0]); q=[b[-1][j]+t*(a[0][j]-b[-1][j]) for j in(1,2)]
        elif a or b: q=min(known,key=lambda z:abs(z[0]-i))[1:]
        else: continue
        v[0]=[round(float(x),2) for x in q]+[0]
    cap=g.Name1.dropna(); cap=cap.mode()[0].title() if len(cap) else ''
    cap=re.sub(r"\b(De|Van|Y|La)\b",lambda m:m[0].lower(),cap)
    ships.append(dict(n=NAMES.get(name,name.title()),nat=g.Nationality.iloc[0].title(),cap=cap,r=ROUTE[name],d=days))
print('unused translations:',sorted(set(T)-used))
ships.sort(key=lambda s:(min(s['d']),max(s['d'])))
land=[]
for f in json.load(open(sys.argv[2]))['features']:
    g=f['geometry']; P=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    for poly in P:
        for ring in poly: land.append('M'+'L'.join(f'{(x+180)/360*1000:.1f},{(84-y)/360*1000:.1f}' for x,y,*_ in ring)+'Z')
out=(here/'page.html').read_text().replace('/*DATA*/',json.dumps(ships,ensure_ascii=False,separators=(',',':'))).replace('/*LAND*/',''.join(land))
(here.parent/'index.html').write_text(out)
print(len(ships),'ships',sum(len(s['d']) for s in ships),'ship-days',sum(1 for s in ships for v in s['d'].values() if v[2]),'notes',len(out)//1024,'KB')

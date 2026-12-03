import os
HERE=os.path.dirname(os.path.abspath(__file__))
TXT=os.environ.get('H2_TXT_DIR',os.path.join(HERE,'..','source_txt'))+'/'
OUT=os.path.join(HERE,'output')+'/'
DOCS=os.path.join(HERE,'..','docs')+'/'
import re,json,sys
L=open(TXT+'Alarm_List_and_Setpoints.txt').read().split('\n')
hdr_lines=[i for i,l in enumerate(L) if re.match(r'^\s+LL\s+HH\s+LL',l)]
def cols(i):
    l=L[i]; names=['TLL','THH','LL','L','H','HH']
    pos=[m.start()+len(m.group())/2 for m in re.finditer(r'LL|HH|\bL\b|\bH\b',l)][:6]
    sp=L[i-1].index('SP')+1; rng=l.index('OPERATION')+8
    return dict(zip(names,pos)),sp,rng
rows=[];tagre=re.compile(r'(20-[A-Z]+-\d{5}[A-D]?)(?:\s*\((20-[A-Z]+-\d{5}[A-D]?(?:/B)?)\))?')
for i,l in enumerate(L):
    m=re.match(r'^\s*(0[0-2]\s+)?(\d{1,3})\s+(.*)$',l)
    if not m or 'V-' not in l: continue
    item=int(m.group(2))
    if item>123: continue
    h=max(x for x in hdr_lines if x<i); c,sp,rng=cols(h)
    tag=tagre.search(l)
    if not tag:
        for j in (i-1,i-2,i+1):
            tag=tagre.search(L[j]) 
            if tag: break
    desc_m=re.search(r'_SH\d+\s+(.+?)\s{3,}',l)
    desc=desc_m.group(1) if desc_m else ''
    dend=desc_m.end(1) if desc_m else 0
    vals={k:[] for k in c}; spv=[];rngv=[];unit=''
    for t in re.finditer(r'\S+(?: \S+)*',l):
        if t.start()<=dend: continue
        x=t.start()+len(t.group())/2
        if t.start()>=rng+5 or re.fullmatch(r'%.*|ºC|barg|bar|kg/h|mm/s|mmH2O|μS/cm|Gcal/h|-',t.group()) and t.start()>rng-10:
            if re.search(r'\d',t.group()) and t.start()<rng+15: rngv.append(t.group())
            else: unit=t.group()
            continue
        if t.start()>=sp-25 and abs(x-sp)<30: spv.append(t.group()); continue
        if t.start()>=rng-25: rngv.append(t.group()); continue
        k=min(c,key=lambda k:abs(c[k]-x)); vals[k].append(t.group())
    rows.append(dict(item=item,tag=tag.group(1) if tag else None,meas=tag.group(2) if tag else None,pid=re.search(r'(V-\S+_SH\d+)',l).group(1),desc=desc,**{k:' '.join(v) for k,v in vals.items()},SP=' '.join(spv),range=' '.join(rngv),unit=unit,rev=(m.group(1) or '').strip()))
json.dump(rows,open(OUT+'alarms.json','w'),indent=0,ensure_ascii=False)
for r in rows: print(r['item'],r['tag'],'|',r['desc'][:45],'| TLL',r['TLL'],'THH',r['THH'],'LL',r['LL'],'L',r['L'],'H',r['H'],'HH',r['HH'],'| SP',r['SP'],'|',r['range'],r['unit'])

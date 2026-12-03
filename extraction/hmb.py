import os
HERE=os.path.dirname(os.path.abspath(__file__))
TXT=os.environ.get('H2_TXT_DIR',os.path.join(HERE,'..','source_txt'))+'/'
OUT=os.path.join(HERE,'output')+'/'
DOCS=os.path.join(HERE,'..','docs')+'/'
import re,json
t=open(TXT+'FLOW_DIAGRAMS_WITH_HEAT_AND_MATERIAL_BALANCE.txt').read().split('\f')
cases={}
def nums(l): return [float(x.replace(',','.')) for x in re.findall(r'-?\d+,\d+|-?\d+\.\d+',l)]
for p in t:
    m=re.search(r'\((Design|Normal|Turndown|Max\. H2 Export) case\)',p)
    if not m: continue
    c=m.group(1); d=cases.setdefault(c,{})
    sl=re.search(r'STREAM Nº\s+(.*)',p).group(1).split()
    lines=p.split('\n')
    if 'GLOBAL' in p:
        for key,pat in [('m',r'^\s*Mass flow\s+kg/h'),('n',r'^\s*Molar flow\s+kmol/h'),('T',r'^\s*Temperature\s+ºC'),('P',r'^\s*Pressure\s+barg'),('vf',r'^\s*Vapor fraction')]:
            for l in lines:
                if re.match(pat,l):
                    v=nums(l)[-len(sl):]
                    for s,x in zip(sl,v): d.setdefault(s,{})[key]=x
                    break
    if 'Mole Frac' in p:
        i=[k for k,l in enumerate(lines) if l.strip().startswith('Mole Frac')][0]
        for l in lines[i+1:i+22]:
            mm=re.match(r'^\s*([A-Za-z0-9\.\-]+)\s+(.*)',l)
            if mm:
                v=nums(l)[-len(sl):]
                for s,x in zip(sl,v):
                    if x: d.setdefault(s,{})['y_'+mm.group(1)]=x
json.dump(cases,open(OUT+'hmb.json','w'),indent=1)
keys=['000','011','012','017','019','021','026','027','032','036','037','038','039','040','043','044','050','051','052','060','061','063','064','069','075','076','077','078','079','080','081','090','091']
for s in keys:
    row=[s]
    for c in ['Design','Normal','Turndown','Max. H2 Export']:
        x=cases[c].get(s,{}); row.append(f"{x.get('m','')}/{x.get('T','')}C/{x.get('P','')}")
    print(' | '.join(map(str,row)))

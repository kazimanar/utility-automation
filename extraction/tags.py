import os
HERE=os.path.dirname(os.path.abspath(__file__))
TXT=os.environ.get('H2_TXT_DIR',os.path.join(HERE,'..','source_txt'))+'/'
OUT=os.path.join(HERE,'output')+'/'
DOCS=os.path.join(HERE,'..','docs')+'/'
import re,glob,collections,json
docs={os.path.basename(f):open(f).read() for f in glob.glob(TXT+'*.txt')}
pat=re.compile(r'\b(?:20-)?([A-Z]{1,6})[- ]?(9[0-3]\d{3}[A-D]?)\b')
tags=collections.defaultdict(set)
for f,t in docs.items():
    for a,n in pat.findall(t): tags[f'{a}-{n}'].add(f.split('_')[0][:12])
pidnums=set(re.findall(r'\b(9[0-3]\d{3}[A-D]?)\b',docs['PID.txt']))
known=set(k.split('-')[1] for k in tags)
loops=collections.defaultdict(set)
for k in tags: loops[re.sub(r'[A-D]$','',k.split('-')[1])].add(k.split('-')[0])
print(len(tags),'tags',len(loops),'loops')
miss=sorted(n for n in pidnums if re.sub(r'[A-D]$','',n) not in loops)
print('P&ID-only numbers:',len(miss),miss)
json.dump({k:sorted(v) for k,v in tags.items()},open(OUT+'alltags.json','w'))
for l in sorted(loops): print(l,sorted(loops[l]))

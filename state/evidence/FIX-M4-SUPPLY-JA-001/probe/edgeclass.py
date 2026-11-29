import sys,re
from collections import Counter
rows=[]
for l in open(sys.argv[1]):
    m=re.match(r'(\S+?) \| (\w+)/(\w+) \| (\w+)/(\w+), req (\w+) \| min@t60: (.*)', l)
    if not m: continue
    rows.append(m.groups())
print('parsed edges:',len(rows))
cls=Counter(); bandcls=Counter()
for key,s30,s60,ok30,ok60,req,bot in rows:
    c='satisfied' if ok60=='true' else ('unseen-deadlock' if s60=='Unseen' else 'below-threshold')
    cls[c]+=1
    parts=key.split('.')
    band=parts[2] if len(parts)>2 else '?'
    bandcls[(band,c)]+=1
print(dict(cls)); print()
for k in sorted(bandcls): print(k, bandcls[k])
print()
print('--- unsatisfied edges with REAL evidence (below-threshold) ---')
n=0
for key,s30,s60,ok30,ok60,req,bot in rows:
    if ok60=='false' and s60!='Unseen':
        print(f'{key} @{s60} bottlenecks: {bot}'); n+=1
print('count:',n)

import csv
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent
with (root/'paired-cases.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
assert len(rows)==160 and len({r['pair_id'] for r in rows})==160
counts=defaultdict(lambda:[0,0,0,0,0])
for r in rows:
    a,b=int(r['mxfp8']),int(r['nvfp4']); assert a in (0,1) and b in (0,1)
    v=counts[r['section']];v[0]+=1;v[1]+=a;v[2]+=b;v[3]+=a and not b;v[4]+=b and not a
with (root/'paired-summary.csv').open(newline='',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        assert counts[r['section']]==[int(r[k]) for k in ('n','mxfp8_success','nvfp4_success','mxfp8_only','nvfp4_only')]
core=[r for r in rows if r['metric']=='correct']
assert len(core)==147
assert sum(int(r['mxfp8']) for r in core)==93
assert sum(int(r['nvfp4']) for r in core)==94
print('Validated: 160 paired rows; correctness-only totals 93/147 vs 94/147.')

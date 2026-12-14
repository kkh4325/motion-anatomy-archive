"""OpenSim 4.6 CMC writes cmc_states.sto with a broken header (name UNKNOWN, nRows=0, label line split after 'time').
Rewrite it as cmc_states_fixed.sto with a valid header so Storage/StatesTrajectory can read it."""
import sys
src=sys.argv[1]; dst=sys.argv[2]
L=open(src).read().split('\n'); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]
body=L[i+1:]
# join 'time' + following tab-started label line(s)
import re
labels=body[0].rstrip('\n'); j=1
while j<len(body) and not re.match(r'^\s*-?\d',body[j]):
    c=body[j].rstrip('\n'); labels+=(c if c.startswith('\t') else '\t'+c); j+=1
rows=[l for l in body[j:] if l.strip()]
ncol=len(labels.split('\t'))
hdr=f'cmc_states\nversion=1\nnRows={len(rows)}\nnColumns={ncol}\ninDegrees=no\nendheader\n'
open(dst,'w').write(hdr+labels+'\n'+'\n'.join(rows)+'\n')
print(f'{dst}: rows {len(rows)} cols {ncol}')

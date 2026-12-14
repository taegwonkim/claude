import re,json,sys
net=open(sys.argv[1]).read(); exp=json.load(open(sys.argv[2]))
got={}
for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "([^"]*)"\)(.*?)\)\s*(?=\(net |\)\s*\)\s*$)',net,re.S):
    name=m.group(1).lstrip('/')
    for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"',m.group(2)):
        got[(n.group(1),n.group(2))]=name
bad=0; total=0
for sh,ref,sym,val,dn,pins,dnp in exp['comps']:
    for p,n in pins.items():
        if n=='NC': continue
        total+=1
        g=got.get((ref,p))
        if g is None: print('MISSING',ref,p,n); bad+=1
        elif g.split('/')[-1]!=n: print('MISMATCH',ref,p,'expected',n,'got',g); bad+=1
# nets with single node
from collections import Counter
cnt=Counter(got.values())
singles=[k for k,v in cnt.items() if v<2]
print('checked pins',total,'errors',bad,'nets',len(cnt),'single-node nets',singles)

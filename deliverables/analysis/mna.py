import numpy as np
TWO_PI=2*np.pi
class Ckt:
    def __init__(s): s.el=[]; s.nodes={'0':-1}
    def n(s,x):
        if x not in s.nodes: s.nodes[x]=len(s.nodes)-1
        return s.nodes[x]
    def R(s,a,b,v): s.el.append(('Y',s.n(a),s.n(b),lambda w,v=v:1/v))
    def C(s,a,b,v,esr=0.0): s.el.append(('Y',s.n(a),s.n(b),lambda w,v=v,e=esr:1/(e+1/(1j*w*v))))
    def L(s,a,b,v,r=0.0): s.el.append(('Y',s.n(a),s.n(b),lambda w,v=v,r=r:1/(r+1j*w*v)))
    def E(s,out,fn,ctrl): s.el.append(('E',s.n(out),fn,[(s.n(c),k) for c,k in ctrl]))
    def V(s,out,val): s.el.append(('V',s.n(out),val))
    def solve(s,f):
        N=len(s.nodes)-1; srcs=[e for e in s.el if e[0] in 'EV']; M=N+len(srcs)
        A=np.zeros((M,M),complex); b=np.zeros(M,complex); w=TWO_PI*f; k=N
        for e in s.el:
            if e[0]=='Y':
                _,a,c,fn=e; y=fn(w)
                for i,j,sg in ((a,a,1),(c,c,1),(a,c,-1),(c,a,-1)):
                    if i>=0 and j>=0: A[i,j]+=sg*y
            else:
                o=e[1]; A[o,k]+=1; A[k,o]+=1
                if e[0]=='E':
                    g=e[2](1j*w)
                    for c,kk in e[3]:
                        if c>=0: A[k,c]-=g*kk
                else: b[k]=e[2]
                k+=1
        x=np.linalg.solve(A,b)
        return lambda nm: 0 if nm=='0' else x[s.nodes[nm]]

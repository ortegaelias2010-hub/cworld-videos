# Edit 09: Szenen und Zeiten
S=[('a',0.,3.24,30),('b',3.24,7.24,10),('c',7.24,11.03,10),('d',11.03,14.82,10),('e',14.82,18.45,10)]
FPS=60;N=1202;EYE=95;NF=N-EYE
def szene(t):
    for k,a,b,f in S:
        if t<b:return k,a,b,f
    return S[-1]
def keys(k):
    _,a,b,f=next(s for s in S if s[0]==k);n=int(-(-(b-a)*f//1));return [(i,min(i/f/(b-a),1.)) for i in range(n+1)]
def todo():return [(k,i,u) for k in 'bcdea' for i,u in keys(k)]
if __name__=='__main__':print(len(todo()),[(k,len(keys(k))) for k in 'abcde'])

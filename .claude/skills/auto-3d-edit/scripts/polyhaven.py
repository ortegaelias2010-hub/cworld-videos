#!/usr/bin/env python3
"""Freie Umgebungen, Oberflaechen und Modelle (CC0) von Poly Haven.
polyhaven.py suche hdris|textures|models WORT...
polyhaven.py hole NAME ORDNER [Aufloesung, z. B. 1k 4k 8k]
Freigabe noetig fuer api.polyhaven.com und dl.polyhaven.org"""
import sys,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
def curl(u,o=None):
    r=subprocess.run(['curl','-sfL','-m','300','-A','car-edit-script/1.0 (generic client)',*(['-o',o] if o else []),u],capture_output=True)
    if r.returncode:sys.exit(f'Fehler {r.returncode} bei {u}: gesperrt oder nicht vorhanden')
    return r.stdout
if len(sys.argv)<4:sys.exit(__doc__)
if sys.argv[1]=='suche':
    for k,v in json.loads(curl('https://api.polyhaven.com/assets?type='+sys.argv[2])).items():
        t=' '.join([k,*v.get('tags',[]),*v.get('categories',[])]).lower()
        if all(x.lower() in t for x in sys.argv[3:]):print(k,'|',', '.join(v.get('categories',[])))
else:
    n,ziel=sys.argv[2:4];q=sys.argv[4] if len(sys.argv)>4 else '4k';d=json.loads(curl('https://api.polyhaven.com/files/'+n));L=[]
    if 'hdri' in d:L=[(d['hdri'][q]['hdr']['url'],n+'.hdr')]
    elif 'Diffuse' in d:
        for m in('Diffuse','nor_gl','Rough','Displacement'):
            if m in d:x=d[m][q];f=x.get('jpg') or x.get('png');L.append((f['url'],m+'.'+f['url'].rsplit('.',1)[-1]))
    else:b=d['blend'][q]['blend'];L=[(b['url'],n+'.blend')]+[(v['url'],k) for k,v in b.get('include',{}).items()]
    wurzel=os.path.realpath(ziel)
    def lade(x):
        u,o=x;p=os.path.realpath(os.path.join(wurzel,o));assert p.startswith(wurzel+os.sep) and u.startswith('https://dl.polyhaven.org/'),x
        os.makedirs(os.path.dirname(p),exist_ok=True);curl(u,p);print(p,os.path.getsize(p))
    with ThreadPoolExecutor(6) as e:list(e.map(lade,L))

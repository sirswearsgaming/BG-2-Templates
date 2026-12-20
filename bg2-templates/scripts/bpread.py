import gzip,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bg2read import nbt
def read_bp(path):
    raw=open(path,'rb').read()
    try:raw=gzip.decompress(raw)
    except Exception:pass
    r=nbt(raw)
    X,Y,Z=r['size_x'],r['size_y'],r['size_z']
    sh=[]
    for v in r['blocks']:
        v&=0xffffffff;sh.append((v>>16)&0xffff);sh.append(v&0xffff)
    sh=sh[:X*Y*Z]
    pal=[(p['Name'],p.get('Properties') or {}) for p in r['palette']]
    return r,X,Y,Z,pal,sh   # index = y*Z*X + z*X + x

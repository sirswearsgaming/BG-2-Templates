#!/usr/bin/env python3
"""Summarise Building Gadgets templates (BG2 or old BG1 1.12-1.16): size, 100k check, fill, materials, blocks that paste empty.
Usage: info.py FILE_OR_FOLDER [...] [--json]"""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bg2read import load
import blocklib
DATA=('chest','barrel','sign','spawner','shulker','furnace','smoker','hopper','lectern','brewing','coloniesrack','namedgrave','banner')
def summary(path):
    t=load(path);W,H,D=t['size'];sp=W*H*D
    c=collections.Counter(t['pal'][b[3]][0] for b in t['blocks'])
    lib=blocklib.lib()
    return dict(file=os.path.basename(path),format=t['fmt'],name=t['name'],box=[W,H,D],spaces=sp,fits_100k=sp<=100000,
        blocks=len(t['blocks']),fill=round(len(t['blocks'])/sp,3),start=list(t['start']),
        materials=c.most_common(),pastes_empty=sorted(k for k in c if any(w in k for w in DATA) or 'needs data' in (lib.get(k,{}).get('tags') or [])),
        not_in_pack=sorted(k for k in c if k not in lib and k!='minecraft:water'))
def main():
    args=[a for a in sys.argv[1:] if not a.startswith('--')];js='--json' in sys.argv
    files=[]
    for a in args:
        files+= [os.path.join(d,f) for d,_,fs in os.walk(a) for f in sorted(fs) if f.endswith('.txt')] if os.path.isdir(a) else [a]
    out=[]
    for f in files:
        try:s=summary(f)
        except Exception as e:s=dict(file=f,error=str(e))
        out.append(s)
        if not js:
            if 'error' in s:print(f"{s['file']}: ERROR {s['error']}");continue
            print(f"{s['file']} [{s['format']}] box {'x'.join(map(str,s['box']))} = {s['spaces']:,} spaces ({'fits' if s['fits_100k'] else 'OVER 100k'}), {s['blocks']:,} blocks ({s['fill']:.0%} full), start {s['start']}")
            print('  '+', '.join(f"{k.split(':')[1]} {v}" for k,v in s['materials'][:10]))
            if s['pastes_empty']:print('  pastes empty:',', '.join(s['pastes_empty']))
            if s['not_in_pack']:print('  not in pack:',', '.join(s['not_in_pack']))
    if js:print(json.dumps(out,indent=1))
if __name__=='__main__':main()

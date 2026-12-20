#!/usr/bin/env python3
"""Move a template's paste point. BG2 places each block at (target block).above() + position, so
positions are relative to the block you look at. Modes:
  --bottom-center  lowest layer's centre sits one above the target (houses, towers)
  --top-center     top layer's centre is one above the target, everything hangs below (islands)
  --corner         min corner at the target (builds toward +X +Z and up)
  --offset X,Y,Z   add this to every position
Usage: reanchor.py IN.txt OUT.txt MODE [--name NAME]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bg2read import load
from bg2write import write
def main():
    a=sys.argv[1:];name=None
    if '--name' in a:i=a.index('--name');name=a[i+1];del a[i:i+2]
    src,dst,mode=a[0],a[1],a[2]
    t=load(src);sx,sy,sz=t['start']
    B={(x+sx,y+sy,z+sz):t['pal'][v] for x,y,z,v in t['blocks']}
    xs=[k[0] for k in B];ys=[k[1] for k in B];zs=[k[2] for k in B]
    if mode=='--offset':dx,dy,dz=map(int,a[3].split(','))
    elif mode=='--corner':dx,dy,dz=-min(xs),-min(ys),-min(zs)
    else:
        y=min(ys) if mode=='--bottom-center' else max(ys)
        lay=[(k[0],k[2]) for k in B if k[1]==y]
        cx=round(sum(p[0] for p in lay)/len(lay));cz=round(sum(p[1] for p in lay)/len(lay))
        dx,dz=-cx,-cz;dy=-y
    r=write(dst,name or t['name'],{(x+dx,y+dy,z+dz):v for (x,y,z),v in B.items()})
    print(r)
if __name__=='__main__':main()

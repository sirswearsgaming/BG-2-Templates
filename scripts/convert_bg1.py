#!/usr/bin/env python3
"""Convert an old Building Gadgets (1.12-1.16, header+base64 gzip body) template to Building Gadgets 2.
Usage: convert_bg1.py OLD.txt OUT.txt [--name NAME]
Notes: wall_torch -> torch item, double slabs count 2. Block states must still exist in 1.21.1 (check with info.py)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bg2read import load
from bg2write import write
def main():
    a=sys.argv[1:];name=None
    if '--name' in a:i=a.index('--name');name=a[i+1];del a[i:i+2]
    src,dst=a
    t=load(src)
    if not t['fmt'].startswith('BG1'):sys.exit('not an old-format template')
    blocks={(x,y,z):t['pal'][v] for x,y,z,v in t['blocks']}
    r=write(dst,name or t['name'] or os.path.basename(dst)[:-4],blocks)
    print(r)
if __name__=='__main__':main()

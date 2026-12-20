"""Block library for the ATM10 pack: names, shapes, average texture colours, valid properties.
Built by scanning every mod jar's blockstates, models and textures. Use it to colour previews,
check that a block exists in the pack, find a block's real properties, and pick nearest-colour swaps."""
import json,gzip,os
_HERE=os.path.dirname(os.path.abspath(__file__))
_LIB=None
def lib():
    global _LIB
    if _LIB is None:
        d=json.load(gzip.open(os.path.join(_HERE,'..','data','blocks_atm10.json.gz'),'rt'))
        f=d['fields'];_LIB={r[0]:dict(zip(f,r)) for r in d['rows']}
    return _LIB
def color(block_id,default=(140,140,140)):
    r=lib().get(block_id);return tuple(r['avg']) if r and r.get('avg') else default
def hexcolor(block_id):return '#%02x%02x%02x'%color(block_id)
def props(block_id):r=lib().get(block_id);return set(r['props']) if r else set()
def exists(block_id):return block_id in lib()
def _lab(c):
    def f(u):u/=255;return ((u+.055)/1.055)**2.4 if u>.04045 else u/12.92
    r,g,b=map(f,c);X=(r*.4124+g*.3576+b*.1805)/.9505;Y=r*.2126+g*.7152+b*.0722;Z=(r*.0193+g*.1192+b*.9505)/1.089
    h=lambda t:t**(1/3) if t>.008856 else 7.787*t+16/116
    return (116*h(Y)-16,500*(h(X)-h(Y)),200*(h(Y)-h(Z)))
def nearest(rgb,pool=None,suffix=None,namespace='minecraft',n=1):
    """Blocks closest in colour to rgb. pool: list of ids; or filter by id suffix (e.g. '_stairs') and namespace."""
    L=_lab(rgb)
    cands=pool or [k for k,r in lib().items() if r.get('avg') and (not namespace or k.startswith(namespace+':')) and (not suffix or k.endswith(suffix))]
    out=sorted(cands,key=lambda k:sum((a-b)**2 for a,b in zip(_lab(color(k)),L)))
    return out[:n] if n>1 else out[0]

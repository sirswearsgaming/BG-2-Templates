import os,sys,json,zipfile,collections,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bpread import read_bp
from bg2write import item_for,snbt
import blocklib
lib=blocklib.lib()
def lab(c):
    def f(u):u/=255;return ((u+.055)/1.055)**2.4 if u>.04045 else u/12.92
    r,g,b=map(f,c);X=(r*.4124+g*.3576+b*.1805)/.9505;Y=r*.2126+g*.7152+b*.0722;Z=(r*.0193+g*.1192+b*.9505)/1.089
    h=lambda t:t**(1/3) if t>.008856 else 7.787*t+16/116
    return (116*h(Y)-16,500*(h(X)-h(Y)),200*(h(Y)-h(Z)))
POOL={}
for suf in ('_stairs','_slab','_wall','_fence','_fence_gate','_trapdoor','_door'):
    POOL[suf]=[(k,lab(r['avg'])) for k,r in lib.items() if k.startswith('minecraft:') and k.endswith(suf) and r.get('avg') and not (suf=='_fence' and k.endswith('_gate'))]
def variant(M,suf):
    ns,n=M.split(':',1) if ':' in M else ('minecraft',M)
    bases=[n]
    for a,b in (('_planks',''),('_bricks','_brick'),('_tiles','_tile'),('_block',''),('s','')):
        if n.endswith(a):bases.append(n[:-len(a)]+b)
    if n.startswith('stripped_') and n.endswith(('_wood','_log')):bases.append(n[9:].rsplit('_',1)[0])
    if n.endswith(('_wood','_log')):bases.append(n.rsplit('_',1)[0])
    for b in bases:
        for cand in (f'{ns}:{b}{suf}',f'minecraft:{b}{suf}'):
            if cand in lib:return cand
    c=(lib.get(M) or {}).get('avg')
    if not c:return 'minecraft:spruce'+suf
    L=lab(c);return min(POOL[suf],key=lambda t:sum((a-b)**2 for a,b in zip(t[1],L)))[0]
VCACHE={}
def V(M,suf):
    k=(M,suf)
    if k not in VCACHE:VCACHE[k]=variant(M,suf)
    return VCACHE[k]
STAIR={'shingle','shingle_flat','shingle_flat_lower','shingle_steep','shingle_steep_lower','vanilla_stairs_compat'}
FULL={'framed','plain','double_crossed','one_crossed_lr','one_crossed_rl','up_gated','down_gated','side_framed','side_framed_horizontal','horizontal_plain','dynamic_timberframe','blockpillar','blockypillar','squarepillar'}
def keep(target,p,allowed=None):
    al=set((lib.get(target) or {}).get('props') or [])
    return {k:v for k,v in p.items() if k in al}
stats=collections.Counter()
def convert_block(n,p,td):
    if n=='structurize:blocksubstitution':return None
    if n.startswith('structurize:') and 'substitution' in n:stats['placeholder→stone']+=1;return ('minecraft:stone',{})
    if n.startswith('minecolonies:blockhut') or n=='minecolonies:decorationcontroller':stats['hut→stone']+=1;return ('minecraft:stone',{})
    if n in('minecolonies:blockwaypoint','minecolonies:blockconstructiontape'):return None
    if n.startswith('domum_ornamentum:'):
        b=n.split(':')[1]
        vals=list(td.values()) if td else []
        if b in STAIR or b in('shingle_slab','vanilla_slab_compat') or b.startswith('vanilla_') or b in('panel','fancy_trapdoors','fancy_door','post','blockpaperwall','blocktiledpaperwall') or b in FULL:
            M=vals[0] if vals else 'minecraft:spruce_planks'
            stats['domum→vanilla']+=1
            if b in STAIR:t=V(M,'_stairs');return (t,keep(t,p))
            if b=='shingle_slab':t=V(M,'_slab');return (t,{'type':'bottom','waterlogged':'false'})
            if b=='vanilla_slab_compat':t=V(M,'_slab');return (t,keep(t,p))
            if b=='vanilla_wall_compat':
                t=V(M,'_wall');q={k:({'true':'low','false':'none'}.get(v,v) if k in('east','north','south','west') else v) for k,v in p.items()};return (t,keep(t,q))
            if b=='vanilla_fence_compat':t=V(M,'_fence');return (t,keep(t,p))
            if b=='vanilla_fence_gate_compat':t=V(M,'_fence_gate');return (t,keep(t,p))
            if b in('vanilla_trapdoors_compat','fancy_trapdoors','panel'):t=V(M,'_trapdoor');return (t,keep(t,p))
            if b in('vanilla_doors_compat','fancy_door'):t=V(M,'_door');return (t,keep(t,p))
            if b=='post':t=V(M,'_fence');return (t,{})
            if b in('blockpaperwall','blocktiledpaperwall'):return ('minecraft:glass_pane',keep('minecraft:glass_pane',p))
            # full timber/frame blocks: infill (second texture) covers most of the face
            M2=vals[1] if len(vals)>1 and b in('framed','double_crossed','one_crossed_lr','one_crossed_rl','up_gated','down_gated','side_framed','side_framed_horizontal','horizontal_plain','dynamic_timberframe') else M
            return (M2 if M2 in lib else M,{})
    return (n,p)
def convert(path,root,zf):
    r,X,Y,Z,pal,sh=read_bp(path)
    ox=oy=oz=0
    po=(r.get('optional_data') or {}).get('structurize',{}).get('primary_offset')
    if po:ox,oy,oz=po['x'],po['y'],po['z']
    tes={(t['x'],t['y'],t['z']):t.get('textureData') for t in r['tile_entities'] if 'x' in t}
    cache={}
    out={}
    for i,v in enumerate(sh):
        n,p=pal[v]
        if n=='minecraft:air':continue
        x=i%X;z=(i//X)%Z;y=i//(X*Z)
        td=tes.get((x,y,z)) if n.startswith('domum_ornamentum:') else None
        key=(v,json.dumps(td,sort_keys=True) if td else '')
        if key not in cache:cache[key]=convert_block(n,p,td)
        b=cache[key]
        if b is None or b[0]=='minecraft:air':continue
        out[(x-ox,y-oy,z-oz)]=b
    if not out:return None
    rel=os.path.relpath(path,root)[:-10]
    style=rel.split(os.sep)[0]
    nm='MC '+style+' - '+os.path.basename(rel)
    xs=[k[0] for k in out];ys=[k[1] for k in out];zs=[k[2] for k in out]
    x0,x1,y0,y1,z0,z1=min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)
    W,H,D=x1-x0+1,y1-y0+1,z1-z0+1
    pl=['{Name:"minecraft:air"}'];idx={};grid=[0]*(W*H*D);items=collections.Counter()
    for (x,y,z),(n,p) in out.items():
        k=snbt(n,p)
        if k not in idx:idx[k]=len(pl);pl.append(k)
        grid[(x-x0)+W*((y-y0)+H*(z-z0))]=idx[k]
        it,c=item_for(n,p)
        if it:items[it]+=c
    sp='{blockstatemap:[%s],endpos:{X:%d,Y:%d,Z:%d},startpos:{X:%d,Y:%d,Z:%d},statelist:[I;%s]}'%(','.join(pl),x1,y1,z1,x0,y0,z0,','.join(map(str,grid)))
    req={'minecraft:Reference{ResourceKey[minecraft:item / %s]=%s}'%(k,k):v for k,v in sorted(items.items())}
    txt=json.dumps({'name':nm,'statePosArrayList':sp,'requiredItems':req},indent=2).replace('=','\\u003d')
    arc='MineColonies/'+rel.replace(os.sep,'/')+'.txt'
    zf.writestr(arc,txt)
    return dict(arc=arc,name=nm,style=style,cat=rel.split(os.sep)[1] if os.sep in rel else '',size=[W,H,D],blocks=len(out),items=items.most_common())
USAGE="""Convert MineColonies/Structurize blueprints to Building Gadgets 2 templates.
Usage: mc_convert.py SOURCE OUT.zip [--filter TEXT]
  SOURCE: the minecolonies jar, a folder of .blueprint files (style packs, your scans in
          <instance>/blueprints), or one .blueprint file.
Rules: 'keep existing' placeholders -> air; solid/fluid/tag placeholders -> stone; hut blocks and
decoration controllers -> stone (marks where the real hut goes); waypoints/construction tape removed;
retexturable Domum Ornamentum blocks -> vanilla stairs/slab/wall/fence/door/trapdoor/full block in the
material recorded in the block's textureData (nearest-colour vanilla variant when none exists).
Templates are anchored on the blueprint's primary offset (the hut position): the hut spot lands on the
block you paste at. Writes MineColonies/<style>/<category>/<name>.txt inside the zip, plus index.json."""
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2:sys.exit(USAGE)
    flt=None
    if '--filter' in a:i=a.index('--filter');flt=a[i+1];del a[i:i+2]
    src,dst=a[0],a[1]
    import tempfile
    if src.endswith('.jar'):
        tmp=tempfile.mkdtemp();zipfile.ZipFile(src).extractall(tmp,[n for n in zipfile.ZipFile(src).namelist() if n.startswith('blueprints/') and n.endswith('.blueprint')])
        root=os.path.join(tmp,'blueprints','minecolonies') if os.path.isdir(os.path.join(tmp,'blueprints','minecolonies')) else os.path.join(tmp,'blueprints')
    elif os.path.isdir(src):root=src
    else:root=os.path.dirname(src)
    files=sorted(os.path.join(d,f) for d,_,fs in os.walk(root) for f in fs if f.endswith('.blueprint')) if os.path.isdir(src) or src.endswith('.jar') else [src]
    if flt:files=[f for f in files if flt in f]
    t=time.time();index=[]
    with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zf:
        for i,f in enumerate(files):
            try:
                r=convert(f,root,zf)
                if r:index.append(r)
            except Exception as e:print('ERR',f,e)
            if i and i%1000==0:print(i,round(time.time()-t),'s',flush=True)
        zf.writestr('MineColonies/index.json',json.dumps(index))
    print('done',len(index),'templates in',round(time.time()-t),'s',dict(stats))

import json,collections
WALL={'minecraft:wall_torch':'minecraft:torch','minecraft:soul_wall_torch':'minecraft:soul_torch','minecraft:redstone_wall_torch':'minecraft:redstone_torch'}
SKIP_ITEM={'minecraft:air','minecraft:water','minecraft:lava','minecraft:fire','minecraft:bubble_column'}
def item_for(n,p):
    if n in SKIP_ITEM:return None,0
    if p.get('half')=='upper' and ('door' in n or 'tall' in n or 'large_fern' in n or n.endswith(('sunflower','lilac','rose_bush','peony'))):return None,0
    if p.get('part')=='head' and n.endswith('_bed'):return None,0
    if n in WALL:return WALL[n],1
    if '_wall_sign' in n:return n.replace('_wall_sign','_sign'),1
    if '_wall_hanging_sign' in n:return n.replace('_wall_hanging_sign','_hanging_sign'),1
    if n.endswith('_wall_banner'):return n.replace('_wall_banner','_banner'),1
    if n.endswith('_wall_head') or n.endswith('_wall_skull'):return n.replace('_wall_',''),1
    if n=='minecraft:dirt_path':return 'minecraft:dirt',1
    if n=='minecraft:farmland':return 'minecraft:dirt',1
    if n.endswith('_slab') and p.get('type')=='double':return n,2
    return n,1
def snbt(n,p):
    return '{Name:"%s"%s}'%(n,(',Properties:{'+','.join('%s:"%s"'%kv for kv in sorted(p.items()))+'}') if p else '')
def write(path,name,blocks):
    """blocks: dict (x,y,z)->(name,props) in paste-relative coords"""
    xs=[k[0] for k in blocks];ys=[k[1] for k in blocks];zs=[k[2] for k in blocks]
    x0,x1,y0,y1,z0,z1=min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)
    W,H,D=x1-x0+1,y1-y0+1,z1-z0+1
    pal=['{Name:"minecraft:air"}'];idx={};grid=[0]*(W*H*D);items=collections.Counter()
    for (x,y,z),(n,p) in blocks.items():
        k=snbt(n,p)
        if k not in idx:idx[k]=len(pal);pal.append(k)
        grid[(x-x0)+W*((y-y0)+H*(z-z0))]=idx[k]
        it,c=item_for(n,p)
        if it:items[it]+=c
    sp='{blockstatemap:[%s],endpos:{X:%d,Y:%d,Z:%d},startpos:{X:%d,Y:%d,Z:%d},statelist:[I;%s]}'%(','.join(pal),x1,y1,z1,x0,y0,z0,','.join(map(str,grid)))
    req={'minecraft:Reference{ResourceKey[minecraft:item / %s]=%s}'%(k,k):v for k,v in sorted(items.items())}
    txt=json.dumps({'name':name,'statePosArrayList':sp,'requiredItems':req},indent=2).replace('=','\\u003d')
    open(path,'w').write(txt)
    return dict(size=(W,H,D),spaces=W*H*D,blocks=len(blocks),start=(x0,y0,z0),end=(x1,y1,z1))

import json,re,base64,gzip,struct,collections
def parse_bg2(sp):
    m=re.search(r'blockstatemap:\[(.*)\],endpos:\{X:(-?\d+),Y:(-?\d+),Z:(-?\d+)\},startpos:\{X:(-?\d+),Y:(-?\d+),Z:(-?\d+)\},statelist:\[I;([^\]]*)\]',sp,re.S)
    bm=m.group(1)
    ents=[];depth=0;cur=''
    for ch in bm:
        if ch=='{':depth+=1
        if ch=='}':depth-=1
        if ch==',' and depth==0: ents.append(cur);cur='';continue
        cur+=ch
    if cur:ents.append(cur)
    pal=[]
    for e in ents:
        n=re.search(r'Name:"([^"]+)"',e).group(1)
        props=dict(re.findall(r'(\w+):"([^"]*)"',e.split('Properties:',1)[1])) if 'Properties:' in e else {}
        pal.append((n,props))
    e=tuple(map(int,m.group(2,3,4)));s=tuple(map(int,m.group(5,6,7)))
    sl=[int(v) for v in m.group(8).split(',') if v.strip()]
    return pal,s,e,sl
def nbt(raw):
    p=[0]
    def u(f,n):v=struct.unpack('>'+f,raw[p[0]:p[0]+n])[0];p[0]+=n;return v
    def rs():n=u('H',2);s=raw[p[0]:p[0]+n].decode('utf-8','replace');p[0]+=n;return s
    def rd(t):
        if t==1:return u('b',1)
        if t==2:return u('h',2)
        if t==3:return u('i',4)
        if t==4:return u('q',8)
        if t==5:return u('f',4)
        if t==6:return u('d',8)
        if t==7:n=u('i',4);v=raw[p[0]:p[0]+n];p[0]+=n;return list(v)
        if t==8:return rs()
        if t==9:et=u('b',1);n=u('i',4);return [rd(et) for _ in range(n)]
        if t==10:
            o={}
            while True:
                tt=u('b',1)
                if tt==0:return o
                k=rs();o[k]=rd(tt)
        if t==11:n=u('i',4);return [u('i',4) for _ in range(n)]
        if t==12:n=u('i',4);return [u('q',8) for _ in range(n)]
    t=u('b',1);rs();return rd(t)
def load(path):
    j=json.load(open(path,encoding='utf-8'))
    if 'statePosArrayList' in j:
        pal,s,e,sl=parse_bg2(j['statePosArrayList'])
        W,H,D=[e[i]-s[i]+1 for i in range(3)]
        blocks=[]
        for i,v in enumerate(sl):
            if v and pal[v][0]!='minecraft:air':
                x=i%W;y=(i//W)%H;z=i//(W*H);blocks.append((x,y,z,v))
        return dict(fmt='BG2',name=j.get('name',''),pal=pal,start=s,end=e,size=(W,H,D),blocks=blocks,req=j.get('requiredItems',{}))
    if 'header' in j and 'body' in j:
        raw=base64.b64decode(j['body'])
        try:raw=gzip.decompress(raw)
        except Exception:pass
        root=nbt(raw);bb=j['header']['bounding_box']
        W,H,D=bb['max_x']-bb['min_x']+1,bb['max_y']-bb['min_y']+1,bb['max_z']-bb['min_z']+1
        pal=[('minecraft:air',{})]+[(d['state']['Name'],d['state'].get('Properties') or {}) for d in root['data']]
        blocks=[((v>>24)&0xff,(v>>16)&0xff,v&0xff,((v>>40)&0xff)+1) for v in root['pos']]
        return dict(fmt='BG1 '+j['header'].get('mc_version',''),name=j['header'].get('name',''),author=j['header'].get('author',''),pal=pal,start=(0,0,0),end=(W-1,H-1,D-1),size=(W,H,D),blocks=blocks,req={})
    raise ValueError('unknown format')

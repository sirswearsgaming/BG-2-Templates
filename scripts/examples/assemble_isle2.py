"""Worked example: join three island scans copied from different corners into one island.
Steps: align pieces by matching layer outlines (the topper's bottom layer = the middle's top layer, shifted 5 in X);
fill a missing section between bottom and middle by blending signed-distance fields of the two outlines over N layers
(N chosen so the radius grows at the same rate as above and below); round off faces clipped by the copy box;
extend clipped terrain; re-measure all pieces from one anchor (surface centre) and write one template per piece,
each under 100k. Usage: assemble_isle2.py SCAN_FOLDER OUT_FOLDER. Adapt the offsets (TDX, N) for other islands."""
import sys,os,json,collections,numpy as np
from scipy.ndimage import distance_transform_edt as edt
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from bg2read import load
from bg2write import write
D=sys.argv[1] if len(sys.argv)>1 else './'  # folder holding the three Isle 2 scans
def H(*a):
    n=1469598103934665603
    for v in a:n=((n^(int(v)&0xffffffff))*1099511628211)&0xffffffffffffffff
    return (n>>11)/2**53
def blocks(f):
    t=load(D+f+'.txt');return t,{(x,y,z):t['pal'][v] for x,y,z,v in t['blocks']}
tb,B=blocks('Isle Bot 2');tm,M=blocks('Isle Mid 2');tt,T=blocks('Isle Topper 2')
N=13; TDX,TDZ=5,0
W={}  # global model: (mx,Y,mz)->(name,props)  piece tag in P
P={}
def put(k,v,piece):W[k]=v;P[k]=piece
# mid: Y=my-24
for (x,y,z),v in M.items():put((x,y-24,z),v,'mid')
# topper: y0 merges into mid top
for (x,y,z),v in T.items():
    k=(x+TDX,y,z+TDZ);put(k,v,'mid' if y==0 else 'top')
# bottom
for (x,y,z),v in B.items():put((x,y-33-25-N,z),v,'bot')
ORIG={k:v for k,v in W.items()}
# ---- gap: SDF morph between bot top and mid bottom ----
G=60;off=3
def mask(cells):
    m=np.zeros((G,G),bool)
    for x,z in cells:m[x+off,z+off]=True
    return m
s0=mask([(x,z) for (x,y,z) in B if y==33]);s1=mask([(x,z) for (x,y,z) in M if y==0])
sd=lambda m:edt(~m)-edt(m)
d0,d1=sd(s0),sd(s1)
gap=[]
for k in range(1,N+1):
    t=k/(N+1);d=(1-t)*d0+t*d1
    Y=-25-N+k
    cells={(int(i)-off,int(j)-off) for i,j in zip(*np.nonzero(d<=0))}
    gap.append((Y,cells))
def surf(x,y,z):
    r=H(x,y,z,7)
    return ('minecraft:stone',{}) if r<.80 else ('minecraft:andesite',{}) if r<.93 else ('minecraft:tuff',{}) if r<.98 else ('minecraft:cobblestone',{})
for Y,cells in gap:
    for (x,z) in cells:
        edge=any((x+dx,z+dz) not in cells for dx,dz in((1,0),(-1,0),(0,1),(0,-1)))
        put((x,Y,z),surf(x,Y,z) if edge else ('minecraft:stone',{}),'gap')
# ---- round off clipped faces of the middle (box faces x=0, z=0, z=48) ----
skirt=0
for my in range(0,25):
    Y=my-24;k=max(0,min(3,round((my-12)/4)))
    if not k:continue
    layer={(x,z) for (x,y,z) in M if y==my}
    for (x,z) in list(layer):
        dirs=[]
        if x==0:dirs.append((-1,0))
        if z==0:dirs.append((0,-1))
        if z==48:dirs.append((0,1))
        for dx,dz in dirs:
            for d in range(1,k+1):
                kk=(x+dx*d,Y,z+dz*d)
                if kk in W:continue
                put(kk,('minecraft:grass_block',{'snowy':'false'}) if Y==0 else surf(*kk),'mid');skirt+=1
# ---- extend topper terrain over the clipped strips (mx<5, mx>44) ----
TERR={'minecraft:stone','minecraft:dirt','minecraft:grass_block','minecraft:moss_block','minecraft:cobblestone','minecraft:coarse_dirt','minecraft:dirt_path','minecraft:mossy_cobblestone','minecraft:andesite'}
top0={(x,z) for (x,Y,z) in W if Y==0}
ext=0
def col(mx,mz):
    return [(Y,W[(mx,Y,mz)]) for Y in range(1,5) if (mx,Y,mz) in W and W[(mx,Y,mz)][0] in TERR]
for (x,z) in top0:
    if TDX<=x<=TDX+39 and 0<=z<=48:continue
    ex=TDX if x<TDX else TDX+39 if x>TDX+39 else x
    ez=min(48,max(0,z))
    stack=col(ex,ez) or col(ex,min(48,max(0,ez+(1 if z<24 else -1))))
    dist=abs(x-ex)+abs(z-ez)
    drop=dist//3
    for Y,(n,p) in stack:
        if Y>len(stack)-drop:break
        if (x,Y,z) in W:continue
        if n=='minecraft:dirt_path':n,p='minecraft:grass_block',{'snowy':'false'}
        put((x,Y,z),(n,p),'top');ext+=1
# grass on exposed new tops, a sprinkle of short grass
for (x,Y,z),(n,p) in list(W.items()):
    if P[(x,Y,z)] in('top','mid') and Y>=0 and (x,Y+1,z) not in W and n in('minecraft:dirt',) and (x,Y,z) not in T:
        W[(x,Y,z)]=('minecraft:grass_block',{'snowy':'false'})
for (x,Y,z),(n,p) in list(W.items()):
    if n=='minecraft:grass_block' and Y>=0 and (x,Y+1,z) not in W and H(x,Y,z,3)<.18 and not(TDX<=x<=TDX+39 and 0<=z<=48):
        put((x,Y+1,z),('minecraft:short_grass',{}),'top')
# ---- anchor: centre of the middle's footprint, surface layer at Y=0 ----
cx=int(round(float(np.mean([x for (x,Y,z) in W if Y==0]))));cz=int(round(float(np.mean([z for (x,Y,z) in W if Y==0]))))
pieces={}
for k,v in W.items():pieces.setdefault(P[k],{})[(k[0]-cx,k[1],k[2]-cz)]=v
names={'bot':'Isle 2 - 1 Bottom','gap':'Isle 2 - 2 Gap (new)','mid':'Isle 2 - 3 Middle','top':'Isle 2 - 4 Top'}
out={}
import os;OUT=sys.argv[2] if len(sys.argv)>2 else 'isle2';os.makedirs(OUT,exist_ok=True)
for key in ('bot','gap','mid','top'):
    r=write(os.path.join(OUT,names[key]+'.txt'),names[key],pieces[key]);out[key]=r
    print(names[key],r)
print('skirt',skirt,'ext',ext,'anchor',cx,cz,'gap layers',[len(c) for _,c in gap])
json.dump({f'{k[0]-cx},{k[1]},{k[2]-cz}':[v[0],P[k],int(ORIG.get(k)!=v)] for k,v in W.items()},open(os.path.join(OUT,'model.json'),'w'))

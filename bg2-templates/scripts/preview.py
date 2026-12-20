#!/usr/bin/env python3
"""Make a self-contained HTML 3D preview of one or more templates (BG2 or BG1): colours from the pack's
block library, buried blocks skipped, layer slider, material list. Publish it as an artifact or open it.
Usage: preview.py OUT.html FILE_OR_FOLDER [...] [--title TITLE]"""
import sys,os,json,collections,html
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bg2read import load
import blocklib
SEEW=('glass','leaves','vine','fern','flower','water','web','pane','torch','lantern','slab','stairs','fence','wall','trapdoor','door','sign','carpet','button','plate','rail','ladder','bars','chain','rod','cluster','bud','sapling','bush','coral','candle','lichen','roots','dripleaf','azalea','snow','bed','banner','pot','campfire','chest','barrel','rack','short_grass','tall_grass','lever','scaffold')
SEE=lambda n:any(w in n for w in SEEW) and 'grass_block' not in n and 'netherrack' not in n
def shape(n):
    if '_slab' in n:return 'slab'
    if any(w in n for w in ('short_grass','tall_grass','fern','flower','vine','sapling','bush','torch','button','rail','carpet','dripleaf','lichen','pressure_plate','sign','banner')):return 'small'
    if any(w in n for w in ('fence','_wall','pane','bars','chain','ladder','lantern')):return 'thin'
    return 'full'
def pack(path):
    t=load(path);W,H,D=t['size'];occ={(x,y,z):t['pal'][v][0] for x,y,z,v in t['blocks']}
    pidx={};pl=[];cells=[]
    for (x,y,z),n in occ.items():
        if all((x+a,y+b,z+c) in occ and not SEE(occ[(x+a,y+b,z+c)]) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):continue
        if n not in pidx:pidx[n]=len(pl);pl.append([n,blocklib.hexcolor(n) if n!='minecraft:water' else '#3c5ac8',shape(n)])
        cells.append(f'{x},{y},{z},{pidx[n]}')
    c=collections.Counter(occ.values())
    return dict(name=t['name'] or os.path.basename(path)[:-4],W=W,H=H,D=D,pal=pl,cells=';'.join(cells),blocks=len(occ),
                mats=[[k,v,blocklib.hexcolor(k)] for k,v in c.most_common()])
PAGE='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__T__</title>
<style>:root{color-scheme:light dark;--bg:light-dark(#eef1f2,#111417);--ink:light-dark(#141a1d,#e6ebee);--line:light-dark(#d3dade,#2a333a);--panel:light-dark(#fff,#181e22)}*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{display:grid;grid-template-columns:minmax(0,1fr) 300px;min-height:100vh}@media(max-width:800px){main{grid-template-columns:minmax(0,1fr)}#v{height:60vh}}#v{position:relative;min-height:400px}#v canvas{display:block;width:100%;height:100%}
aside{padding:16px;background:var(--panel);border-left:1px solid var(--line)}h1{font-size:20px;margin:0 0 8px}select,input{width:100%;font:inherit;min-height:40px}.r{display:grid;grid-template-columns:16px minmax(0,1fr) auto;gap:8px;padding:4px 0;border-top:1px solid var(--line);font-size:13px}.s{width:16px;height:16px;border-radius:3px}</style></head>
<body><main><div id="v"></div><aside><h1>__T__</h1><select id="pick" aria-label="Template"></select><p id="meta"></p><label for="lay">Layers up to</label><input id="lay" type="range" min="0" value="0"><div id="mats"></div></aside></main>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script><script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>{const DATA=__D__;const v=document.getElementById('v'),scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,1,.5,4000),ren=new THREE.WebGLRenderer({antialias:true,alpha:true});ren.setPixelRatio(Math.min(devicePixelRatio,2));v.appendChild(ren.domElement);
const ctl=new THREE.OrbitControls(cam,ren.domElement);ctl.enableDamping=true;scene.add(new THREE.HemisphereLight(0xffffff,0x5a6470,.85));const sun=new THREE.DirectionalLight(0xffffff,.6);sun.position.set(60,120,40);scene.add(sun);
const G={full:new THREE.BoxGeometry(1,1,1),slab:new THREE.BoxGeometry(1,.5,1),small:new THREE.BoxGeometry(.5,.6,.5),thin:new THREE.BoxGeometry(.3,1,.3)},OY={full:0,slab:-.25,small:-.2,thin:0};let ms=[];const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function show(i){const d=DATA[i];ms.forEach(m=>scene.remove(m));ms=[];const by={};for(const s of d.cells.split(';')){if(!s)continue;const a=s.split(',').map(Number);(by[a[3]]=by[a[3]]||[]).push(a)}const m4=new THREE.Matrix4();
for(const p in by){const [n,hex,sh]=d.pal[p],a=by[p].sort((u,w)=>u[1]-w[1]);const glow=/froglight|shroomlight|lantern|glowstone|torch|lamp/.test(n),see=/glass|leaves|water|cobweb|pane/.test(n);const m=new THREE.InstancedMesh(G[sh],new THREE.MeshLambertMaterial({color:hex,transparent:see,opacity:see?.75:1,emissive:glow?new THREE.Color(hex).multiplyScalar(.5):0}),a.length);
a.forEach((q,j)=>{m4.makeTranslation(q[0]-d.W/2+.5,q[1]-d.H/2+.5+OY[sh],q[2]-d.D/2+.5);m.setMatrixAt(j,m4)});m.userData.ys=a.map(q=>q[1]);scene.add(m);ms.push(m)}
const lay=document.getElementById('lay');lay.max=d.H-1;lay.value=d.H-1;const r=Math.max(d.W,d.H,d.D);cam.position.set(r*1.05,r*.8,r*1.15);ctl.target.set(0,0,0);ctl.update();
document.getElementById('meta').textContent=`${d.W} × ${d.H} × ${d.D} box · ${d.blocks.toLocaleString()} blocks`;document.getElementById('mats').innerHTML=d.mats.map(m=>`<div class="r"><span class="s" style="background:${m[2]}"></span><span>${esc(m[0])}</span><b>${m[1].toLocaleString()}</b></div>`).join('')}
document.getElementById('lay').oninput=e=>{const y=+e.target.value;ms.forEach(m=>{let n=0;while(n<m.userData.ys.length&&m.userData.ys[n]<=y)n++;m.count=n})};
const pk=document.getElementById('pick');pk.innerHTML=DATA.map((d,i)=>`<option value="${i}">${esc(d.name)}</option>`).join('');pk.hidden=DATA.length<2;pk.onchange=()=>show(+pk.value);
const sz=()=>{ren.setSize(v.clientWidth,v.clientHeight,false);cam.aspect=v.clientWidth/v.clientHeight;cam.updateProjectionMatrix()};new ResizeObserver(sz).observe(v);sz();show(0);(function L(){ctl.update();ren.render(scene,cam);requestAnimationFrame(L)})()}</script></body></html>'''
def main():
    a=sys.argv[1:];title='Template preview'
    if '--title' in a:i=a.index('--title');title=a[i+1];del a[i:i+2]
    out,srcs=a[0],a[1:];files=[]
    for s in srcs:files+=[os.path.join(d,f) for d,_,fs in os.walk(s) for f in sorted(fs) if f.endswith('.txt')] if os.path.isdir(s) else [s]
    data=[pack(f) for f in files]
    open(out,'w').write(PAGE.replace('__T__',html.escape(title)).replace('__D__',json.dumps(data,separators=(',',':')).replace('<','\\u003c')))
    print(out,len(data),'templates')
if __name__=='__main__':main()

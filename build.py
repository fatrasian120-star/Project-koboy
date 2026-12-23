import re
# ---- locations built from the blocks of scene.py, then new sets
src=open(os.path.join(HERE,"scene.py")).read()
marks=["# ground with painted","def clump(","# fence","# barn built","# trees","# layered mesas","# salt mountain","# props","# clouds","# sky","def sun("]
pos_=[src.index(m) for m in marks]
exec(src[:pos_[0]])
names=["ground","scatter","fence","barn","trees","mesa","salt","props","clouds","sky"]
SEG={n:compile(src[pos_[i]:pos_[i+1]],n,"exec") for i,n in enumerate(names)}
exec(src[pos_[-1]:])
exec(SEG["sky"])
OX={"ranch":0,"padang":1000,"gurun":2000,"gudang":3000,"telaga":4000}
def shifted(name,fn):
    old=set(col.objects); fn()
    for o in set(col.objects)-old:
        if o.parent is None: o.location.x+=OX[name]
def run(*n):
    for k in n: exec(SEG[k],globals())
MILLS=[]
def windmill(x,y,h=4.2):
    z=height(x,y)
    for sx in (-1,1):
        for sy in (-1,1): limb((x+sx*.8,y+sy*.8,z),(x+sx*.12,y+sy*.12,z+h),.07,.05)
    for k in (1,2,3):
        t=k/4; r=.8-.68*t
        for a,b in (((-r,-r),(r,-r)),((r,-r),(r,r)),((r,r),(-r,r)),((-r,r),(-r,-r))): limb((x+a[0],y+a[1],z+h*t),(x+b[0],y+b[1],z+h*t),.035,.035)
    hub=bpy.data.objects.new("hub",None); col.objects.link(hub); hub.location=(x,y-.25,z+h+.1); MILLS.append(hub)
    tin=pmat("tin",[(.4,"#8f9aa3"),(.6,"#d5d9dc")],6,rough=.4)
    for i in range(14):
        a=6.283*i/14
        o=box((0,0,0),(.2,.03,.8),tin); o.parent=hub; o.location=(math.sin(a)*.75,0,math.cos(a)*.75); o.rotation_euler=(0,a,.35)
def pond(x,y,rx,ry):
    n=48; v=[(x+math.cos(6.283*i/n)*rx*(1+.1*math.sin(i*.9)),y+math.sin(6.283*i/n)*ry*(1+.1*math.cos(i*1.3)),height(x,y)+.06) for i in range(n)]
    obj("pond",v,[tuple(range(n))],mat("pw","#2f6a80",rough=.03))
    for i in range(n):
        o=inst(random.choice(rocks),(v[i][0],v[i][1],v[i][2]-.02),random.uniform(.07,.16)); o.scale.z*=.6
def tallgrass(n,x0,x1,y0,y1,keep):
    for _ in range(n):
        x=random.uniform(x0,x1); y=random.uniform(y0,y1)
        if keep(x,y): continue
        inst(random.choice(clumps),(x,y,height(x,y)-.02),random.uniform(1.0,1.9))
def ranch(): run("ground","scatter","fence","barn","trees","mesa","salt","props","clouds")
def padang():
    run("ground","scatter","trees","mesa","clouds")
    for i in range(len(g.data.attributes["grass"].data)): g.data.attributes["grass"].data[i].value=1.0
    tallgrass(2600,-7,7,-2,14,lambda x,y:abs(x)<.5 and -1.5<y<.2)
    for _ in range(260):
        x=random.uniform(-5,5); y=random.uniform(-1,10); inst(random.choice(fl),(x,y,height(x,y)+.03),1.3)
    windmill(-3.4,13); pond(3.6,8,2.2,1.6)
def gurun():
    run("ground","mesa","clouds")
    cr_=pmat("crack",[(.38,"#8a5434"),(.5,"#c08a58"),(.64,"#dcae78")],.9,bump=1,bdist=.1)
    g.data.materials[0]=cr_
    for _ in range(1100):
        y=random.uniform(-4,14); x=random.uniform(-7,7); s=random.uniform(.015,.06)*(4 if random.random()<.02 else 1)
        o=inst(random.choice(rocks),(x,y,height(x,y)+s*.2),s); o.scale.z=s*.6
    for _ in range(90): tallgrass(1,-6,6,-1,12,lambda x,y:abs(x)<1)
    global bark
    old=bark
    def cactus(x,y,s):
        z=height(x,y); limb((x,y,z),(x,y,z+1.8*s),.2*s,.17*s)
        for sg,hh in ((-1,.8),(1,1.1)):
            limb((x,y,z+hh*s),(x+sg*.45*s,y,z+hh*s),.1*s,.1*s); limb((x+sg*.45*s,y,z+(hh-.08)*s),(x+sg*.45*s,y,z+(hh+.6)*s),.11*s,.09*s)
    bark=pmat("cact",[(.4,"#35612f"),(.6,"#6d9447")],9,(5,5,.3),bump=1)
    for x,y,s in ((-3,8,1.2),(3.4,11,1.5),(-6,17,1.6),(6,19,1.3),(2.4,6,.7)): cactus(x,y,s)
    bark=pmat("dead",[(.4,"#6b5a4c"),(.6,"#a8957f")],9,(4,4,.4),bump=1)
    limb((-2.2,5.5,0),(-2.35,5.5,1.7),.17,.1)
    for e in ((-3.2,5.6,2.5),(-1.6,5.4,2.8),(-2.5,5.3,3.0),(-1.5,5.6,2.0)): limb((-2.35,5.5,1.7),e,.08,.02)
    bark=old
    for i,x in enumerate((-2.0,-.75,.5,1.75)):
        box((x,2.2,.55+height(x,2.2)),(.17,.17,1.15),wm[2],i*.4)
    for x,z,ry in ((-1.37,.85,.03),(-1.37,.5,-.05),(-.12,.85,-.02),(-.12,.45,.3),(1.12,.8,.07)): plank((x,2.11,z),(1.34,.06,.13),wm[i%3],0,ry)
def gudang():
    floor_=[pmat("fl%d"%i,[(.4,a),(.6,b)],7,(.25,3,3),bump=.9,bdist=.015) for i,(a,b) in enumerate((("#5a3a22","#8d6238"),("#4a2f1d","#77502f")))]
    for j in range(46):
        for k in range(-4,4): box((k*1.9+(j%2)*.8,-7+j*.24,-.05),(1.88,.228,.1),floor_[(j+k)%2])
    for k in range(-26,27):
        x=k*.25; plank((x,3.6,1.9),(.235,.08,3.8),random.choice(red))
    for x in (-3,-1.6,1.6,3):
        plank((x,3.45,1.9),(.2,.2,3.8),wm[1])
    for z in (.5,2.4,3.6): plank((0,3.45,z),(13,.12,.18),wm[2])
    for x in (-2.3,2.3):
        box((x,3.5,2.0),(.9,.05,.8),mat("glow","#fff0c0",rough=1))
        for dx,dz,sx,sz in ((0,.45,1.05,.1),(0,-.45,1.05,.1),(-.48,0,.1,.9),(.48,0,.1,.9),(0,0,.05,.9)): box((x+dx,3.43,2.0+dz),(sx,.07,sz),trim)
    straw=pmat("straw",[(.38,"#a8822f"),(.6,"#e6c566")],14,bump=1)
    sm=clump(straw,26,.05,.16,.09,.006)
    def bale(x,y,z,rz):
        box((x,y,z+.24),(.85,.48,.46),straw,rz,.08)
        for d in (-.22,.22): box((x+math.cos(rz)*d,y+math.sin(rz)*d,z+.24),(.025,.5,.48),wm[2],rz,.005)
        for _ in range(45): inst(sm,(x+random.uniform(-.38,.38),y+random.uniform(-.22,.22),z+random.choice((.4,.05,.2))),random.uniform(.5,1))
    for a in ((-2,2.8,0,.05),(-1.15,2.9,0,-.08),(-1.6,2.85,.46,.1),(2,2.8,0,-.15),(2.2,2.9,.46,.1),(2.9,2.2,0,1.4)): bale(*a)
    for _ in range(900): inst(sm,(random.uniform(-4,4),random.uniform(-1.5,3.2),-.02),random.uniform(.3,.8))
    l=bpy.data.lights.new("lamp","POINT"); l.energy=90; l.color=(1,.66,.32); l.shadow_soft_size=.15
    o=bpy.data.objects.new("lamp",l); col.objects.link(o); o.location=(0,2.6,2.6)
def telaga():
    run("ground","scatter","trees","mesa","clouds")
    tallgrass(900,-7,7,-1,12,lambda x,y:abs(x)<1.6 and y<4)
    windmill(1.5,6.5,3.6); pond(-2.8,6,2,1.4)
    tank=pmat("tank",[(.4,"#59666c"),(.6,"#9aa7a8")],5,(1,1,5),bump=1,rough=.45)
    for i in range(28):
        a=6.283*i/28; box((1.5+math.cos(a)*1.1,4.6+math.sin(a)*.8,.45),(.1,.27,.9),tank,a)
    n=28; obj("tw",[(1.5+math.cos(6.283*i/n)*1.1,4.6+math.sin(6.283*i/n)*.8,.82) for i in range(n)],[tuple(range(n))],mat("tk","#3a7890",rough=.03))
    for dx,dy,w,d in ((0,-.3,1.7,.09),(0,.3,1.7,.09),(-.85,0,.09,.68),(.85,0,.09,.68)):
        for zz in (.2,.39): plank((-.85+dx,.9+dy,zz),(w,d,.18),random.choice(wm))
    box((-.85,.9,.36),(1.64,.54,.04),mat("water2","#3f86a8",rough=.02))
for n_,f_ in (("ranch",ranch),("padang",padang),("gurun",gurun),("gudang",gudang),("telaga",telaga)): shifted(n_,f_)

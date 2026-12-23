import os, sys, math, wave
HERE=os.path.dirname(os.path.abspath(__file__))
pct=int(sys.argv[1]); spp=int(sys.argv[2]); OUT=os.path.abspath(sys.argv[3]); SEL=sys.argv[4]
import bpy
import numpy as np
exec(open(os.path.join(HERE,"build.py")).read())
# ---------- cow ----------
def hidemat(n,sc_,thr):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; bs=N["Principled BSDF"]; bs.inputs["Roughness"].default_value=.72
    bs.inputs["Sheen Weight"].default_value=.35
    tc_=N.new("ShaderNodeTexCoord")
    def nz(s,d):
        t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=s; t.inputs["Detail"].default_value=d; L(tc_.outputs["Object"],t.inputs["Vector"]); return t.outputs["Fac"]
    def ramp(a,stops):
        r=N.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position,e[1].position=stops[0][0],stops[1][0]; e[0].color,e[1].color=lin(stops[0][1]),lin(stops[1][1]); L(a,r.inputs[0]); return r.outputs[0]
    spot=ramp(nz(sc_,2.5),((thr,"#eee4d4"),(thr+.012,"#231b19")))
    mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs[0].default_value=1
    L(spot,mx.inputs[6]); L(ramp(nz(38,4),((.3,"#d8d2ca"),(.62,"#ffffff"))),mx.inputs[7]); L(mx.outputs[2],bs.inputs["Base Color"])
    bp=N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.45; bp.inputs["Distance"].default_value=.018; L(nz(70,3),bp.inputs["Height"]); L(bp.outputs[0],bs.inputs["Normal"])
    return m
hide=hidemat("hide",2.1,.52); hide2=hidemat("hide2",3.6,.54)
pink=mat("pink","#e59b94","#c97f7c",18,.55); hoof=mat("hoof","#2c2422",rough=.35); horn=mat("horn","#e3d2a8","#b39a6e",20,.4); white=mat("w","#ffffff",rough=.1); black=mat("k","#0c0a0a",rough=.05); tng=mat("tng","#d4566a",rough=.3); brass=mat("brass","#d9a62e",rough=.25); strap=mat("strap","#7a2d22")
def empty(p,loc):
    o=bpy.data.objects.new("e",None); col.objects.link(o); o.parent=p; o.location=loc; return o
def ball(loc,r,rot=(0,0,0)):
    import bmesh
    from mathutils import Euler
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); R=Euler(rot).to_matrix()
    vs=[R@Vector((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]))+Vector(loc) for v in bm.verts]; fs=[[v.index for v in q.verts] for q in bm.faces]; bm.free(); return vs,fs
def blob(p,parts,m,loc=(0,0,0),voxel=0.0):
    vs=[];fs=[]
    for a in parts:
        v,f=ball(*a); n=len(vs); vs+=v; fs+=[[i+n for i in q] for q in f]
    me=bpy.data.meshes.new("cw"); me.from_pydata(vs,[],fs); me.materials.append(m)
    o=bpy.data.objects.new("cw",me); col.objects.link(o); o.parent=p; o.location=loc
    if voxel:
        md=o.modifiers.new("r","REMESH"); md.mode="VOXEL"; md.voxel_size=voxel; md.use_smooth_shade=True
        sm=o.modifiers.new("s","SMOOTH"); sm.factor=.6; sm.iterations=6
    for q in me.polygons: q.use_smooth=True
    return o
def ell(p,loc,r,m,rot=(0,0,0)): return blob(p,[((0,0,0),r,rot)],m,loc)
def taper(p,a,b,r0,r1,m):
    parts=[]
    for i in range(9):
        t=i/8; r=r0+(r1-r0)*t; parts.append((tuple(Vector(a).lerp(Vector(b),t)),(r,r,r*1.15),(0,0,0)))
    return blob(p,parts,m,(0,0,0),.016)
cow=empty(None,(9,0,0)); body=empty(cow,(0,0,.92))
blob(body,[((0,0,-.02),(.6,.34,.36),(0,0,0)),((.36,0,.02),(.34,.31,.4),(0,0,0)),((-.4,0,.04),(.36,.35,.36),(0,0,0)),((-.05,0,-.1),(.45,.37,.3),(0,0,0)),((.42,0,.2),(.24,.2,.2),(0,0,0)),((-.52,0,.22),(.2,.27,.13),(0,0,0)),((-.2,0,.2),(.5,.22,.16),(0,0,0))],hide,voxel=.028)
ell(body,(-.22,0,-.37),(.2,.18,.13),pink)
for x in (-.3,-.14):
    for y in (-.08,.08): ell(body,(x,y,-.5),(.028,.028,.065),pink)
tail=empty(body,(-.73,0,.2)); taper(tail,(0,0,0),(-.12,0,-.35),.05,.03,hide2); tail2=empty(tail,(-.12,0,-.35)); taper(tail2,(0,0,0),(-.02,0,-.3),.03,.022,hide2)
blob(tail2,[((0,0,-.38),(.07,.065,.14),(0,0,0)),((.03,0,-.46),(.04,.04,.09),(0,.4,0))],hoof,voxel=.012)
legs=[]
for x,front in ((.4,True),(-.44,False)):
    for y in (.21,-.21):
        hip=empty(cow,(x,y,.82)); taper(hip,(0,0,.03),(.0 if front else .07,0,-.36),.15 if front else .18,.075,hide2)
        kn=empty(hip,(.0 if front else .07,0,-.36)); taper(kn,(0,0,0),(0 if front else -.07,0,-.34),.074,.055,hide2)
        hx=0 if front else -.07
        blob(kn,[((hx+.02,.034,-.41),(.085,.042,.06),(0,0,0)),((hx+.02,-.034,-.41),(.085,.042,.06),(0,0,0))],hoof)
        legs.append((hip,kn))
neck=empty(cow,(.52,0,1.06))
blob(neck,[((.02,0,-.02),(.24,.21,.26),(0,0,0)),((.17,0,.05),(.24,.16,.19),(0,-.45,0)),((.3,0,.12),(.18,.15,.17),(0,-.3,0))],hide,voxel=.022)
head=empty(neck,(.36,0,.14))
blob(head,[((.05,0,.02),(.2,.19,.18),(0,0,0)),((.17,0,-.04),(.17,.14,.14),(0,.35,0)),((.02,0,.12),(.12,.16,.08),(0,0,0))],hide2,voxel=.018)
blob(head,[((.27,0,-.07),(.13,.165,.11),(0,0,0)),((.25,0,-.03),(.12,.14,.09),(0,0,0))],pink,voxel=.014)
jaw=empty(head,(.08,0,-.11)); blob(jaw,[((.14,0,-.045),(.15,.11,.05),(0,.12,0)),((.24,0,-.04),(.07,.125,.05),(0,0,0))],pink,voxel=.012)
tongue=ell(head,(.3,0,-.15),(.13,.06,.024),tng)
tuft=empty(head,(.37,0,-.15))
gm_=pmat("tuft",[(.4,"#4f7a20"),(.6,"#a3b83c")],9,bump=0,haze=False)
for k in range(5):
    o=bpy.data.objects.new("t",clump(gm_,14,.1,.26,.04,.007)); col.objects.link(o); o.parent=tuft; o.rotation_euler=(2.2+k*.45,(k-2)*.3,0)
ears=[]
for y in (1,-1):
    ell(head,(.14,.155*y,.07),(.05,.04,.055),white); ell(head,(.175,.175*y,.068),(.026,.024,.034),black); ell(head,(.196,.185*y,.085),(.007,.007,.007),white)
    ell(head,(.135,.158*y,.108),(.064,.055,.028),hide2,(.3*y,0,0))
    e=empty(head,(-.02,.16*y,.08)); ears.append(e)
    ell(e,(0,.13*y,0),(.06,.15,.07),hide2,(.3*y,0,0)); ell(e,(.035,.14*y,.005),(.035,.11,.045),pink,(.3*y,0,0))
    for i in range(6):
        t=i/5; ell(head,(-.02+.03*t,y*(.09+.09*t),.17+.13*t*t),(.038-.028*t,)*3,horn)
    ell(head,(.385,.07*y,-.045),(.016,.032,.026),black)
box_=ell(ears[0],(.02,.2,-.07),(.012,.04,.05),brass)
for i in range(18):
    a=6.283*i/18; ell(neck,(.19+math.sin(a)*.0,math.cos(a)*.175,.04+math.sin(a)*.2),(.035,.03,.03),strap)
bell=empty(neck,(.2,0,-.18)); blob(bell,[((0,0,-.05),(.065,.065,.08),(0,0,0)),((0,0,-.1),(.085,.085,.03),(0,0,0))],brass,voxel=.01)
block=box((0,0,.14),(.34,.3,.28),mat("blk","#f1cfc4","#fff4ee",14,.4),.25,.05)
crumbs=[box((0,0,0),(.025,.025,.025),mat("cr","#ffffff"),i,.005) for i in range(14)]
# ---------- narration ----------
w=wave.open(os.path.join(HERE,"audio/narasi.wav")); sr=w.getframerate()
a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); FPS=24; N=int(len(a)/sr*FPS)+1
rms=np.array([np.sqrt(np.mean(a[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1) if int(i*sr/FPS)<len(a) else 0 for i in range(N)])
lo=np.percentile(rms,95)*.08; op=np.clip((rms-lo)/(np.percentile(rms,95)-lo),0,1)
def mk(n,role,h,seed,fn): return TR.Toon(n,role,h,key,co,seed=seed,root=fn)
CUT=[0,3.9,9.2,17.5,21.7,24.5,28.5,34.5,N/FPS]
def shot(f):
    t=f/FPS; i=max(k for k in range(8) if t>=CUT[k]); return i,min(1,(t-CUT[i])/(CUT[i+1]-CUT[i]))
LOC=["ranch","ranch","padang","gurun","gurun","gudang","telaga","padang"]
HERO={0:((-1.7,-.1),(-.55,0)),1:((-.62,0),(-.62,0)),2:((-2.2,1.4),(-.85,1.1)),3:((.4,4.6),(1.0,3.2)),4:((-1.7,1.0),(-.85,.9)),5:((-2.1,.4),(-.9,.4)),6:((1.9,.2),(.55,.2)),7:((-1.7,-.1),(-.6,0))}
def hroot(f):
    i,u=shot(f); (x0,y0),(x1,y1)=HERO[i]; v=min(1,u*(CUT[i+1]-CUT[i])/1.9); return Vector((OX[LOC[i]]+x0+(x1-x0)*v,y0+(y1-y0)*v,0))
def hand(x,y):
    return lambda f: Vector((-500,0,0)) if shot(f)[0] not in (0,1,7) else Vector((OX[LOC[shot(f)[0]]]+x+(.0 if shot(f)[0]<7 else .1),y,0))
he=mk("he","he",1.85,3,hroot); h1=mk("h1","hand1",1.72,11,hand(-1.35,2.7)); h2=mk("h2","hand2",1.72,23,hand(.15,3.2))
T=[he,h1,h2]
rest=dict(aRx=1.35,aRy=2.6,aLx=-1.35,aLy=2.6); point=dict(rest,aRx=1.8,aRy=4.5); open_=dict(rest,aRx=1.6,aRy=3.7,aLx=-1.6,aLy=3.7); one=dict(rest,aLx=-1.2,aLy=4.2)
for t_,p in ((0,point),(3.0,point),(3.9,open_),(6,rest),(7.1,one),(9.2,open_),(11,rest),(21.7,rest),(24.7,point),(26.5,open_),(28,rest),(34.6,one),(36.5,open_),(38.5,point),(N/FPS,open_)):
    he.key(t_*FPS,**p,eo=1,mo_smile=.8,mo_teeth=1,brow_lift=.4,look=.2)
for f in range(N): he.talk[f]=dict(o=float(op[f]),w=.5,t=.5 if op[f]>.15 else 0,acc=float(max(0,op[f]-op[max(0,f-3)])))
h1.key(0,aLx=-1.3,aLy=2.8,aRx=1.3,aRy=2.8,eo=1,mo_smile=.6,mo_open=.2); h2.key(0,eo=.7,mo_smile=.3,mo_open=.05,look=-.5)
h1.key(34*FPS,aLy=2.8,aRy=2.8,mo_open=.2); h1.key(35*FPS,aLy=4.9,aRy=4.9,mo_open=.7)
frames=list(range(N))
dist=0
for f in frames:
    d=hroot(f)-hroot(max(0,f-1))
    if d.length>.5: d=Vector((0,0,0))
    w_=min(1,d.length*50); dist+=d.length; ph=dist*5.2
    if abs(d.x)>.002: he.key(f,dir=1 if d.x>0 else -1)
    sw=math.sin(ph); c_=math.cos(ph)
    he.key(f,lLx=-.34+.5*sw*w_,lRx=.34-.5*sw*w_,lLy=max(0,c_)*.42*w_,lRy=max(0,-c_)*.42*w_,hop=abs(c_)*.09*w_)
for t_ in T: t_.solve(frames)
if SEL.startswith("f:"): todo=[int(x) for x in SEL[2:].split(",")]
else: i_,n_=map(int,SEL.split("/")); todo=list(range(0,N,2))[i_::n_]
F=TR.paint_faces(T,todo,python=sys.executable)
def ease(u): return u*u*(3-2*u)
def L3(a,b,u): return Vector(a).lerp(Vector(b),ease(u))
LIGHT=[((-.68,-.52,.46),5.2,"#ffd69c","#f2c795","#22569c",.8),((-.6,-.6,.5),5,"#ffdcaa","#f2d0a8","#2a62a8",.85),
 ((-.45,-.55,.7),4.8,"#fff1d4","#d6ecf5","#1f68c0",1.0),((.55,-.45,.7),6,"#ffe2b0","#efd0a0","#4a7fb0",.8),((.75,-.35,.35),4.5,"#ffb474","#e8a878","#5a6c98",.6),
 ((-.5,-.75,.45),2.6,"#ffd09a","#c9a988","#4a5a80",.45),((.5,-.55,.65),4.8,"#fff0d8","#cfe8f4","#2468b8",1.0),((-.8,-.4,.24),5.2,"#ff9a52","#ff9d5c","#3b4a8c",.75)]
keysun=bpy.data.objects["key"]; wn=sc.world.node_tree.nodes; bg=wn["Background"]; ramp_=next(n for n in wn if n.type=="VALTORGB").color_ramp.elements
def scene_at(f):
    i,u=shot(f); t=f/FPS; ox=OX[LOC[i]]; sec=u*(CUT[i+1]-CUT[i])
    d_,en,cs,hz,zen,st=LIGHT[i]; d_=Vector(d_).normalized()
    keysun.rotation_euler=d_.to_track_quat("Z","Y").to_euler(); keysun.data.energy=en; keysun.data.color=lin(cs)[:3]; key.location=Vector((ox,0,0))+d_*60
    for e_,c_ in zip((ramp_[0],ramp_[-1]),(hz,zen)): e_.color=lin(c_)
    bg.inputs["Strength"].default_value=st
    pos=(9,0,0); yaw=math.pi; down=.1; thin=1.0; walk=0; tg=0.0; blk=None; chew=0; graze=False; sway=0; lick=(math.sin(t*10)+1)/2
    def enter(x0,x1,dur): v=min(1,sec/dur); return x0+(x1-x0)*v, 0 if v>=1 else 1
    if i==0: cam,aim=L3((.2,-5.6,1.7),(.5,-4.2,1.75),u),(.35,1.2,1.3)
    elif i==1:
        x,walk=enter(3.4,.95,3.2); pos=(x,.7,0); down=.15+.08*math.sin(t*3); cam,aim=L3((.1,-6.6,1.75),(.1,-6,1.65),u),(.08,.5,1.1)
    elif i==2:
        cyc=(sec%2.6)/2.6; dip=ease(min(1,cyc/.22)) if cyc<.55 else 1-ease(min(1,(cyc-.55)/.2))
        x,walk=enter(1.5,.4,1.6); pos=(x,.1,0); yaw=math.pi+.3; down=.25+1.0*dip*(0 if walk else 1); graze=cyc>.45 and not walk
        chew=1; sway=.25*math.sin(t*6)*(1-dip); cam,aim=L3((-.9,-5.0,1.7),(-.2,-3.7,1.0),u),(-.1,.4,.75)
    elif i==3:
        yaw=math.radians(92); pos=(.05,.95,0); down=.42+.3*lick; tg=.4+.6*lick; chew=1; sway=.18*math.sin(t*5)
        cam,aim=L3((-3.1,-1.1,1.55),(-2.4,-.6,1.35),u),(.25,1.55,.85)
    elif i==4:
        x,walk=enter(1.3,.3,2.4); pos=(x,.4,0); thin=.55; down=.85; yaw=math.pi+.5; cam,aim=L3((0,-5.0,1.6),(0,-4.0,1.35),u),(-.15,.5,.9)
    elif i==5:
        x,walk=enter(2.4,.8,1.8); pos=(x,.1,0); l_=0 if walk else lick
        down=.95+.3*l_; tg=l_; chew=0 if walk else 1; sway=.3*math.sin(t*4.5); blk=(-.22,.1); yaw=math.pi+.12; cam,aim=L3((0,-5.6,1.7),(0,-4.2,1.25),u),(0,.2,.8)
    elif i==6:
        x,walk=enter(1.5,.2,1.8); pos=(x,.9,0); l_=0 if walk else (math.sin(t*7)+1)/2
        down=.82+.16*l_; tg=l_*.7; chew=0 if walk else 1; cam,aim=L3((-.6,-4.8,2.0),(-.4,-3.9,1.8),u),(-.25,.9,.75)
    else:
        pos=(.8,.7,0); yaw=math.pi+.4; blk=(-.22,.42); eat=math.sin(t*2.2)>-.2
        down=.95+.28*lick if eat else .0; tg=lick if eat else 0; chew=1; sway=.2*math.sin(t*4); cam,aim=L3((0,-5.4,1.6),(0,-7.6,2.1),u),(.05,.7,1.05)
    cam=Vector(aim)+(cam-Vector(aim))*(1.0,1.14,1.16,1.1,1.14,1.16,1.1,1.0)[i]
    O_=Vector((ox,0,0)); cam=cam+O_; aim=Vector(aim)+O_
    co.location=cam; co.rotation_euler=(aim-cam).to_track_quat("-Z","Y").to_euler(); co.data.dof.focus_distance=(aim-cam).length
    cow.location=Vector(pos)+O_; cow.rotation_euler.z=yaw; neck.rotation_euler=(0,down,sway*.5); head.rotation_euler=(sway*.25,-down*.25,sway)
    body.scale=(1,.4+.6*thin,.55+.45*thin); body.location.z=.92+walk*.03*abs(math.sin(t*9))
    for k,(hip,kn) in enumerate(legs):
        ph=t*8+(0,math.pi,math.pi*1.5,math.pi*.5)[k]; hip.rotation_euler.y=walk*.42*math.sin(ph); kn.rotation_euler.y=walk*.75*max(0,math.cos(ph))*(1 if k>1 else .8)
        hip.scale=(.45+.55*thin,.45+.55*thin,1)
    jaw.rotation_euler=(0,chew*.2*max(0,math.sin(t*11)),chew*.14*math.sin(t*5.5))
    tongue.location=(.22+.17*tg,0,-.16-.05*tg); tongue.rotation_euler.y=.7*tg-.2; tongue.hide_render=tg<.05
    for o in tuft.children: o.hide_render=not graze
    tail.rotation_euler.x=.45*math.sin(t*3.1); tail2.rotation_euler.x=.5*math.sin(t*3.1-1)
    for k,e in enumerate(ears): e.rotation_euler.x=(1 if k==0 else -1)*(.1*math.sin(t*2.3+k)+(.45 if math.sin(t*1.7+k*2)>.93 else 0))
    bell.rotation_euler.x=.3*math.sin(t*9)*walk+.08*math.sin(t*3)
    block.hide_render=blk is None
    if blk: block.location=(ox+blk[0],blk[1],.14)
    for k,c in enumerate(crumbs):
        c.hide_render=not(blk and tg>.05); ph=(t*1.6+k/14)%1
        if blk: c.location=(ox+blk[0]+math.cos(k*2.4)*(.1+.25*ph),blk[1]+math.sin(k*2.4)*(.1+.2*ph),max(.015,.3+.25*ph-.6*ph*ph))
    for h_ in MILLS: h_.rotation_euler.y=t*1.8
    bpy.context.view_layer.update()
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.transparent_max_bounces=32; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct; sc.view_settings.view_transform="Standard"
os.makedirs(OUT,exist_ok=True)
for f in todo:
    scene_at(f)
    for t_ in T: t_.pose(f,F[(t_.name,f)])
    sc.render.filepath=os.path.join(OUT,"f%05d.png"%(f//2)); bpy.ops.render.render(write_still=True); print("frame",f,flush=True)

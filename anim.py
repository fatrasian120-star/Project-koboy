import os, sys, math, wave
HERE=os.path.dirname(os.path.abspath(__file__))
pct=int(sys.argv[1]); spp=int(sys.argv[2]); OUT=os.path.abspath(sys.argv[3]); SEL=sys.argv[4]
exec(open(os.path.join(HERE,"scene.py")).read())
import numpy as np
# ---------- cow ----------
hide=bpy.data.materials.new("hide"); hide.use_nodes=True
nt=hide.node_tree; bs=nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value=.8
tc_=nt.nodes.new("ShaderNodeTexCoord"); no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=2.3; no.inputs["Detail"].default_value=2
rp=nt.nodes.new("ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].position=.52; e[0].color=lin("#f1e9dc"); e[1].position=.54; e[1].color=lin("#2a211f")
nt.links.new(tc_.outputs["Object"],no.inputs["Vector"]); nt.links.new(no.outputs["Fac"],rp.inputs[0]); nt.links.new(rp.outputs[0],bs.inputs["Base Color"])
pink=mat("pink","#e79a94"); hoof=mat("hoof","#2c2422"); horn=mat("horn","#d9c7a0"); white=mat("w","#ffffff"); black=mat("k","#0c0a0a",rough=.2); tng=mat("tng","#d95d6e",rough=.4)
def empty(p,loc):
    o=bpy.data.objects.new("e",None); col.objects.link(o); o.parent=p; o.location=loc; return o
def ell(p,loc,r,m,rot=(0,0,0)):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    for v in bm.verts: v.co=Vector((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]))
    me=bpy.data.meshes.new("el"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    o=bpy.data.objects.new("el",me); col.objects.link(o); o.parent=p; o.location=loc; o.rotation_euler=rot; return o
cow=empty(None,(9,0,0)); body=empty(cow,(0,0,.9))
ell(body,(0,0,0),(.66,.36,.38),hide); ell(body,(-.33,0,.04),(.4,.37,.37),hide); ell(body,(-.18,0,-.33),(.2,.17,.11),pink)
ell(body,(-.72,0,-.08),(.035,.035,.34),hide,(0,.35,0)); ell(body,(-.85,0,-.43),(.07,.06,.12),hoof)
legs=[]
for x in (.4,-.42):
    for y in (.2,-.2):
        h=empty(cow,(x,y,.72)); legs.append(h)
        ell(h,(0,0,-.2),(.11,.1,.27),hide); ell(h,(0,0,-.47),(.065,.065,.24),hide); ell(h,(.02,0,-.67),(.1,.09,.065),hoof)
neck=empty(cow,(.5,0,1.03))
ell(neck,(.14,0,.05),(.3,.18,.2),hide,(0,-.4,0)); ell(neck,(.4,0,.17),(.23,.22,.22),hide); ell(neck,(.57,0,.07),(.17,.19,.13),pink)
for y in (1,-1):
    ell(neck,(.56,.155*y,.27),(.062,.062,.07),white); ell(neck,(.605,.17*y,.27),(.032,.032,.04),black)
    ell(neck,(.33,.27*y,.25),(.06,.15,.07),hide,(.35*y,0,0)); ell(neck,(.37,.13*y,.39),(.035,.035,.11),horn,(-.5*y,0,0)); ell(neck,(.715,.07*y,.1),(.02,.028,.025),black)
tongue=ell(neck,(.68,0,-.04),(.13,.07,.022),tng)
block=box((-.2,.2,.14),(.34,.3,.28),mat("blk","#f3ddd6","#fff6f0",14,.4),.25,.05)
# ---------- narration ----------
w=wave.open(os.path.join(HERE,"audio/narasi.wav")); sr=w.getframerate()
a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); FPS=24; N=int(len(a)/sr*FPS)+1
rms=np.array([np.sqrt(np.mean(a[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1) if int(i*sr/FPS)<len(a) else 0 for i in range(N)])
lo=np.percentile(rms,95)*.08; op=np.clip((rms-lo)/(np.percentile(rms,95)-lo),0,1)
def mk(n,role,h,seed,fn): return TR.Toon(n,role,h,key,co,seed=seed,root=fn)
CUT=[0,3.9,9.2,17.5,21.7,24.5,28.5,34.5,N/FPS]
def shot(f):
    t=f/FPS; i=max(k for k in range(8) if t>=CUT[k]); return i,min(1,(t-CUT[i])/(CUT[i+1]-CUT[i]))
HERO={0:(-.55,0),1:(-.62,0),2:(-4,0),3:(-4,0),4:(-.85,.9),5:(-.95,.45),6:(-5,0),7:(-.6,0)}
def hroot(f): x,y=HERO[shot(f)[0]]; return Vector((x,y,0))
def hand(x,y):
    return lambda f: Vector((-5,3,0)) if shot(f)[0] in (2,3,6) else Vector((x,y,0))
he=mk("he","he",1.85,3,hroot); h1=mk("h1","hand1",1.72,11,hand(-1.35,2.7)); h2=mk("h2","hand2",1.72,23,hand(.15,3.2))
T=[he,h1,h2]
rest=dict(aRx=1.35,aRy=2.6,aLx=-1.35,aLy=2.6); point=dict(rest,aRx=1.8,aRy=4.5); open_=dict(rest,aRx=1.6,aRy=3.7,aLx=-1.6,aLy=3.7); one=dict(rest,aLx=-1.2,aLy=4.2)
for t_,p in ((0,point),(3.0,point),(3.9,open_),(6,rest),(7.1,one),(9.2,open_),(11,rest),(21.7,rest),(24.7,point),(26.5,open_),(28,rest),(34.6,one),(36.5,open_),(38.5,point),(N/FPS,open_)):
    he.key(t_*FPS,**p,eo=1,mo_smile=.8,mo_teeth=1,brow_lift=.4,look=.2)
for f in range(N): he.talk[f]=dict(o=float(op[f]),w=.5,t=.5 if op[f]>.15 else 0,acc=float(max(0,op[f]-op[max(0,f-3)])))
h1.key(0,aLx=-1.3,aLy=2.8,aRx=1.3,aRy=2.8,eo=1,mo_smile=.6,mo_open=.2); h2.key(0,eo=.7,mo_smile=.3,mo_open=.05,look=-.5)
h1.key(34*FPS,aLy=2.8,aRy=2.8,mo_open=.2); h1.key(35*FPS,aLy=4.9,aRy=4.9,mo_open=.7)
frames=list(range(N))
for t_ in T: t_.solve(frames)
if SEL.startswith("f:"): todo=[int(x) for x in SEL[2:].split(",")]
else: i_,n_=map(int,SEL.split("/")); todo=list(range(0,N,2))[i_::n_]
F=TR.paint_faces(T,todo,python=sys.executable)
def ease(u): return u*u*(3-2*u)
def L3(a,b,u): return Vector(a).lerp(Vector(b),ease(u))
def scene_at(f):
    i,u=shot(f); t=f/FPS; lick=(math.sin(t*9)+1)/2
    pos=(9,0,0); yaw=math.pi; down=.05; thin=1.0; walk=0; tg=0.0; blk=False
    if i==0: cam,aim=L3((.2,-5.6,1.7),(.5,-4.2,1.75),u),(.35,1.2,1.3)
    elif i==1:
        v=ease(min(1,u*1.7)); pos=(3.4-2.45*v,.7,0); walk=0 if v>=1 else 1; down=.1+.08*math.sin(t*3); cam,aim=L3((.1,-6.6,1.75),(.1,-6,1.65),u),(.08,.5,1.1)
    elif i==2: pos=(.65,.3,0); down=1.15+.06*math.sin(t*7); yaw=math.pi+.25; cam,aim=L3((-.4,-5.6,1.35),(0,-4.7,1.05),u),(.35,.3,.62)
    elif i==3:
        yaw=math.radians(105); pos=(.27,3.2,0); down=.25+.07*lick; tg=lick; cam,aim=L3((-2.5,-1.2,1.8),(-2,-.4,1.6),u),(.1,3.6,.85)
    elif i==4: pos=(.2,.4,0); thin=.45; down=.75; yaw=math.pi+.55; cam,aim=L3((0,-4.6,1.5),(0,-3.7,1.35),u),(-.1,.5,.95)
    elif i==5: pos=(.92,.2,0); down=.92+.06*lick; tg=lick; blk=True; cam,aim=L3((.2,-6.8,1.75),(.2,-5.8,1.5),u),(.22,.25,.85)
    elif i==6: pos=(-.4,1.55,0); down=.95+.04*math.sin(t*6); tg=lick*.6; cam,aim=L3((-.4,-4.6,2.0),(-.8,-3.6,1.75),u),(-.75,1.6,.65)
    else:
        pos=(.8,.7,0); yaw=math.pi+.45; blk=True; down=.15+.12*math.sin(t*5); tg=lick*.7 if math.sin(t*2)>0 else 0; cam,aim=L3((0,-5.6,1.65),(0,-7.4,2.0),u),(.1,.7,1.1)
    co.location=cam; co.rotation_euler=(Vector(aim)-cam).to_track_quat("-Z","Y").to_euler(); co.data.dof.focus_distance=(Vector(aim)-cam).length
    cow.location=pos; cow.rotation_euler.z=yaw; neck.rotation_euler.y=down; body.scale=(1,thin,.5+.5*thin); neck.scale=(1,.5+.5*thin,1)
    for k,l in enumerate(legs):
        l.rotation_euler.y=walk*.35*math.sin(t*9+(0,math.pi,math.pi,0)[k]); l.scale=(.4+.6*thin,.4+.6*thin,1)
    tongue.location.x=.6+.14*tg; tongue.hide_render=tg<.05; block.hide_render=not blk
    bpy.context.view_layer.update()
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.transparent_max_bounces=32; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct; sc.view_settings.view_transform="Standard"
os.makedirs(OUT,exist_ok=True)
for f in todo:
    scene_at(f)
    for t_ in T: t_.pose(f,F[(t_.name,f)])
    sc.render.filepath=os.path.join(OUT,"f%05d.png"%(f//2)); bpy.ops.render.render(write_still=True); print("frame",f,flush=True)

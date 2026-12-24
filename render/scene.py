# Макеты комнат: blender -b -P scene.py -- <комната> <папка> <ширина> <сэмплы> <кадры: 0,10,20 или a-b> [палитра]
import bpy, sys, math, random
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; ROOM,OUT,W,SPP,FR=A[0],A[1],int(A[2]),int(A[3]),A[4]; PAL=A[5] if len(A)>5 else 'green'
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; random.seed(4)
def hx(h): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/255/12.92 for c in bytes.fromhex(h))+(1,)
P={'green':('1c4a42','a85a22','b98a58'),'clay':('a8573c','e6d9c4','8a5a35'),'blue':('34547a','d9b24c','d2b38c'),'sand':('d3c3aa','5a6b4a','7a5334')}[PAL]
# ---------- материалы ----------
_m={}
def mat(n,c='ffffff',r=.6,metal=0,bump=0,scale=40,**k):
    if n in _m: return _m[n]
    m=bpy.data.materials.new(n); _m[n]=m; m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=hx(c) if isinstance(c,str) else c
    b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    if bump:
        x=t.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=6; u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.01
        c0=t.nodes.new('ShaderNodeTexCoord'); t.links.new(c0.outputs['Object'],x.inputs['Vector']); t.links.new(x.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def ramp(n,cols,r,wave=None,scale=(1,1,1),ns=3,dist=0,bump=.15,coat=0):
    "древесина, камень, бетон: шум через цветовую шкалу"
    if n in _m: return _m[n]
    m=mat(n,cols[0],r); t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; L=t.links.new
    c=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; L(c.outputs['Object'],mp.inputs[0])
    oi=N('ShaderNodeObjectInfo'); ad=N('ShaderNodeVectorMath'); L(mp.outputs[0],ad.inputs[0]); ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=37; L(oi.outputs['Random'],ml.inputs[0]); L(ml.outputs[0],ad.inputs[1])
    x=N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=ns; x.inputs['Detail'].default_value=9; x.inputs['Roughness'].default_value=.62; x.inputs['Distortion'].default_value=dist; L(ad.outputs[0],x.inputs['Vector'])
    q=N('ShaderNodeValToRGB'); e=q.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for i,h in enumerate(cols): e[i].position=.3+.4*i/(len(cols)-1); e[i].color=hx(h)
    L(x.outputs[0],q.inputs[0]); hs=N('ShaderNodeHueSaturation'); mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.84; mr.inputs[4].default_value=1.12; L(oi.outputs['Random'],mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value']); L(q.outputs[0],hs.inputs['Color']); L(hs.outputs[0],b.inputs['Base Color'])
    u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.006; L(x.outputs[0],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal']); b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.25
    return m
def dk(h,k): return ''.join('%02x'%int(min(255,c*k)) for c in bytes.fromhex(h))
wall=mat('wall',P[0],.82,bump=.12,scale=30); wall2=mat('wall2','e9e4da',.85,bump=.1,scale=30)
conc=ramp('conc',['6f6e6b','8d8b87','a3a19c'],.9,ns=2.2,bump=.5); conc2=ramp('conc2',['7c7a76','97958f','aaa8a2'],.9,ns=5,bump=.6)
oak=ramp('oak',[dk(P[2],.72),P[2],dk(P[2],1.14)],.42,scale=(1.2,14,14),ns=1.6,dist=.6,bump=.12,coat=.15); oakv=ramp('oakv',[dk(P[2],.7),P[2],dk(P[2],1.12)],.45,scale=(14,14,1.2),ns=1.6,dist=.6,bump=.12)
walnut=ramp('walnut',['2e1b11','4c2e1c','6b4429'],.4,scale=(1.2,12,12),ns=1.6,dist=.7,bump=.1,coat=.2); walnutv=ramp('walnutv',['2e1b11','4c2e1c','6b4429'],.42,scale=(12,12,1.2),ns=1.6,dist=.7,bump=.1)
marble=ramp('marble',['8f8c88','e8e5df','f3f1ec','efece6'],.16,ns=1.7,dist=1.6,bump=0,coat=.5); green_m=ramp('green_m',['10221d','1e3b33','2f5a4d','8fa99c'],.14,ns=1.9,dist=1.8,bump=0,coat=.5)
sofa=mat('sofa',P[1],.85,bump=.35,scale=260,Sheen_Weight=.5); cream=mat('cream','e7ddca',.95,bump=.6,scale=120,Sheen_Weight=.4); dark=mat('dark','20262a',.5); graph=mat('graph','3b4144',.9,bump=.3,scale=250,Sheen_Weight=.3)
brass=mat('brass','c79a4a',.24,1); black=mat('black','15181a',.38,.4); white=mat('white','f2efe9',.4); cer=mat('cer','f4f1ea',.12,Coat_Weight=.6); chrome=mat('chrome','c9ccce',.12,1)
leaf=mat('leaf','2f5a2c',.45,Subsurface_Weight=.1); leaf2=mat('leaf2','4d7a3a',.5); soil=mat('soil','2b1d14',1); terr=mat('terr','b5603c',.8,bump=.2,scale=60); och=mat('och','d8a02e',.9,bump=.3,scale=200,Sheen_Weight=.4); rust=mat('rust','9c4526',.9,bump=.3,scale=200,Sheen_Weight=.4)
glass=mat('glass','ffffff',.02,Transmission_Weight=1,IOR=1.1); mirror=mat('mirror','eef2f2',.02,1); water=mat('water','bfe0e2',.02,Transmission_Weight=.9,IOR=1.33)
bul=mat('bul','ffd9a0',.5); BE=bul.node_tree.nodes['Principled BSDF']; BE.inputs['Emission Color'].default_value=hx('ffc478')
scr=mat('scr','0c0f12',.15)
# ---------- формы ----------
OBJ=[]
def reg(o,m,g):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    OBJ.append((o,g)); return o
def box(x,y,z,w,d,h,m,g=None,b=.012,seg=3,rot=0,tilt=0):
    "x,y — центр, z — низ"
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2)); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=(tilt,0,rot)
    if b: v=o.modifiers.new('b','BEVEL'); v.width=min(b,min(w,d,h)*.49); v.segments=seg; o.data.shade_smooth(); o.modifiers.new('n','WEIGHTED_NORMAL')
    return reg(o,m,g)
def soft(x,y,z,w,d,h,m,g=None,puff=.5,rot=(0,0,0)):
    "подушка: надутый куб"
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2)); o=bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=9); bpy.ops.object.mode_set(mode='OBJECT')
    n=8 # степень «квадратности»
    for v in o.data.vertices:
        c=v.co*2; k=(abs(c.x)**n+abs(c.y)**n+abs(c.z)**n)**(-1/n); q=c*k; e=max(abs(c.x),abs(c.y)); q.z*=1-puff*e**4*.6; v.co=Vector((q.x*w/2,q.y*d/2,q.z*h/2))
    o.modifiers.new('s','SUBSURF').render_levels=1; o.data.shade_smooth(); o.rotation_euler=rot; return reg(o,m,g)
def cyl(x,y,z,r,h,m,g=None,r2=None,b=.006,v=48,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z+h/2),rotation=rot); o=bpy.context.object
    if b: q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=3; q.limit_method='ANGLE'
    o.data.shade_smooth(); o.modifiers.new('n','EDGE_SPLIT').split_angle=.8; return reg(o,m,g)
def ball(x,y,z,r,m,g=None,s=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=s; o.data.shade_smooth(); return reg(o,m,g)
def lathe(x,y,z,prof,m,g=None,n=56):
    v=[];f=[]
    for r,h in prof: v+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),h) for i in range(n)]
    for j in range(len(prof)-1): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    return mk(v,f,(x,y,z),m,g,solid=.008)
def mk(v,f,loc,m,g=None,solid=0,smooth=True):
    e=bpy.data.meshes.new('m'); e.from_pydata(v,[],f); e.update(); o=bpy.data.objects.new('m',e); S.collection.objects.link(o); o.location=loc
    if smooth: e.shade_smooth()
    if solid: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=solid
    return reg(o,m,g)
def tube(pts,r,m,g=None,loc=(0,0,0)):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; s=c.splines.new('NURBS'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_endpoint_u=True; s.order_u=3; o=bpy.data.objects.new('c',c); o.location=loc; S.collection.objects.link(o); return reg(o,m,g)
def curtain(x,y,z,w,h,m,g=None,along='x',folds=9,amp=.045):
    n=folds*14; v=[];f=[]
    for j in range(9):
        t=j/8
        for i in range(n+1):
            u=i/n; a=amp*(.55+.45*t)*math.sin(u*folds*2*math.pi+.5*math.sin(t*2)); p=u*w-w/2; v.append((p,a,-t*h) if along=='x' else (a,p,-t*h))
    for j in range(8): f+=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for i in range(n)]
    return mk(v,f,(x,y,z+h),m,g,solid=.006)
def plant(x,y,z,s,g,n=11,kind='fig',pot=terr):
    lathe(x,y,z,[(0,.01),(.13*s,.0),(.17*s,.12*s),(.18*s,.3*s),(.155*s,.3*s),(.15*s,.26*s),(0,.26*s)],pot,g); R=random.Random(n)
    for i in range(n):
        a=i*2.4+R.random()*.5; H=(.5+.9*R.random())*s; L=(.2+.32*R.random())*s; tip=Vector((math.cos(a)*L,math.sin(a)*L,.3*s+H)); base=Vector((0,0,.26*s)); mid=(base+tip)/2+Vector((0,0,.12*s)); tube([base,mid,tip],.006*s,leaf,g,(x,y,z))
        d=(tip-mid).normalized(); d=Vector((d.x*1.5,d.y*1.5,d.z*.25)).normalized(); side=d.cross(Vector((0,0,1))).normalized(); up=side.cross(d); ll=(.42+.18*R.random())*s; ww=ll*(.44 if kind=='fig' else .16); v=[];f=[]
        for k in range(9):
            t=k/8; w=ww*math.sin(math.pi*min(1,t*.96+.03))**.8; c=tip+d*ll*t-Vector((0,0,1))*ll*.45*t*t
            v+=[tuple(c-side*w/1.6+up*w*.25),tuple(c),tuple(c+side*w/1.6+up*w*.25)]
        for k in range(8): f+=[(3*k,3*k+1,3*k+4,3*k+3),(3*k+1,3*k+2,3*k+5,3*k+4)]
        mk(v,f,(x,y,z),leaf if i%3 else leaf2,g,solid=.003)
def rug(x,y,w,d,m,g,round_=False,edge=None):
    if round_: return cyl(x,y,.002,w/2,.03,m,g,b=.012,v=96)
    box(x,y,.002,w,d,.026,m,g,b=.012)
    if edge: box(x,y,.004,w-.16,d-.16,.026,edge,g,b=.01); box(x,y,.006,w-.22,d-.22,.026,m,g,b=.01)
def books(x,y,z,w,g,rot=0,seed=1,h=.24):
    R=random.Random(seed); c=['1f3d38','c98b3c','e6dccb','8f3f27','26323a','b9a58a','56704f']; p=0; dx,dy=math.cos(rot),math.sin(rot)
    while p<w: t=.022+.026*R.random(); hh=h*(.75+.25*R.random()); i=R.choice(c); box(x+dx*(p+t/2),y+dy*(p+t/2),z,t*.94,.16,hh,mat('bk'+i,i,.7),g,b=.003,rot=rot); p+=t
def picture(x,y,z,w,h,g,side='y',cols=('e8dfce','c67b3a','1f4a43'),fr=None):
    "side y: висит на задней стене, x: на левой"
    fr=fr or oak; a=lambda u,v,ww,hh,off,m,b=.004:(box(x+u,y-off,z+v,ww,.012,hh,m,g,b=b) if side=='y' else box(x+off,y+u,z+v,.012,ww,hh,m,g,b=b))
    a(0,0,w,h,.012,fr,.006); a(0,.025,w-.05,h-.05,.02,mat('pc'+cols[0],cols[0],.9))
    m1=mat('pc'+cols[1],cols[1],.9); m2=mat('pc'+cols[2],cols[2],.9); R=w*.24
    for u,v,r,m in((-.06*w,.6*h,R,m1),(.1*w,.33*h,R*1.15,m2)):
        o=cyl(x+u if side=='y' else x+.03,y-.03 if side=='y' else y+u,z+v-.003,r,.006,m,g,b=0,v=72,rot=(math.pi/2,0,0) if side=='y' else (0,math.pi/2,0))
LAMPS=[]
def light(x,y,z,e,r=.06,c='ffbe78'):
    l=bpy.data.lights.new('l','POINT'); l.color=hx(c)[:3]; l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); o.location=(x,y,z); S.collection.objects.link(o); LAMPS.append((l,e)); return o
def pendant(x,y,z,g,top,r=.2,m=None,e=26):
    tube([(x,y,z+.1),(x,y,(z+top)/2),(x,y,top)],.004,black,g); lathe(x,y,z,[(r,0),(r*.96,.04),(r*.6,.15),(r*.12,.2),(.0,.2)],m or brass,g); ball(x,y,z+.05,.045,bul,g); light(x,y,z-.02,e)
def shelf(x,y,z,w,d,m,g,t=.03): return box(x,y,z,w,d,t,m,g,b=.005)
def legs(x,y,w,d,h,m,g,r=.014,z=0):
    for i in(-1,1):
        for j in(-1,1): cyl(x+i*w/2,y+j*d/2,z,r*.75,h,m,g,r2=r,b=.002,v=20)
# ---------- коробка: пол, две стены, окно в левой ----------
WX,WY,WZ,T=4.6,4.0,2.75,.16
def shell(win=(.35,1.9,.55,2.35),back=None,left=None,plank=True,floor=None,skirt=True):
    "win: y0,y1,z0,z1 в левой стене; пол и стены появляются группами"
    box(WX/2-T/2,WY/2+T/2,-.24,WX+T,WY+T,.22,conc,'s0',b=.01)
    box(WX/2-T/2,WY+T/2,-.02,WX+T,T,WZ+.02,conc2,'s0',b=.008)
    y0,y1,z0,z1=win
    for (a,b,c,d) in((0,y0,-.02,WZ),(y1,WY,-.02,WZ),(y0,y1,-.02,z0),(y0,y1,z1,WZ)): box(-T/2,(a+b)/2,c,T,b-a+.0004,d-c,conc2,'s0',b=0)
    # чистовые слои
    B=back or wall; L=left or wall2; e=.012
    n=8
    for i in range(n): w=WX/n; box(w*(i+.5),WY-e/2,0,w+.0004,e,WZ,B,'wb%d'%i,b=0)
    for (a,b,c,d) in((0,y0,0,WZ),(y1,WY,0,WZ),(y0,y1,0,z0),(y0,y1,z1,WZ)): box(e/2,(a+b)/2,c,e,b-a+.0004,d-c,L,'wl',b=0)
    if plank:
        pw=.19; k=0; y=0
        while y<WY-.01:
            x=-random.random()*1.1; h=min(pw,WY-y)
            while x<WX:
                l=1.35; a,b=max(x,0),min(x+l,WX)
                if b-a>.02: box((a+b)/2,y+h/2,-.02,b-a-.003,h-.003,.02,floor or oak,'f%d'%k,b=.002,seg=1)
                x+=l
            y+=pw; k+=1
    else:
        ts=.575; k=0
        for i in range(8):
            for j in range(7): box(ts*(i+.5),ts*(j+.5)-.012,-.02,ts-.005,min(ts,WY-ts*j)-.005,.02,floor or marble,'f%d'%(j*3),b=.002,seg=1)
    if skirt: box(WX/2,WY-.02,0,WX,.016,.09,white,'wl',b=.003); box(.02,WY/2,0,.016,WY,.09,white,'wl',b=.003)
    # рама окна
    f=.06; ym=(y0+y1)/2
    for y in(y0+f/2,ym,y1-f/2): box(-T/2,y,z0,.07,f,z1-z0,black,'win',b=.004)
    for z in(z0,z1-f): box(-T/2,ym,z,.07,y1-y0,f,black,'win',b=.004)
    box(-T/2,ym,z0+.01,.008,y1-y0-.02,z1-z0-.02,glass,'win',b=0); box(.05,ym,z0-.03,.2,y1-y0+.1,.03,oak,'win',b=.005)

def living():
    shell(); g='rug'; rug(2.55,1.75,2.7,1.9,cream,g,edge=och)
    # рейки на стене
    for i in range(17): box(3.12+i*.085,WY-.035,.09,.04,.045,WZ-.09,oakv,'slat',b=.004)
    # диван
    g='sofa'; X,Y=2.35,3.1
    box(X,Y,.12,2.3,.92,.2,sofa,g,b=.06,seg=5); legs(X,Y,2.1,.72,.13,black,g)
    for i in(-1,0,1): soft(X+i*.66,Y-.08,.27,.67,.8,.24,sofa,g,.35)
    for i in(-1,0,1): soft(X+i*.66,Y+.31,.42,.67,.28,.46,sofa,g,.3,rot=(-.16,0,0))
    for i in(-1,1): box(X+i*1.1,Y,.12,.2,.94,.5,sofa,g,b=.09,seg=6)
    g='pil'; soft(X-.78,Y+.08,.5,.44,.18,.42,cream,g,.8,(-.3,0,.12)); soft(X-.46,Y+.03,.5,.38,.16,.36,och,g,.8,(-.35,.1,-.1)); soft(X+.78,Y+.08,.5,.46,.18,.42,mat('pg',dk(P[0],1.5),.9,bump=.3,scale=200),g,.8,(-.3,0,-.15))
    # столик
    g='tab'; cyl(2.35,1.75,.3,.44,.045,marble,g,b=.012,v=96); cyl(2.35,1.75,.02,.2,.29,oakv,g,r2=.15); cyl(2.82,1.42,.42,.26,.03,walnut,g,b=.008,v=80); cyl(2.82,1.42,.03,.016,.4,black,g); cyl(2.82,1.42,.03,.15,.015,black,g)
    g='dec'; lathe(2.25,1.84,.345,[(0,0),(.05,0),(.085,.08),(.06,.17),(.03,.2),(.04,.23)],cer,g); box(2.48,1.66,.345,.27,.2,.025,mat('bkc98b3c','c98b3c',.7),g,rot=.3,b=.004); box(2.48,1.66,.37,.24,.18,.022,mat('bke6dccb','e6dccb',.7),g,rot=.15,b=.004); lathe(2.82,1.42,.45,[(0,0),(.035,0),(.042,.07)],terr,g)
    for i in range(6): a=i*1.05; tube([(0,0,.2),(.03*math.cos(a),.03*math.sin(a),.38),(.13*math.cos(a),.13*math.sin(a),.5)],.003,leaf,g,(2.25,1.84,.345)); ball(2.25+.13*math.cos(a),1.84+.13*math.sin(a),.85,.022,och,g,(1,1,1.4))
    # кресло
    g='arm'; X,Y=3.95,1.95; o0=len(OBJ); soft(0,0,.2,.74,.72,.26,cream,g,.3);
    for k in range(9): a=math.radians(-15+k*26.25);
    v=[];f=[];n=28
    for j,(z,r) in enumerate([(.16,.36),(.4,.43),(.62,.44),(.72,.43)]):
        for i in range(n+1): a=math.radians(-20+220*i/n); hh=z if j<2 else z*(.86+.14*math.sin(math.radians(180*i/n))); v.append((r*math.cos(a),r*math.sin(a),hh))
    for j in range(3): f+=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for i in range(n)]
    o=mk(v,f,(0,0,0),cream,g); s=o.modifiers.new('so','SOLIDIFY'); s.thickness=.12; s.offset=0; bb=o.modifiers.new('b','BEVEL'); bb.width=.055; bb.segments=5; o.modifiers.new('su','SUBSURF').render_levels=1
    legs(0,0,.5,.5,.2,walnutv,g,r=.02); grp(o0,(X,Y,0),math.radians(-62))
    # торшер
    g='lamp'; cyl(.52,3.42,0,.15,.02,black,g); tube([(.52,3.42,.02),(.52,3.42,1.2),(.52,3.42,1.72)],.01,brass,g); lathe(.52,3.42,1.5,[(.21,0),(.16,.3)],mat('shade','f3e3c4',.9,Transmission_Weight=.35),g); ball(.52,3.42,1.63,.05,bul,g); light(.52,3.42,1.62,40,.08)
    # подвес
    g='pend'; pendant(2.35,1.75,1.72,g,2.7,.3,black,34)
    # консоль и полки
    g='shel'
    for z,x in((1.55,1.5),(1.95,1.72)): shelf(x,WY-.13,z,.95,.22,oak,g)
    g='bk'; books(1.1,WY-.13,1.58,.42,g,seed=3); lathe(1.8,WY-.13,1.58,[(0,0),(.06,0),(.09,.1),(.04,.2),(.045,.23)],terr,g); plant(2.02,WY-.13,1.98,.34,g,9); books(1.35,WY-.13,1.98,.3,g,seed=8,h=.2)
    g='pic'; picture(.02,2.95,1.2,.62,.82,g,'x')
    # шторы, растение
    curtain(.1,.27,.05,.42,2.5,mat('cur','ddd3bf',.95,Transmission_Weight=.15),'cur','y',5); curtain(.1,2.05,.05,.42,2.5,_m['cur'],'cur','y',5); tube([(.1,.05,2.56),(.1,1.1,2.56),(.1,2.3,2.56)],.012,brass,'cur')
    plant(.55,2.6,0,1.0,'plant',19)
    g='pouf'; cyl(1.25,1.05,.03,.29,.36,rust,g,b=.09,v=80)

def grp(i0,loc,rot):
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e)
    for o,_ in OBJ[i0:]: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,rot)

def kitchen():
    shell(win=(.6,2.2,.95,2.3),back=wall2,left=wall2,floor=oak); fr=mat('front',P[0],.45,Coat_Weight=.15);
    g='low'
    for i in range(6): box(.62+i*.64+.02,WY-.33,.1,.62,.6,.78,fr,g,b=.006); box(.62+i*.64+.02,WY-.645,.8,.3,.018,.014,brass,g,b=.004)
    box(2.2,WY-.3,0,3.84,.5,.1,black,g,b=0); box(2.24,WY-.34,.88,3.96,.66,.035,marble,g,b=.006); box(2.24,WY-.018,.915,3.96,.02,.62,marble,g,b=.002)
    for i in range(3): box(.62+i*.64+.02,WY-.19,1.62,.62,.36,.85,oakv,'up',b=.005)
    shelf(3.35,WY-.16,1.62,1.62,.28,oak,'up'); shelf(3.35,WY-.16,2.03,1.62,.28,oak,'up'); box(1.26,WY-.2,1.6,1.8,.02,.012,bul,'up',b=.002)
    g='dec'
    for i in range(6): lathe(2.75+i*.13,WY-.16,1.65,[(0,0),(.03,0),(.045,.05),(.048,.09)],[cer,terr,cer,och,cer,terr][i],g)
    for i in range(3): lathe(3.72+i*.14,WY-.16,1.65,[(0,0),(.05,0),(.055,.14),(.05,.16),(0,.17)],oakv if i%2 else cer,g)
    plant(2.85,WY-.16,2.06,.36,g,9); books(3.2,WY-.16,2.06,.4,g,seed=5,h=.22); lathe(3.9,WY-.16,2.06,[(0,0),(.07,0),(.1,.1),(.05,.22)],terr,g)
    box(1.95,WY-.34,.916,.6,.5,.008,black,g,b=.004)
    lathe(1.85,WY-.3,.925,[(0,0),(.1,0),(.105,.12),(.1,.125)],brass,g); tube([(3.2,WY-.1,.91),(3.2,WY-.1,1.25),(3.2,WY-.2,1.32),(3.2,WY-.32,1.2)],.013,brass,g); box(3.2,WY-.36,.905,.52,.38,.013,chrome,g,b=.004); lathe(2.55,WY-.25,.915,[(0,0),(.09,0),(.15,.07)],terr,g)
    for i in range(5): ball(2.55+.05*math.cos(i*1.3),WY-.25+.05*math.sin(i*1.3),1.0,.036,och if i%2 else rust,g)
    # остров
    g='isl'; box(2.35,1.65,0,1.9,.75,.88,oakv,g,b=.006); box(2.35,1.6,.88,2.1,.95,.045,marble,g,b=.008)
    for i in range(3):
        x=1.7+i*.65; g='st%d'%i; cyl(x,.98,.62,.18,.06,sofa,g,b=.025,v=64); legs(x,.98,.2,.2,.63,black,g,r=.012); cyl(x,.98,.25,.135,.012,brass,g,b=.004)
    g='pend'; [pendant(1.75+i*.6,1.6,1.62,g,2.7,.15,brass,15) for i in range(3)]
    g='isd'; lathe(2.95,1.65,.925,[(0,0),(.06,0),(.1,.12),(.05,.25),(.06,.28)],cer,g)
    for i in range(7): a=i*.9; tube([(0,0,.2),(.05*math.cos(a),.05*math.sin(a),.42),(.2*math.cos(a),.2*math.sin(a),.52+.03*(i%3))],.004,leaf,g,(2.95,1.65,.925)); ball(2.95+.2*math.cos(a),1.65+.2*math.sin(a),1.46+.03*(i%3),.04,leaf2,g,(1.3,1.3,.6))
    box(2.0,1.6,.925,.42,.28,.025,walnut,g,rot=.2); [ball(1.92+i*.09,1.62,.98,.035,och,g) for i in range(3)]
    plant(.5,.45,0,.95,'plant',13); rug(2.35,.75,2.4,.8,cream,'rug',edge=rust)

def bedroom():
    shell(win=(.45,2.1,.5,2.4),floor=oak); g='head'
    for i in range(9): box(.98+i*.345,WY-.07,.25,.335,.1,1.05,mat('hd',P[1],.9,bump=.3,scale=240,Sheen_Weight=.5),g,b=.04,seg=5)
    rug(2.4,1.7,3.3,1.9,cream,'rug')
    g='bed'; X=2.36; box(X,2.75,.1,2.0,2.2,.24,walnut,g,b=.02); soft(X,2.75,.3,1.86,2.1,.3,white,g,.1); o=soft(X,2.35,.37,1.98,1.55,.3,mat('duv','e4dccd',.95,bump=.5,scale=14,Sheen_Weight=.3),g,.15); soft(X,1.82,.44,2.02,.62,.26,rust,g,.15)
    for i in(-1,1): soft(X+i*.46,3.55,.56,.76,.24,.46,white,g,.8,(-.42,0,0)); soft(X+i*.44,3.36,.56,.62,.2,.4,graph if i<0 else och,g,.8,(-.45,0,.06*i))
    for i in(-1,1):
        g='ns'; x=X+i*1.42; box(x,3.7,.28,.5,.4,.24,walnut,g,b=.01); box(x,3.495,.39,.2,.014,.012,brass,g,b=.003); legs(x,3.7,.4,.3,.28,black,g,r=.012); pendant(x,3.62,1.18,'pend',2.7,.13,cream if 0 else brass,16)
    g='dec'; books(X-1.55,3.68,.52,.12,g,seed=2,h=.2); lathe(X+1.4,3.7,.52,[(0,0),(.05,0),(.08,.09),(.03,.18),(.04,.2)],cer,g)
    picture(1.75,WY-.012,1.55,.62,.8,'pic'); picture(2.75,WY-.012,1.55,.62,.8,'pic',cols=('e8dfce','1f4a43','9c4526'))
    c=mat('cur','ddd3bf',.95,Transmission_Weight=.15); curtain(.1,.3,.05,.5,2.5,c,'cur','y',6); curtain(.1,2.3,.05,.5,2.5,c,'cur','y',6); tube([(.1,.03,2.56),(.1,1.2,2.56),(.1,2.6,2.56)],.012,brass,'cur')
    g='bench'; box(X,1.18,.36,1.35,.42,.1,cream,g,b=.045,seg=5); legs(X,1.18,1.15,.3,.37,walnutv,g,r=.018); plant(.5,2.95,0,.95,'plant',14); g='arm'; cyl(3.95,.95,.03,.3,.38,och,g,b=.1,v=80)

def bath():
    global WZ
    shell(win=(.5,1.7,1.2,2.35),back=mat('bw','e9e4da',.8,bump=.1,scale=30),left=wall2,plank=False,floor=marble,skirt=False); g='tile'
    tl=[mat('t%d'%i,dk(P[0],k),.16,Coat_Weight=.6) for i,k in enumerate((.8,1,1.18,1.4))]
    for i in range(42):
        for j in range(8): box(.055+i*.108,WY-.024,.03+j*.196+(0),.104,.022,.192,tl[random.choice((0,1,1,1,2,3))],g,b=.004,seg=2)
    g='tub'; n=72; v=[];f=[]; prof=[(.0,.02),(.62,.02),(.7,.1),(.8,.5),(.82,.6),(.785,.61),(.74,.5),(.62,.17),(.4,.13),(0,.125)]
    for r,h in prof: v+=[(r*1.05*math.cos(2*math.pi*i/n),r*.52*math.sin(2*math.pi*i/n),h) for i in range(n)]
    for j in range(len(prof)-1): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    mk(v,f,(1.35,2.85,0),cer,g); o=cyl(1.35,2.85,.455,1,.004,water,g,b=0,v=72); o.scale=(.76,.375,1); tube([(1.35,3.62,0),(1.35,3.62,.85),(1.35,3.52,.98),(1.35,3.34,.9)],.017,brass,g)
    g='van'; box(3.45,3.72,.45,1.5,.5,.38,walnut,g,b=.008); box(3.45,3.465,.62,1.46,.012,.012,brass,g,b=.002); box(3.45,3.72,.83,1.54,.52,.035,green_m if PAL!='green' else marble,g,b=.006)
    lathe(3.45,3.7,.865,[(0,.02),(.15,.0),(.21,.08),(.215,.13),(.2,.13),(.15,.05),(0,.04)],cer,g); tube([(3.45,3.93,.86),(3.45,3.93,1.18),(3.45,3.82,1.22),(3.45,3.74,1.16)],.013,brass,g)
    g='mir'; cyl(3.45,3.94,1.77-.012,.46,.024,brass,g,b=.004,v=96,rot=(math.pi/2,0,0)); cyl(3.45,3.925,1.77-.012,.44,.024,mirror,g,b=0,v=96,rot=(math.pi/2,0,0))
    for i in(-1,1): ball(3.45+i*.66,3.86,1.8,.085,bul,'pend'); light(3.45+i*.66,3.8,1.8,13,.085); cyl(3.45+i*.66,3.93,1.785,.03,.05,brass,'pend',b=.004,rot=(math.pi/2,0,0))
    pendant(1.35,2.85,1.95,'pend',2.7,.22,brass,20)
    g='dec'; cyl(2.35,2.55,.0,.17,.46,oakv,g,b=.01,v=64); lathe(2.35,2.55,.46,[(0,0),(.045,0),(.05,.13),(.02,.16),(.02,.2)],terr,g); [box(2.95+0*i,3.7,.87+i*.045,.24,.18,.042,[cream,och,cream][i],g,b=.018) for i in range(3)]
    plant(.42,3.6,0,.85,'plant',13,pot=cer); plant(4.25,3.72,.866,.3,'plant',8,pot=terr); rug(2.6,1.6,1.7,.95,cream,'rug',edge=mat('re',P[0],.9))
    g='st0'; box(3.7,2.2,.4,.75,.36,.05,oak,g,b=.01); legs(3.7,2.2,.62,.24,.41,oakv,g,r=.02); box(3.62,2.2,.45,.4,.28,.06,cream,g,b=.025); box(3.62,2.2,.51,.38,.26,.05,och,g,b=.022)

def office():
    shell(win=(.4,2.1,.75,2.35),floor=walnut); g='shel'
    for x in(1.0,2.0,3.0,4.0): box(x,WY-.18,0,.03,.34,2.45,oakv,g,b=.004)
    for z in(.02,.5,.95,1.4,1.85,2.42): shelf(2.5,WY-.18,z,3.03,.34,oak,g)
    g='bk'
    for k,(x,z,w) in enumerate([(1.06,.98,.5),(2.08,.98,.75),(3.06,.98,.35),(1.06,1.43,.8),(2.35,1.43,.5),(3.08,1.43,.8),(1.1,1.88,.35),(2.08,1.88,.55),(3.3,1.88,.55),(1.06,.53,.8),(2.08,.53,.4),(3.08,.53,.75)]): books(x,WY-.17,z,w,g,seed=k+2,h=.3)
    g='dec'; lathe(1.78,WY-.17,.98,[(0,0),(.06,0),(.11,.12),(.05,.25)],terr,g); plant(3.72,WY-.17,.98,.36,g,9); lathe(2.15,WY-.17,1.43,[(0,0),(.05,0),(.06,.2),(.03,.26)],cer,g); plant(1.75,WY-.17,1.88,.4,g,10); ball(2.85,WY-.17,1.97,.09,brass,g); ball(2.75,WY-.17,.64,.11,och,g)
    rug(2.5,1.75,3.0,2.0,mat('rg',dk(P[0],1.35),.95,bump=.5,scale=120),'rug',edge=cream)
    g='desk'; box(2.5,1.95,.71,1.9,.85,.045,walnut,g,b=.012); [box(2.5+i*.8,1.95,.0,.05,.7,.71,walnutv,g,b=.01) for i in(-1,1)]; box(2.5,2.25,.5,1.55,.03,.2,walnut,g,b=.004)
    g='pc'; box(2.42,2.05,.78,.0+.36,.24,.014,chrome,g,b=.005,rot=.1); box(2.4,2.2,.79,.36,.012,.25,black,g,b=.004,rot=.1,tilt=-.2); lathe(3.1,2.1,.755,[(0,0),(.08,0),(.08,.015),(.012,.02),(.012,.3)],brass,g); lathe(3.1,2.1,1.02,[(.14,0),(.05,.13),(0,.13)],och if PAL!='green' else brass,g); ball(3.1,2.1,1.05,.035,bul,g); light(3.1,2.1,1.0,12,.04); lathe(1.85,1.9,.755,[(0,0),(.035,0),(.042,.09)],terr,g); box(2.85,1.8,.755,.22,.3,.02,mat('bk8f3f27','8f3f27',.7),g,rot=-.2,b=.003)
    g='arm'; i0=len(OBJ); soft(0,0,.42,.56,.54,.13,sofa,g,.3); soft(0,-.27,.52,.52,.13,.56,sofa,g,.3,(.14,0,0)); cyl(0,0,.1,.025,.34,black,g)
    for i in range(5): a=i*1.2566; tube([(0,0,.12),(.16*math.cos(a),.16*math.sin(a),.09),(.29*math.cos(a),.29*math.sin(a),.05)],.014,black,g); ball(.29*math.cos(a),.29*math.sin(a),.03,.03,black,g)
    for i in(-1,1): tube([(i*.26,-.16,.46),(i*.34,-.1,.68),(i*.32,.18,.66),(i*.27,.16,.46)],.014,black,g)
    grp(i0,(2.5,1.22,0),.25); pendant(2.5,1.85,1.85,'pend',2.7,.34,black,34); plant(.55,2.75,0,1.05,'plant',15); picture(.02,3.2,1.25,.55,.75,'pic','x')
    c=mat('cur','ddd3bf',.95,Transmission_Weight=.15); curtain(.1,.25,.05,.4,2.5,c,'cur','y',5); curtain(.1,2.28,.05,.4,2.5,c,'cur','y',5); tube([(.1,.03,2.56),(.1,1.2,2.56),(.1,2.5,2.56)],.012,brass,'cur')
    g='pouf'; cyl(4.0,1.0,.03,.3,.38,och,g,b=.1,v=80)
globals()[ROOM.split('-')[0]]()
# ---------- сборка ----------
ORDER=['s0','win','wl']+['wb%d'%i for i in range(8)]+['f%d'%i for i in range(22)]+['tile','slat','head','low','up','rug','bed','isl','sofa','tub','desk','van','shel','ns','tab','arm','st0','st1','st2','bench','pouf','mir','pc','cur','pic','pil','lamp','pend','bk','dec','isd','plant']
N0,N1=6,64  # сборка идёт в этих кадрах
used=[g for g in ORDER if any(q==g for _,q in OBJ)]; furn=[g for g in used if g not in('s0','win','wl') and not g.startswith(('wb','f')) ]
ST={'s0':-99,'win':N0,'wl':N0+2}
for g in used:
    if g.startswith('wb'): ST[g]=N0+3+int(g[2:])*1.1
    if g[0]=='f' and g[1:].isdigit(): ST[g]=N0+5+int(g[1:])*.72
for i,g in enumerate(furn): ST[g]=N0+17+i*(N1-N0-17-11)/max(1,len(furn)-1)
def ease(t): t=min(1,max(0,t)); return 1-(1-t)**3.2
HOME=[(o,g,o.matrix_basis.copy(),o.scale.copy()) for o,g in OBJ]
def back(t): t=min(1,max(0,t)); c=1.25; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def pose(f):
    for i,(o,g,mb,sc) in enumerate(HOME):
        if g=='s0': continue
        d=(i*7%5)*.45 if g in furn or g[0]=='f' else 0; t=(f-ST[g]-d)/11
        o.hide_render=t<=0
        if t>=1: o.matrix_basis=mb; continue
        if t<=0: continue
        k=back(t); o.matrix_basis=mb; q=o.location.copy()
        w=g.startswith('wb') or g=='wl'
        if w: o.location=q+Vector((0,0,(1-ease(t))*1.3)); o.scale=(sc.x,sc.y,sc.z*max(.001,ease(t)))
        elif g[0]=='f' and g[1:].isdigit(): o.location=q+Vector(((1-ease(t))*1.6,0,(1-ease(t))*.55)); o.scale=tuple(s*max(.001,min(1,t*2.2)) for s in sc)
        else: o.location=q+Vector((0,0,(1-k)*1.15)); s=max(.001,.35+.65*ease(t)) if t>.02 else .001; o.scale=tuple(v*s for v in sc)
# ---------- свет ----------
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']
import os; en=nt.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles','studiolights','world','interior.exr')); nt.links.new(en.outputs[0],bg.inputs[0])
def area(loc,at,e,s,c):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=hx(c)[:3]; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return l
sl=bpy.data.lights.new('sun','SUN'); so=bpy.data.objects.new('sun',sl); S.collection.objects.link(so); so.rotation_euler=(Vector((2.6,2.6,0))-Vector((-3.4,-.7,3.9))).to_track_quat('-Z','Y').to_euler(); sl.angle=.02
key=area((6.8,-4.5,6.5),(2.2,2,.6),1,3.5,'fff4e4'); rim=area((-3,6.5,4.5),(2,2,1),1,3,'cfe2ff')
fill=area((2.4,-1.6,2.5),(2.3,2.6,.9),0,2.2,'fff1df')
def mixc(a,b,t): a,b=hx(a),hx(b); return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def lights(n):
    "n: 0 день, 1 вечер"
    bg.inputs[1].default_value=.5*(1-n)+.07*n; sl.energy=6*(1-n)**2+.0; sl.color=mixc('ffeccf','ff9a50',min(1,n*1.6)); key.energy=360*(1-n)+45*n; key.color=mixc('fff4e4','7fa4e8',n); rim.energy=180*(1-n)+60*n; rim.color=mixc('cfe2ff','6d92e6',n)
    q=max(0,(n-.18)/.82);
    for l,e in LAMPS: l.energy=e*3.1*q
    BE.inputs['Emission Strength'].default_value=1.2+9*q
# ---------- камера ----------
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
R=S.render; R.engine='CYCLES'; R.film_transparent=True; S.cycles.film_transparent_glass=True; R.image_settings.file_format='PNG'; R.image_settings.color_mode='RGBA'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.1
C=S.cycles; C.samples=SPP; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.max_bounces=7; C.transmission_bounces=6; C.sample_clamp_indirect=4; R.use_persistent_data=True
pr=bpy.context.preferences.addons['cycles'].preferences
for ty in('OPTIX','CUDA'):
    try: pr.compute_device_type=ty; pr.get_devices(); break
    except Exception: pass
for d in pr.devices: d.use=d.type!='CPU'
C.device='GPU'
try: C.denoising_use_gpu=True
except Exception: pass
def orbit(az,el,dist=17,at=(2.12,2.0,1.02),lens=86):
    a,e=math.radians(az),math.radians(el); v=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); co.location=Vector(at)+v*dist; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
def ev(f): return min(1,max(0,(f-70)/24))
R.resolution_x=W; R.resolution_y=round(W*.92)
fr=[]
for p in FR.split(','):
    if '-' in p: a,b=p.split('-'); fr+=range(int(a),int(b)+1)
    else: fr.append(int(p))
eye='-eye' in ROOM
if eye: # закрываем комнату: потолок, правая стена, небо за окном
    box(WX/2,WY/2-1.5,WZ,WX+.4,WY+4,.1,wall2,'s0',b=0); box(WX+.08,WY/2-1.5,-.02,.16,WY+4,WZ+.02,wall2,'s0',b=0); box(-.08,-1.5,-.02,.16,3,WZ+.02,wall2,'s0',b=0); box(WX/2,-1.5,-.2,WX+.3,3,.18,oak,'s0',b=0)
    sk=mat('sky','dfeaf2',1); q=sk.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=hx('cfe0ee'); q.inputs['Emission Strength'].default_value=1.6; o=box(-6,2,-3,.05,16,9,sk,'s0',b=0); o.visible_shadow=False
    HOME+=[(o,g,o.matrix_basis.copy(),o.scale.copy()) for o,g in OBJ[len(HOME):]]
if ROOM=='living':
    from bpy_extras.object_utils import world_to_camera_view as wv
    import json
    orbit(-58+12*4/94,27-3*4/94); S.render.resolution_x=W; S.render.resolution_y=round(W*.92); bpy.context.view_layer.update()
    V=lambda *p:(lambda c:[round(c.x,5),round(1-c.y,5)])(wv(S,co,Vector(p))); a,b,h,t=WX,WY,WZ,T
    L=[[(-t,0,-.24),(a,0,-.24),(a,b+t,-.24)],[(-t,0,0),(a,0,0),(a,b+t,0),(a,b+t,h),(-t,b+t,h),(-t,0,h),(-t,0,-.24)],[(0,0,h),(0,b,h),(a,b,h),(a,b,0),(0,b,0),(0,0,0),(0,0,h)],[(0,b,0),(0,b,h)],[(a,0,0),(a,0,-.24)],[(a,b+t,-.24),(a,b+t,0)],[(0,.35,.55),(0,1.9,.55),(0,1.9,2.35),(0,.35,2.35),(0,.35,.55)]]
    json.dump([[V(*p) for p in l] for l in L],open(OUT+'/lines.json','w'))
for f in fr:
    fn=f'{OUT}/{f:03d}.png'
    if os.path.exists(fn): continue
    if eye: # взгляд изнутри, 0 — голый бетон, 80 — готовая комната
        pose(f if f<100 else 100); S.view_settings.exposure=.75; [o.material_slots.__getitem__(0).__setattr__('material',wall2 if f>=100 else conc2) for o,_ in OBJ[-6:-2]]; R.film_transparent=False; R.resolution_y=round(W*.56); v=ease(1); lights(0); key.energy=0; sl.energy=9; rim.energy=0; bg.inputs[1].default_value=.6; fill.energy=95; co.location=(3.75,-1.15,1.42); co.rotation_euler=(Vector((1.9,3.4,1.08))-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=22
    else:
        n=ev(f); n=n*n*(3-2*n); lights(n); pose(f); u=min(1,f/94); orbit(-58+12*u,27-3*u)
    R.filepath=fn; bpy.ops.render.render(write_still=True)
print('ГОТОВО',len(fr))

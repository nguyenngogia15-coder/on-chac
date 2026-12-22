import bpy,bmesh,json,math,random,sys,os
import numpy as np
from mathutils import Vector,Matrix,noise,Euler
GEO=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'geo.json')))
cv=lambda p:Vector((p[0],-p[2],p[1]))
def reset(res=(420,420),spp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=10;c.transmission_bounces=10;c.transparent_max_bounces=12;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.blur_glossy=.6
    s.render.resolution_x,s.render.resolution_y=res;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','1'))
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception:pass
    s.render.image_settings.file_format='PNG'
    dv=os.environ.get('DEV')
    if dv:
        pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type=dv;pr.get_devices()
        for d in pr.devices:d.use=d.type==dv
        c.device='GPU';s.render.threads_mode='AUTO';c.denoising_use_gpu=True
    if os.environ.get('WEBP'):s.render.image_settings.file_format='WEBP';s.render.image_settings.quality=90
    return s
def link(o):bpy.context.scene.collection.objects.link(o);return o
def area(loc,size,power,col=(1,1,1),tgt=(0,0,0),sy=None):
    l=bpy.data.lights.new('l','AREA');l.energy=power;l.size=size;l.color=col
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=link(bpy.data.objects.new('l',l));o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def nmat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def studio(ground=-1.4,g=(.30,.32,.325),cam=(0,-7.2,3.1),look=(0,0,-.1),lens=62):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
    area((-4,-3,5.5),3.5,420,(1,.97,.92));area((5,1.5,3.5),1.2,300,(.86,.93,1),sy=4);area((-1.5,5,3.2),4,330,(1,1,1));area((1.5,-6,1.2),1.5,45)
    # phông liền
    bm=bmesh.new();pr=[(-9,0)]+[(4+3*math.sin(a),3-3*math.cos(a)) for a in np.linspace(0,math.pi/2,14)]+[(7,12)]
    vs=[[bm.verts.new((x,y,ground+z)) for x in(-14,14)] for y,z in pr]
    for a,b in zip(vs,vs[1:]):bm.faces.new((a[0],a[1],b[1],b[0]))
    me=bpy.data.meshes.new('g');bm.to_mesh(me);[setattr(p,'use_smooth',True) for p in me.polygons];o=link(bpy.data.objects.new('g',me))
    m,t,b=nmat('g');b.inputs['Base Color'].default_value=(*g,1);b.inputs['Roughness'].default_value=.55;me.materials.append(m)
    c=bpy.data.cameras.new('c');c.lens=lens;co=link(bpy.data.objects.new('c',c));co.location=cam;co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=co
    return co
# ---------- vật liệu ----------
P={ # c1,c2 màu; r nhám; t trong; s sss; m kim loại; b gồ; ns cỡ vân
'quartz':dict(c=[(.93,.95,.97),(1,1,1)],r=.03,t=1,ior=1.545,b=.05,ns=3,milk=.13),
'orthoclase':dict(c=[(.62,.27,.18),(.80,.45,.33),(.86,.62,.52)],r=.32,s=.12,b=.12,ns=5,perth=1),
'plagioclase':dict(c=[(.50,.52,.54),(.74,.74,.72),(.86,.86,.84)],r=.24,s=.2,b=.08,ns=4,coat=.4,str=((0,1,0),70,.35)),
'olivine':dict(c=[(.16,.26,.03),(.34,.46,.07),(.52,.60,.16)],r=.16,t=.55,ior=1.67,b=.12,ns=6),
'pyroxene':dict(c=[(.006,.010,.007),(.014,.020,.014),(.026,.032,.022)],r=.3,b=.25,ns=7,coat=.3),
'hornblende':dict(c=[(.004,.005,.0045),(.009,.011,.009),(.018,.021,.016)],r=.22,b=.2,ns=5,coat=.5,str=('fib',60,.35)),
'biotite':dict(c=[(.006,.004,.003),(.016,.009,.006),(.045,.024,.010)],r=.2,b=.05,ns=3,coat=.45,sheet=1),
'muscovite':dict(c=[(.70,.66,.52),(.84,.82,.72),(.93,.92,.86)],r=.14,t=.62,ior=1.58,b=.05,ns=3,coat=.7,sheet=1),
'calcite':dict(c=[(.93,.90,.80),(.99,.98,.94)],r=.05,t=1,ior=1.6,b=.05,ns=3,milk=.12,veil=1),
'dolomite':dict(c=[(.80,.66,.60),(.90,.82,.77),(.95,.92,.89)],r=.26,s=.35,b=.10,ns=5,coat=.5),
'gypsum':dict(c=[(.86,.87,.86),(.97,.97,.95)],r=.12,t=.9,ior=1.525,b=.06,ns=4,milk=.06,veil=1,str=('fib',45,.15)),
'halite':dict(c=[(.93,.95,.97),(1,1,1)],r=.07,t=1,ior=1.544,b=.08,ns=4,milk=.15,veil=1),
'fluorite':dict(c=[(.10,.42,.28),(.22,.62,.45),(.42,.30,.66)],r=.06,t=.95,ior=1.434,b=.05,ns=1.2,milk=.1,veil=1),
'apatite':dict(c=[(.05,.18,.11),(.13,.34,.22),(.26,.48,.32)],r=.2,t=.45,ior=1.633,b=.22,ns=5,str=('fib',30,.2)),
'talc':dict(c=[(.62,.70,.62),(.80,.85,.79),(.92,.94,.90)],r=.38,s=.3,b=.10,ns=5,coat=.35,sheet=1),
'kaolinite':dict(c=[(.74,.70,.62),(.85,.82,.75),(.92,.90,.86)],r=.95,s=.05,b=.35,ns=9),
'garnet':dict(c=[(.10,.006,.010),(.22,.014,.018),(.34,.03,.025)],r=.12,t=.3,ior=1.78,b=.12,ns=5,coat=.6),
'topaz':dict(c=[(.80,.52,.24),(.92,.70,.42),(.96,.82,.60)],r=.07,t=.9,ior=1.62,b=.5,ns=4,milk=.12,str=('fib',38,1.3)),
'tourmaline':dict(c=[(.004,.004,.005),(.009,.010,.011),(.018,.019,.020)],r=.14,b=.6,ns=5,coat=.7,str=('fib',40,1.8)),
'aquamarine':dict(c=[(.42,.74,.80),(.62,.86,.90),(.80,.94,.95)],r=.07,t=.88,ior=1.58,b=.05,ns=3,milk=.12,str=('fib',35,.12)),
'corundum':dict(c=[(.10,.09,.075),(.20,.18,.15),(.30,.25,.22)],r=.30,s=.05,b=.4,ns=6,coat=.4,str=('hor',16,1.2)),
'aragonite':dict(c=[(.80,.76,.68),(.92,.90,.85),(.97,.96,.94)],r=.2,s=.3,t=.25,ior=1.6,b=.08,ns=6,coat=.4,str=('fib',40,.2)),
'pyrite':dict(c=[(.50,.43,.27),(.66,.58,.39)],r=.17,m=1,b=.06,ns=5,str=('cube',34,.35)),
'chalcopyrite':dict(c=[(.70,.42,.10),(.82,.54,.16),(.42,.25,.46),(.20,.32,.52)],r=.24,m=1,b=.18,ns=2.2),
'galena':dict(c=[(.40,.43,.48),(.58,.61,.66)],r=.18,m=1,b=.07,ns=4,step=1),
'sphalerite':dict(c=[(.035,.012,.005),(.10,.034,.010),(.24,.09,.02)],r=.12,t=.12,ior=2.37,b=.1,ns=4,coat=.6),
'magnetite':dict(c=[(.045,.047,.052),(.10,.105,.115)],r=.33,m=.85,b=.16,ns=7),
'hematite':dict(c=[(.13,.14,.16),(.26,.28,.32),(.24,.13,.12)],r=.2,m=1,b=.08,ns=3),
'goethite':dict(c=[(.03,.014,.006),(.085,.036,.012),(.26,.12,.03)],r=.3,b=.18,ns=5,coat=.25)}
def mat(k,frac=False,bands=True):
    p=dict(P[k])
    if not bands:p.pop('str',None)
    m,t,b=nmat(k+('_f' if frac else ''));N=t.nodes;L=t.links.new
    tc=N.new('ShaderNodeTexCoord');co=tc.outputs['Object']
    def noi(s,d=6,r=.6,dist=0):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;n.inputs['Distortion'].default_value=dist;L(co,n.inputs['Vector']);return n.outputs[0]
    ra=N.new('ShaderNodeValToRGB');C=p['c'];e=ra.color_ramp.elements;e[0].position=.33;e[0].color=(*C[0],1);e[1].position=.68;e[1].color=(*C[-1],1)
    for i,c in enumerate(C[1:-1]):e.new(.33+.35*(i+1)/(len(C)-1)).color=(*c,1)
    L(noi(p['ns']*.45,8,.62,.4),ra.inputs[0]);col=ra.outputs[0]
    if p.get('perth'):
        w=N.new('ShaderNodeTexNoise');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,2.2,1.6);L(co,mp.inputs[0]);L(mp.outputs[0],w.inputs['Vector']);w.inputs['Detail'].default_value=5;r2=N.new('ShaderNodeValToRGB');r2.color_ramp.elements[0].position=.52;r2.color_ramp.elements[1].position=.72;L(w.outputs[0],r2.inputs[0])
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L(r2.outputs[0],mx.inputs[0]);mx.inputs[0].default_value=0;L(col,mx.inputs[6]);mx.inputs[7].default_value=(.90,.66,.55,1);col=mx.outputs[2]
    L(col,b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=p.get('m',0);b.inputs['IOR'].default_value=p.get('ior',1.55)
    # nhám không đều
    rr=N.new('ShaderNodeMapRange');base=p['r']*(1.25 if frac else 1);rr.inputs['From Min'].default_value=.35;rr.inputs['From Max'].default_value=.7;rr.inputs['To Min'].default_value=base*.55;rr.inputs['To Max'].default_value=min(1,base*1.9+.02);L(noi(p['ns']*2.2,7,.7),rr.inputs[0]);L(rr.outputs[0],b.inputs['Roughness'])
    if p.get('t'):
        if p.get('milk') is not None:
            tr=N.new('ShaderNodeValToRGB');mk=p['milk'];tr.color_ramp.elements[0].position=.60-mk*.5;tr.color_ramp.elements[1].position=.80-mk*.5;tr.color_ramp.elements[0].color=(p['t'],)*3+(1,);v=max(0,p['t']-.35-mk);tr.color_ramp.elements[1].color=(v,v,v,1);L(noi(1.7,9,.68,.8),tr.inputs[0]);L(tr.outputs[0],b.inputs['Transmission Weight'])
        else:b.inputs['Transmission Weight'].default_value=p['t']
    if p.get('s'):b.inputs['Subsurface Weight'].default_value=p['s'];b.inputs['Subsurface Radius'].default_value=(.25,.2,.16);b.inputs['Subsurface Scale'].default_value=.35
    if p.get('coat'):b.inputs['Coat Weight'].default_value=p['coat'];b.inputs['Coat Roughness'].default_value=.08
    # gồ: nhiễu lớn + vi hạt + khía
    def add(a,b_,wa,wb):
        x=N.new('ShaderNodeMath');x.operation='MULTIPLY';x.inputs[1].default_value=wa;L(a,x.inputs[0]) if a else None
        y=N.new('ShaderNodeMath');y.operation='MULTIPLY_ADD';y.inputs[1].default_value=wb;L(b_,y.inputs[0]);L(x.outputs[0],y.inputs[2]);return y.outputs[0]
    h=add(noi(p['ns'],6,.6),noi(p['ns']*7,4,.6),.7,.18 if not frac else .4)
    vo=N.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=2.3;L(co,vo.inputs['Vector']);cr=N.new('ShaderNodeMapRange');cr.inputs['From Max'].default_value=.012;L(vo.outputs[0],cr.inputs[0]);h=add(h,cr.outputs[0],1,.12)
    if p.get('str'):
        ax,fr,am=p['str']
        def band(v,fr):
            sx=N.new('ShaderNodeVectorMath');sx.operation='DOT_PRODUCT';sx.inputs[1].default_value=v;L(co,sx.inputs[0]);n1=N.new('ShaderNodeTexNoise');n1.noise_dimensions='1D';n1.inputs['Scale'].default_value=fr;n1.inputs['Detail'].default_value=3;L(sx.outputs['Value'],n1.inputs['W']);return n1.outputs[0]
        if ax=='fib':
            mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(fr*.4,fr*.4,.8);L(co,mp.inputs[0]);n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=1;n1.inputs['Detail'].default_value=4;L(mp.outputs[0],n1.inputs['Vector']);h=add(h,n1.outputs[0],1,am)
        elif ax=='hor':h=add(h,band((0,0,1),fr),1,am)
        elif ax=='cube':
            g=N.new('ShaderNodeNewGeometry');vt=N.new('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='WORLD';vt.convert_to='OBJECT';L(g.outputs['True Normal'],vt.inputs[0]);ab=N.new('ShaderNodeVectorMath');ab.operation='ABSOLUTE';L(vt.outputs[0],ab.inputs[0]);sp=N.new('ShaderNodeSeparateXYZ');L(ab.outputs[0],sp.inputs[0])
            for i,v in enumerate([(0,1,0),(0,0,1),(1,0,0)]):
                q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L(band(v,fr),q.inputs[0]);L(sp.outputs[i],q.inputs[1]);h=add(h,q.outputs[0],1,am)
        else:
            nn=GEO['plagioclase']['cut'][1];v=cv(nn);h=add(h,band(tuple(v),fr),1,am)
            # sọc sáng tối
            bd=N.new('ShaderNodeMapRange');bd.inputs['From Min'].default_value=.42;bd.inputs['From Max'].default_value=.58;bd.inputs['To Min'].default_value=.62;bd.inputs['To Max'].default_value=1.05;L(band(tuple(v),fr*.45),bd.inputs[0]);mu=N.new('ShaderNodeVectorMath');mu.operation='SCALE';L(col,mu.inputs[0]);L(bd.outputs[0],mu.inputs['Scale']);L(mu.outputs[0],b.inputs['Base Color'])
    if p.get('step') or (frac and k in('halite','calcite','dolomite','fluorite','orthoclase','plagioclase','galena')):
        v2=N.new('ShaderNodeTexVoronoi');v2.distance='CHEBYCHEV';v2.inputs['Scale'].default_value=2.6;L(co,v2.inputs['Vector']);sp=N.new('ShaderNodeSeparateColor');L(v2.outputs['Color'],sp.inputs[0]);h=add(h,sp.outputs[0],1,.16)
    bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=min(1,p['b']*(2.2 if frac else 1.5)+.08);bu.inputs['Distance'].default_value=.09;L(h,bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal'])
    if p.get('coat'):L(bu.outputs[0],b.inputs['Coat Normal'])
    return m
def veilmat():
    m,t,b=nmat('veil');N=t.nodes;L=t.links.new;tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=5;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.7;L(tc.outputs['Object'],n.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.52;r.color_ramp.elements[1].position=.8;r.color_ramp.elements[1].color=(.55,.55,.55,1);L(n.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Alpha']);b.inputs['Base Color'].default_value=(1,1,1,1);b.inputs['Roughness'].default_value=.15;return m
# ---------- hình ----------
def tomesh(faces,name='m',scale=1,rot=None,cl=True):
    bm=bmesh.new();vs=[]
    def gv(p):
        q=cv(p)*scale
        for v in vs:
            if (v.co-q).length<1e-4:return v
        v=bm.verts.new(q);vs.append(v);return v
    for f in faces:
        l=[]
        for p in f['p']:
            v=gv(p)
            if v not in l:l.append(v)
        if len(l)>2:
            try:x=bm.faces.new(l);x.material_index=1 if f.get('cl') else 0
            except ValueError:pass
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return bm
def tess(bm,L):
    for _ in range(7):
        bmesh.ops.triangulate(bm,faces=bm.faces)
        e=[x for x in bm.edges if x.calc_length()>L]
        if not e or len(bm.verts)>40000:break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=False)
    bmesh.ops.triangulate(bm,faces=bm.faces)
def obj(bm,name,mats,bevel=.012,smooth=False,parent=None):
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new(name,me));[me.materials.append(m) for m in mats]
    if smooth:[setattr(q,'use_smooth',True) for q in me.polygons]
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(20)
    if parent:o.parent=parent
    return o
def rough(bm,planes,amp,kind,seed=0):
    """dịch đỉnh gần mặt vỡ theo cùng một trường nên hai mảnh vẫn khớp nhau"""
    for v in bm.verts:
        c=v.co.copy();d=Vector((0,0,0))
        for n,k,o in planes:
            s=abs(c.dot(n)-k)
            if s<.004:
                r=(c-o).length
                if kind=='shell':d+=n*(amp*(.9*(r*.55)**2-.3*r+.035*math.sin(r*26)*min(1,r*1.5)+.10*noise.noise(c*2.3)))
                else:d+=n*amp*(.7*noise.fractal(c*3,1,2,5)+.25*noise.noise(c*14))
        v.co=c+d
def dents(bm,a,f=2.5,seed=0):
    bm.normal_update()
    for v in bm.verts:
        q=v.co*f+Vector((seed*3.1,0,0));v.co+=v.normal*a*(noise.fractal(q,1,2,5))
def rndrot(r,t=math.pi):return Euler((r.uniform(-t,t),r.uniform(-t,t),r.uniform(-math.pi,math.pi))).to_matrix().to_4x4()
NOCUT={'tourmaline':'shell','aquamarine':'shell','corundum':'shell','quartz':'shell','olivine':'shell','garnet':'shell','apatite':'shell','pyrite':'rough','magnetite':'rough','hematite':'rough','chalcopyrite':'rough','kaolinite':'rough'}
def cellplanes(cells,r):
    pl=[]
    for c in cells:
        for f in c:
            if f['cl']:
                n=cv(f['n']).normalized();p=cv(f['p'][0]);k=n.dot(p)
                if n.x<-1e-6 or(abs(n.x)<1e-6 and(n.y<-1e-6 or(abs(n.y)<1e-6 and n.z<0))):n=-n;k=-k
                if not any((n-a).length<1e-3 and abs(k-b)<1e-3 for a,b,_ in pl):
                    t=n.orthogonal().normalized();o=n*k+t*r.uniform(.5,1)+n.cross(t)*r.uniform(-.8,.8);pl.append((n,k,o))
    return pl
def sheets(k,root,ex,r,mats):
    n={'talc':9}.get(k,15);T=.52/n;pcs=[]
    for i in range(n):
        N=72;bm=bmesh.new();R0=.98+.05*r.random();ox,oy=r.uniform(-.05,.05),r.uniform(-.05,.05);sd=r.uniform(0,99);th=T*(.86);sh=1-(.35*r.random() if i>n-4 else 0)*1
        ring=[]
        for j in range(N):
            a=2*math.pi*j/N;hx=math.cos(math.pi/6)/math.cos((a%(math.pi/3))-math.pi/6);q=noise.fractal(Vector((math.cos(a)*1.7,math.sin(a)*1.7,sd*.03)),1,2,5);q2=noise.fractal(Vector((math.cos(a)*5,math.sin(a)*5,sd)),1,2,4)
            ring.append((R0*(hx*(1+.13*q)+.035*q2)*sh,a))
        z=(i-n/2)*T;K=9;top=[];bot=[]
        for lay,arr in((th/2,top),(-th/2,bot)):
            cen=bm.verts.new((ox,oy,z+lay));rows=[]
            for m_ in range(1,K+1):rows.append([bm.verts.new((ox+R*m_/K*math.cos(a),oy+R*m_/K*math.sin(a),z+lay)) for R,a in ring])
            for j in range(N):
                f=[cen,rows[0][j],rows[0][(j+1)%N]];bm.faces.new(f)
                for m_ in range(K-1):bm.faces.new((rows[m_][j],rows[m_+1][j],rows[m_+1][(j+1)%N],rows[m_][(j+1)%N]))
            arr.append(rows[-1])
        for j in range(N):bm.faces.new((top[0][j],bot[0][j],bot[0][(j+1)%N],top[0][(j+1)%N]))
        # uốn nhẹ, tách lá
        an=r.uniform(0,6.28);cu=(.012+.05*ex*(i/n)**2)*r.uniform(.5,1.4)
        for v in bm.verts:
            u=v.co.x*math.cos(an)+v.co.y*math.sin(an);v.co.z+=cu*u*u*1.3+.012*noise.noise(v.co*1.6)
        if ex:
            g=(i-n/2)/n;tl=.30*r.uniform(-.5,1)*(i/n);M=Matrix.Translation((r.uniform(-.12,.12)*ex*(1+i/n*2),r.uniform(-.12,.12)*ex*(1+i/n*2),g*1.5*ex))@Matrix.Rotation(tl*ex,4,Vector((math.cos(an),math.sin(an),0)));bm.transform(M)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);pcs.append(obj(bm,'s',[mats[0]],bevel=0,smooth=False,parent=root))
        me=pcs[-1].data;[setattr(p,'use_smooth',abs(p.normal.z)>.6) for p in me.polygons]
def sat(k,root,specs,ex,mats,scalebevel=.01):
    for (loc,s,rot) in specs:
        bm=tomesh(GEO[k]['whole'],scale=s);L=Vector(loc);bm.transform(Matrix.Translation(L*(1+.55*ex))@rot);obj(bm,'sat',[mats[0],mats[0]],bevel=scalebevel*s*2,parent=root)
def grains(root,ex,r,m):
    pts=[];ax=Vector((1.25,.95,.85));s=.112;hp=[(Vector([r.gauss(0,1) for _ in range(3)]).normalized(),r.uniform(.72,.98)) for _ in range(14)]
    for x in np.arange(-1.4,1.4,s):
        for y in np.arange(-1.1,1.1,s):
            for z in np.arange(-1,1,s):
                p=Vector((x,y,z))+Vector([r.uniform(-.3,.3)*s for _ in range(3)]);q=(p.x/ax.x)**2+(p.y/ax.y)**2+(p.z/ax.z)**2
                if q<1.5 and all(Vector((p.x/ax.x,p.y/ax.y,p.z/ax.z)).dot(n)<d+.05*noise.noise(p*2.5) for n,d in hp):pts.append(p)
    pl=[(Vector([r.uniform(-1,1) for _ in range(3)]).normalized(),r.uniform(-.2,.2)) for _ in range(3)]
    base=[]
    for i in range(16):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=s*.95)
        for _ in range(9):
            n=Vector([r.uniform(-1,1) for _ in range(3)]).normalized();d=s*r.uniform(.5,.78)
            for v in bm.verts:
                t=v.co.dot(n)-d
                if t>0:v.co-=n*t
        dents(bm,.012,9,i);me=bpy.data.meshes.new('gr');bm.to_mesh(me);bm.free();me.materials.append(m[i%len(m)]);base.append(me)
    ce={}
    ks=[tuple(p.dot(n)>d for n,d in pl) for p in pts]
    for p,k in zip(pts,ks):ce.setdefault(k,[]).append(p)
    for p,k in zip(pts,ks):
        c=sum(ce[k],Vector())/len(ce[k]);o=link(bpy.data.objects.new('g',r.choice(base)));o.location=p+c*1.2*ex;o.rotation_euler=[r.uniform(0,6) for _ in range(3)];o.scale=[r.uniform(.8,1.12)]*3;o.parent=root
def lump(k,root,ex,r,mats):
    """khối đất (kaolinite) hoặc dạng thận (goethite), bổ bằng mặt phẳng"""
    bm=bmesh.new()
    if k=='kaolinite':
        bm.free();bm=tomesh([{**f,'cl':False} for f in GEO[k]['whole']],scale=1.0);tess(bm,.07);dents(bm,.10,1.7);dents(bm,.035,6)
    else:
        for i in range(34):
            a=r.uniform(0,6.28);u=r.uniform(-.15,1);R=.85;p=Vector((R*math.cos(a)*math.sqrt(1-u*u)*1.25,R*math.sin(a)*math.sqrt(1-u*u),R*u*.8-.1));bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r.uniform(.26,.46),matrix=Matrix.Translation(p))
        bmesh.ops.create_icosphere(bm,subdivisions=3,radius=.85,matrix=Matrix.Translation((0,0,-.1)))
        me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new('t',me));q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.035;s=o.modifiers.new('s','SMOOTH');s.iterations=2
        dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new();bm.from_mesh(o.evaluated_get(dg).to_mesh());bpy.data.objects.remove(o);dents(bm,.02,5)
    pcs=[bm]
    if ex:
        for n,d in[(Vector((1,.25,.2)).normalized(),.05),(Vector((-.3,1,.25)).normalized(),-.05),(Vector((.2,-.2,1)).normalized(),.1)]:
            out=[]
            for b in pcs:
                for sg in(1,-1):
                    c=b.copy();g=bmesh.ops.bisect_plane(c,geom=c.verts[:]+c.edges[:]+c.faces[:],plane_co=n*d,plane_no=n*sg,clear_outer=True);ed=[e for e in g['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
                    if len(c.verts)<20:c.free();continue
                    f=bmesh.ops.triangle_fill(c,edges=ed,use_beauty=True)['geom'];nf=[x for x in f if isinstance(x,bmesh.types.BMFace)]
                    for x in nf:x.material_index=1
                    for _ in range(4):
                        e=list({e for x in c.faces if x.material_index==1 for e in x.edges if e.calc_length()>.08})
                        if not e:break
                        bmesh.ops.subdivide_edges(c,edges=e,cuts=1);bmesh.ops.triangulate(c,faces=c.faces)
                    rough(c,[(n,d,n*d)],.07,'rough');bmesh.ops.recalc_face_normals(c,faces=c.faces);out.append(c)
                b.free()
            pcs=out
    for b in pcs:
        c=sum((v.co for v in b.verts),Vector())/len(b.verts)
        if ex:bm=b;b.transform(Matrix.Translation(c*.6*ex))
        o=obj(b,'l',mats,bevel=0,smooth=True,parent=root)
        for p_ in o.data.polygons:p_.use_smooth=p_.material_index==0 or k=='kaolinite'
def needles(root,ex,r,m):
    # aragonite: que nhon toa tia
    N=110;ga=math.pi*(3-math.sqrt(5))
    for i in range(N):
        z=1-1.55*(i+.5)/N;a=i*ga+r.uniform(-.25,.25);q=math.sqrt(1-z*z);d=Vector((q*math.cos(a),q*math.sin(a),z+r.uniform(-.1,.1))).normalized()
        L=r.uniform(.75,1.35);w=r.uniform(.055,.105);bm=bmesh.new();R=[]
        for h,s in((0,.75),(.55*L,1),(.86*L,.8)):R.append([bm.verts.new((w*s*math.cos(j*math.pi/3),w*s*.8*math.sin(j*math.pi/3),h)) for j in range(6)])
        t=bm.verts.new((r.uniform(-.2,.2)*w,0,L));b=bm.verts.new((0,0,0))
        for A,B in zip(R,R[1:]):
            for j in range(6):bm.faces.new((A[j],A[(j+1)%6],B[(j+1)%6],B[j]))
        for j in range(6):bm.faces.new((R[-1][j],R[-1][(j+1)%6],t));bm.faces.new((R[0][(j+1)%6],R[0][j],b))
        M=d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(r.uniform(0,6),4,'Z');bm.transform(Matrix.Translation(d*(.05+ex*r.uniform(.25,.75)))@M);obj(bm,'n',[m],bevel=.004,parent=root)
def specimen(k,ex=0,sats=True):
    r=random.Random(len(k)*31+ord(k[0]));root=link(bpy.data.objects.new('root',None));M=[mat(k),mat(k,True)]
    if P[k].get('sheet'):sheets(k,root,ex,r,M);return root
    if k=='olivine':
        g=[]
        for f in(.55,1,1,1.5):
            q=mat(k);g.append(q)
            for e in [n for n in q.node_tree.nodes if n.type=='VALTORGB'][0].color_ramp.elements:e.color=tuple(min(1,c*f) for c in e.color[:3])+(1,)
        grains(root,ex,r,g);return root
    if k=='aragonite':needles(root,ex,r,M[0]);return root
    if k in('kaolinite','goethite'):lump(k,root,ex,r,M);return root
    G=GEO[k];kind=NOCUT.get(k)
    if ex==0:
        bm=tomesh([{**f,'cl':False} for f in G['whole']]);tess(bm,.12) if k in('apatite','hornblende','pyroxene','orthoclase') else None
        if k in('apatite','hornblende','pyroxene','orthoclase'):dents(bm,.012,2.2)
        obj(bm,'w',M,bevel=0 if k in('apatite','hornblende','pyroxene','orthoclase') else .014,parent=root)
        if k in('apatite','hornblende','pyroxene','orthoclase'):pass
    else:
        pl=cellplanes(G['cells'],r)
        for c in G['cells']:
            ps=[cv(p) for f in c for p in f['p']];ce=sum(ps,Vector())/len(ps);bm=tomesh(c)
            if kind:
                tess(bm,.06);rough(bm,pl,.26 if kind=='shell' else .10,kind)
            bm.transform(Matrix.Translation(ce*(.55 if not kind else 1.15 if kind=='shell' else .7)*ex));o=obj(bm,'c',M,bevel=0 if kind else .009,parent=root)
            if kind=='shell':
                for q in o.data.polygons:q.use_smooth=q.material_index==1
    if P[k].get('veil'):
        vm=veilmat();ns=[cv(n) for n in G['cut']] or [Vector((0,0,1))]
        for i in range(5):
            n=r.choice(ns).normalized();bm=bmesh.new();rad=r.uniform(.2,.42)*(.6 if ex else 1);bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=rad)
            c=Vector([r.uniform(-.3,.3) for _ in range(3)])*(0 if ex and i else 1)
            bm.transform(Matrix.Translation(c)@n.to_track_quat('Z','Y').to_matrix().to_4x4())
            if not ex:obj(bm,'v',[vm],bevel=0,parent=root)
            else:bm.free()
    if sats:
        S={'quartz':[((.52,.12,-.55),.62,(.5,.35)),((-.48,.2,-.6),.6,(-.45,.3)),((.1,-.5,-.75),.5,(.1,-.5)),((-.3,-.45,-.9),.42,(-.5,-.45)),((.55,-.42,-.95),.38,(.7,-.4)),((-.75,-.15,-1.0),.36,(-.8,0)),((.12,.55,-.7),.55,(.1,.5)),((.85,.2,-1.05),.32,(.9,.2))],
         'halite':[((.75,-.45,-.45),.42,0),((-.72,.3,-.5),.4,0),((.1,-.78,-.5),.33,0)],'pyrite':[((.7,-.35,-.35),.55,0),((-.65,-.5,-.45),.42,0),((.1,.35,.68),.45,0)],
         'galena':[((.72,-.4,-.4),.5,0),((-.6,-.55,-.45),.42,0)],'magnetite':[((.8,-.3,-.5),.5,1),((-.75,-.4,-.55),.45,1),((-.1,-.85,-.65),.35,1),((.3,.7,-.4),.5,1)],
         'garnet':[((.85,-.55,-.6),.38,1),((-.95,-.3,-.55),.42,1)],'dolomite':[((.95,-.5,-.25),.45,1),((-.95,-.4,-.3),.42,1),((.2,-.95,-.35),.36,1),((.2,.4,.62),.42,1)],
         'chalcopyrite':[((.75,-.3,-.35),.6,1),((-.75,-.2,-.3),.55,1),((.05,-.75,-.4),.45,1),((.1,.5,.45),.5,1)],'sphalerite':[((.8,-.45,-.5),.45,1),((-.8,-.4,-.5),.45,1)],
         'hematite':[((.25,-.2,.12),.8,2),((-.3,.15,.05),.75,2),((.1,.35,-.05),.7,2),((-.15,-.35,-.1),.6,2)],'fluorite':[((.75,-.5,-.5),.4,0),((-.75,-.45,-.52),.36,0)]}.get(k,[])
        L=[]
        for loc,s,t in S:
            if isinstance(t,tuple):rot=Matrix.Rotation(t[0]*.8,4,'Y')@Matrix.Rotation(-t[1]*.8,4,'X')@Matrix.Rotation(r.uniform(0,1),4,'Z')
            elif t==0:rot=Matrix.Rotation(r.uniform(-.5,.5),4,'Z')@Matrix.Rotation(r.uniform(-.2,.2),4,'X')
            elif t==2:rot=Matrix.Rotation(r.uniform(.5,1.3)*r.choice((1,-1)),4,Vector((r.uniform(-1,1),r.uniform(-1,1),0)).normalized())
            else:rot=rndrot(r)
            L.append((loc,s,rot))
        if ex and k in('quartz','hematite'):L=[]
        sat(k,root,L,ex,M)
    return root
def lay(k,root):
    if k in('calcite','dolomite'):
        n=cv(GEO[k]['cut'][0]);R=Matrix.Rotation(.12,4,'Z')@n.rotation_difference(Vector((0,0,1))).to_matrix().to_4x4()
        for o in root.children:o.matrix_basis=R@o.matrix_basis
    if k=='gypsum':
        n=cv(GEO[k]['cut'][0]);R=Matrix.Rotation(1.15,4,'X')@n.rotation_difference(Vector((0,0,1))).to_matrix().to_4x4()
        for o in root.children:o.matrix_basis=R@o.matrix_basis
def fit(root,R=1.42,ground=-1.4):
    """chuẩn hoá kích thước, đặt lên nền"""
    dg=bpy.context.evaluated_depsgraph_get();dg.update();pts=[]
    for o in root.children:
        M=o.matrix_world;pts+=[M@Vector(c) for c in o.bound_box] if o.name[0]=='g' else [M@v.co for v in list(o.data.vertices)[::3 if len(o.data.vertices)>300 else 1]]
    z0=min(p.z for p in pts);z1=max(p.z for p in pts);rx=max(math.hypot(p.x,p.y) for p in pts);s=min(R*1.12/rx,2*R/(z1-z0));return s,z0,z1

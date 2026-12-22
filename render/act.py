import sys;sys.path.insert(0,'.')
from lib import *
EXT='.webp' if os.environ.get('WEBP') else '.png'
H={'topaz':8,'tourmaline':7.2,'aquamarine':7.7,'corundum':9,'aragonite':3.7,'quartz':7,'orthoclase':6,'plagioclase':6.2,'olivine':6.7,'pyroxene':5.7,'hornblende':5.6,'biotite':2.7,'muscovite':2.5,'calcite':3,'dolomite':3.7,'gypsum':2,'halite':2.5,'fluorite':4,'apatite':5,'talc':1,'kaolinite':2.2,'garnet':7,'pyrite':6.2,'chalcopyrite':3.7,'galena':2.5,'sphalerite':3.7,'magnetite':6,'hematite':6,'goethite':5.2}
VC=dict(aragonite='f4f4ee',orthoclase='f4f4ee',plagioclase='f4f4ee',pyroxene='c3cdbf',hornblende='c3cdbf',biotite='c9bfae',muscovite='f4f4ee',calcite='f4f4ee',dolomite='f4f4ee',gypsum='f4f4ee',halite='f4f4ee',fluorite='f4f4ee',apatite='f4f4ee',talc='eef3ec',kaolinite='f2ede2',pyrite='141d19',chalcopyrite='131a12',galena='33363a',sphalerite='d9b56e',magnetite='08090a',hematite='7c1d10',goethite='9a5d12')
lin=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))
def simple(name,c,r=.4,**kw):
    m,t,b=nmat(name);b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    for a,v in kw.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def box(size,loc,m,bevel=.03):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bm.transform(Matrix.Translation(loc)@Matrix.Diagonal((*size,1)));return obj(bm,'b',[m],bevel=bevel)
def slab(k):
    r=random.Random(3);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bm.transform(Matrix.Diagonal((3.1,2.3,1.5,1)))
    for i in range(13):
        a=2*math.pi*i/13+r.uniform(-.2,.2);n=Vector((math.cos(a),math.sin(a),r.uniform(-.35,.15))).normalized();d=(1.35 if abs(math.cos(a))>.6 else 1.02)*r.uniform(.88,1.05)
        g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=n*d,plane_no=n,clear_outer=True);bmesh.ops.edgeloop_fill(bm,edges=[e for e in g['geom_cut'] if isinstance(e,bmesh.types.BMEdge)])
    tess(bm,.09);bm.normal_update()
    for v in bm.verts:
        t=max(0,.75-v.co.z);w=min(1,t*6);v.co+=v.normal*(.07*w)*noise.fractal(v.co*2.6,1,2,5)
        if w==0:v.co.z+=.012*noise.noise(v.co*2)
    bm.transform(Matrix.Translation((0,0,-.75)));o=obj(bm,'slab',[mat(k,True),mat(k,True,False)],bevel=0)
    for q in o.data.polygons:q.material_index=0 if q.normal.z>.8 else 1
    if k in('kaolinite',):[setattr(p,'use_smooth',True) for p in o.data.polygons]
    return o
def mark(x0,x1,y,z,w,col,dens,groove=False):
    nx,ny=200,8;bm=bmesh.new();R=random.Random(5);V=[]
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx;yy=y+.05*math.sin(x*2.1)+.012*noise.noise(Vector((x*6,0,0)));ww=w*(.8+.35*noise.noise(Vector((x*3,4,0))))
        V.append([bm.verts.new((x,yy+ww*(j/ny-.5),z)) for j in range(ny+1)])
    for i in range(nx):
        for j in range(ny):bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    uv=bm.loops.layers.uv.new('u')
    for i,f in enumerate(bm.faces):
        for l in f.loops:
            l[uv].uv=((l.vert.co.x-x0)/(x1-x0),0)
    for i in range(nx+1):
        for j in range(ny+1):V[i][j].tag=False
    k=0
    for i in range(nx):
        for j in range(ny):
            f=bm.faces[k] if False else None
    bm.faces.ensure_lookup_table();idx={}
    for i in range(nx+1):
        for j in range(ny+1):idx[V[i][j]]=j/ny
    for f in bm.faces:
        for l in f.loops:l[uv].uv=(l[uv].uv.x,idx[l.vert])
    m,t,b=nmat('mark');N=t.nodes;L=t.links.new;b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.1
    u=N.new('ShaderNodeUVMap');s=N.new('ShaderNodeSeparateXYZ');L(u.outputs[0],s.inputs[0])
    lim=N.new('ShaderNodeValue');lim.outputs[0].default_value=0
    def M(op,a,b_=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b_)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L(v,q.inputs[i])
        return q.outputs[0]
    ls=M('LESS_THAN',s.outputs[0],lim.outputs[0]);c=M('ABSOLUTE',M('SUBTRACT',s.outputs[1],.5));edge=M('MULTIPLY',M('SUBTRACT',.5,c),5)
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(7,60,20);L(tc.outputs['Object'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.75;L(mp.outputs[0],n.inputs['Vector'])
    al=M('MULTIPLY',M('SUBTRACT',n.outputs[0],.62-.36*dens),6);al=M('MINIMUM',M('MAXIMUM',al,0),1);al=M('MULTIPLY',M('MINIMUM',edge,1),al);al=M('MULTIPLY',al,ls);al=M('MULTIPLY',al,min(1,.45+dens*.55));L(al,b.inputs['Alpha'])
    obj(bm,'mark',[m],bevel=0);return lim.outputs[0]
def actor(k,s,tilt):
    root=specimen(k,0,sats=False);dg=bpy.context.evaluated_depsgraph_get();dg.update()
    pts=[(o.matrix_basis@v.co) for o in root.children for v in list(o.data.vertices)[::(8 if o.name[0]=='g' else 2)]];R=max(p.length for p in pts);s=s/R;root.scale=(s,)*3
    E=Euler(tilt);root.rotation_euler=E;M=E.to_matrix();q=[M@(p*s) for p in pts];lo=min(q,key=lambda p:p.z);return root,-lo
def finger():
    root=link(bpy.data.objects.new('fg',None));bm=bmesh.new()
    for i in range(16):
        u=i/15;rad=.36+.05*math.sin(u*3)+.05*u;bmesh.ops.create_icosphere(bm,subdivisions=3,radius=rad,matrix=Matrix.Translation((.30+u*3.1,0,.02*math.sin(u*5)))@Matrix.Diagonal((1,1.08,.92 if u<.3 else 1,1)))
    me=bpy.data.meshes.new('f');bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new('f',me));o.parent=root
    a=o.modifiers.new('r','REMESH');a.mode='VOXEL';a.voxel_size=.03;b=o.modifiers.new('s','SMOOTH');b.iterations=12;b.factor=.6
    m,t,p=nmat('skin');p.inputs['Base Color'].default_value=(.66,.36,.25,1);p.inputs['Roughness'].default_value=.45;p.inputs['Subsurface Weight'].default_value=.35;p.inputs['Subsurface Radius'].default_value=(.3,.12,.07);p.inputs['Subsurface Scale'].default_value=.3
    N=t.nodes;L=t.links.new;tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexVoronoi');n.inputs['Scale'].default_value=38;L(tc.outputs['Object'],n.inputs['Vector']);w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=1.3;w.inputs['Distortion'].default_value=5;w.inputs['Detail'].default_value=3;L(tc.outputs['Object'],w.inputs['Vector']);ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.5;L(w.outputs[1],ad.inputs[0]);L(n.outputs[0],ad.inputs[2]);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.22;bu.inputs['Distance'].default_value=.03;L(ad.outputs[0],bu.inputs['Height']);L(bu.outputs[0],p.inputs['Normal']);me.materials.append(m)
    [setattr(q,'use_smooth',True) for q in me.polygons]
    # móng: mảnh trụ cong, nhô ra khỏi đầu ngón
    bm=bmesh.new();nu,nv=22,20;G=[]
    for i in range(nu+1):
        u=i/nu;x=-.22+u*.86;row=[]
        for j in range(nv+1):
            v=(j/nv-.5)*2;wd=.33*(1-.22*max(0,1-u*5)**2-.25*max(0,(u-.8)*5)**2);xx=x+.13*v*v*(1 if u<.5 else -1)*abs(1-2*u);row.append(bm.verts.new((xx,v*wd,.385-.17*v*v-.09*(1-u)**2+(.0))))
        G.append(row)
    for i in range(nu):
        for j in range(nv):bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    m2,t2,p2=nmat('nail');p2.inputs['Roughness'].default_value=.22;p2.inputs['Coat Weight'].default_value=.5;p2.inputs['Subsurface Weight'].default_value=.2
    N=t2.nodes;L=t2.links.new;tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sp.inputs[0]);r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=-.25;mr.inputs['From Max'].default_value=.65;L(sp.outputs[0],mr.inputs[0]);L(mr.outputs[0],r.inputs[0]);e[0].position=.24;e[0].color=(.86,.80,.70,1);e[1].position=.31;e[1].color=(.78,.45,.36,1);e.new(.86).color=(.80,.50,.41,1);e.new(.93).color=(.86,.66,.58,1);L(r.outputs[0],p2.inputs['Base Color'])
    n=obj(bm,'nail',[m2],bevel=0,smooth=True,parent=root);q=n.modifiers.new('t','SOLIDIFY');q.thickness=.035;q.offset=-1
    return root
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
k,test,out,n,rx,spp=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]);only=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else range(n)
sc=reset((rx,rx*3//4),spp);h=H[k];sc.cycles.max_bounces=8
upd=None;kindT=('fib','sheet')
SH=P[k].get('sheet')
if test in('vach','kinh'):
    studio(ground=-.12,g=(.30,.32,.325) if test=='vach' else (.018,.022,.026),cam=(0,-5.6,3.9),look=(0,.05,.28),lens=62)
    if test=='kinh':
        for o in bpy.context.scene.objects:
            if o.type=='LIGHT':o.visible_glossy=o.data.size<1.4
    if test=='vach':
        t=simple('sứ',(.86,.85,.82),.75);box((3.5,2.1,.12),Vector((0,0,-.06)),t)
        if k in('quartz','olivine','garnet','topaz','tourmaline','aquamarine','corundum'):lim=mark(-1.25,1.25,-.25,.003,.035,(.42,.40,.37),.5)
        else:lim=mark(-1.25,1.25,-.25,.003,.17,lin(VC[k]) if VC[k][0] not in'ef' else (.98,.98,.97),1 if VC[k][0] not in 'ef' else .8)
        if k not in('quartz','olivine','garnet','topaz','tourmaline','aquamarine','corundum') and VC[k][0] in 'ef':
            bpy.data.materials['sứ'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.022,.023,.025,1)
    else:
        g=simple('kính',(.93,.985,.965),.02,Transmission_Weight=1,IOR=1.5);box((3.5,2.1,.10),Vector((0,0,-.05)),g,.02)
        lim=mark(-1.25,1.25,-.25,.003,.05 if h>=6 else .03,(.95,.97,.97),.95 if h>=6 else .42 if h>=5.5 else 0)
    A,off=actor(k,.78 if not SH else .85,(.55,.62,.3) if not SH else (.2,1.05,.35))
    def upd(f):
        t=f/(n-1);a=ease(t/.12);p=ease((t-.12)/.66);l=ease((t-.8)/.2);x=-1.25+2.5*p;y=-.25+.05*math.sin(x*2.1);A.location=off+Vector((x+.25*l,y+.25*l*1.2,(1-a)*.5+l*.75));lim.default_value=p if test=='vach' or h>=5.5 else 0
elif test=='tay':
    studio(ground=-1.45,cam=(0,-5.6,3.6),look=(0,0,-.12),lens=60);slab(k);d=1 if h<2.4 else .3 if h<=2.7 else 0
    c=P[k]['c'][-1];lim=mark(-.95,.75,-.2,.03,.13 if d==1 else .05,tuple(v*.42 for v in c) if min(c)>.55 or k in('galena','halite') else tuple(min(1,.45+.55*v) for v in c),(1 if d==1 else .6) if d else 0)
    F=finger();F.rotation_euler=Euler((0,-.62,.42));M=F.rotation_euler.to_matrix();tip=M@Vector((-.22,0,.28));cr=[]
    m=mat(k,True);R=random.Random(2)
    if d==1:
        for i in range(26):
            bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=R.uniform(.012,.036));dents(bm,.01,30,i);o=obj(bm,'cr',[bpy.data.materials['mark'] if False else m],bevel=0);u=R.uniform(.15,1);o['u']=u;o['p']=(-.95+1.7*u+R.uniform(-.06,.06),-.2+R.choice((-1,1))*R.uniform(.05,.17));cr.append(o)
    def upd(f):
        t=f/(n-1);a=ease(t/.15);p=ease((t-.15)/.6);l=ease((t-.8)/.2);x=-.95+1.7*p;F.location=Vector((x+l*.5,-.2+.05*math.sin(x*2.1)+l*.3,.04+(1-a)*.5+l*.55))-tip;lim.default_value=p if d else 0
        for o in cr:o.location=(o['p'][0],o['p'][1],.03 if o['u']<p else -3)
elif test=='hcl':
    studio(ground=-1.45,cam=(0,-5.2,3.0),look=(0,0,.12),lens=60);slab(k);gl=simple('ống',(.97,.99,1),.02,Transmission_Weight=1,IOR=1.45);wa=simple('nước',(.96,.985,1),.0,Transmission_Weight=1,IOR=1.33);rb=simple('cao su',(.30,.03,.02),.45)
    D=link(bpy.data.objects.new('D',None))
    def lathe(pr,m,nm):
        bm=bmesh.new();S=40;V=[[bm.verts.new((r_*math.cos(2*math.pi*j/S),r_*math.sin(2*math.pi*j/S),z)) for j in range(S)] for r_,z in pr]
        for a,b in zip(V,V[1:]):
            for j in range(S):bm.faces.new((a[j],a[(j+1)%S],b[(j+1)%S],b[j]))
        return obj(bm,nm,[m],bevel=0,smooth=True,parent=D)
    lathe([(.035,0),(.055,0),(.075,.35),(.15,.6),(.15,1.7),(.13,1.7),(.13,.62),(.05,.36),(.035,0)],gl,'ống');lathe([(.001,.16),(.045,.16),(.048,.36),(.125,.63),(.125,1.0),(.001,1.0)],wa,'n');lathe([(.17,1.6),(.17,1.75),(.22,1.85),(.27,2.1),(.24,2.4),(.12,2.55),(.001,2.58)],rb,'b')
    D.rotation_euler=(0,.18,0);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=.1);dr=obj(bm,'d',[wa],bevel=0,smooth=True)
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1);
    for v in bm.verts:
        a=math.atan2(v.co.y,v.co.x);q=1+.16*noise.noise(Vector((math.cos(a)*1.3,math.sin(a)*1.3,2)));v.co.x*=q;v.co.y*=q
    pu=obj(bm,'p',[wa],bevel=0,smooth=True);fm=simple('bọt',(.98,.99,.99),.06,Transmission_Weight=.45,IOR=1.2,Coat_Weight=1);nb={'calcite':420,'aragonite':420,'dolomite':16}.get(k,0);R=random.Random(4);B=[]
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bme=bpy.data.meshes.new('b');bm.to_mesh(bme);bm.free();bme.materials.append(fm);[setattr(q,'use_smooth',True) for q in bme.polygons]
    for i in range(nb):
        o=link(bpy.data.objects.new('gb',bme));a=R.uniform(0,6.28);rr=.62*math.sqrt(R.random());B.append((o,a,rr,R.uniform(.02,.075) if nb>50 else R.uniform(.012,.03),R.random(),R.random()))
    def upd(f):
        t=f/(n-1);D.location=(.0,0,1.0+.3*ease((t-.6)/.4));z0=.98;tf=(t-.12)/.2
        if t<.12:dr.location=(0,0,z0-.02);dr.scale=(.4+5*t,)*3
        elif tf<1:dr.location=(0,0,z0-(z0-.05)*tf*tf);dr.scale=(.95,.95,1.15)
        else:dr.location=(0,0,-5)
        g=ease((t-.3)/.18);s=.001+.62*g;pu.scale=(s,s*.85,.001+.075*g);pu.location=(0,0,.0)
        fz=ease((t-.36)/.25)*(1-.25*ease((t-.85)/.15))
        for o,a,r_,s_,b,ph in B:
            life=(t*3.2+ph)%1;on=b<fz;lift=(.0+.16*fz*(1-(r_/.62)**2)*b*(1 if nb>50 else .1));q=s_*(.35+.65*math.sin(math.pi*min(1,life*1.2+.1)))
            o.scale=(q,)*3;o.location=(r_*math.cos(a)*(.98),r_*math.sin(a)*.85,.05+lift+q*.4) if on and q>0 else (0,0,-5)
elif test=='nam':
    studio(ground=-1.0,cam=(0,-6.4,2.5),look=(0,0,.22),lens=58);A,off=actor(k,.62 if k!='magnetite' else .74,(0,0,0));red=simple('đỏ',(.55,.02,.02),.3,Coat_Weight=.5);st=simple('thép',(.62,.63,.65),.28,Metallic=1);G=link(bpy.data.objects.new('G',None))
    def tube(path,m):
        bm=bmesh.new();V=[]
        for (x,z),(nx_,nz) in path:V.append([bm.verts.new((x+a*nx_,b,z+a*nz)) for a,b in((-.17,-.2),(.17,-.2),(.17,.2),(-.17,.2))])
        for p,q in zip(V,V[1:]):
            for j in range(4):bm.faces.new((p[j],p[(j+1)%4],q[(j+1)%4],q[j]))
        bm.faces.new(V[0][::-1]);bm.faces.new(V[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return obj(bm,'mg',[m],bevel=.03,parent=G)
    R=.46;arc=[((R*math.cos(a),.75+R*math.sin(a)),(math.cos(a),math.sin(a))) for a in np.linspace(0,math.pi,28)];tube([((R,.28),(1,0))]+arc+[((-R,.28),(-1,0))],red);tube([((R,0),(1,0)),((R,.28),(1,0))],st);tube([((-R,0),(1,0)),((-R,.28),(1,0))],st)
    dg=bpy.context.evaluated_depsgraph_get();dg.update();top=max((o.matrix_world@v.co).z for o in A.children for v in list(o.data.vertices)[::(8 if o.name[0]=='g' else 2)]);base=Vector((0,0,-1.0+off.z));topz=base.z+top;mg=k=='magnetite'
    def upd(f):
        t=f/(n-1);d=ease(t/.45);l=ease((t-.68)/.32);gap=.42 if mg else .06;gz=topz+gap+(1-d)*1.1+l*.75;G.location=(0,0,gz);G.rotation_euler=(0,.06*math.sin(t*9)*(1-d),0);j=ease((t-.47)/.09)**2 if mg else 0;A.location=base+Vector((0,0,j*(gz-topz+.27)));A.rotation_euler=(0,.12*math.sin(t*20)*j*(1-l)*.4,0)
import time
for f in only:
    upd(f);sc.render.filepath=f'{out}/{k}_{test}_{f:02d}'+EXT;t=time.time();bpy.ops.render.render(write_still=True);print('T',k,test,f,round(time.time()-t,1),flush=True)

"""Models a generic sports watch and renders docs/hero.jpg. Run it through `make hero`."""
import bpy, math, sys
from mathutils import Vector, Matrix
face,out,w,h,samples=sys.argv[sys.argv.index('--')+1:]; w,h,samples=int(w),int(h),int(samples)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
root=bpy.data.objects.new('watch',None); sc.collection.objects.link(root)
def mat(name,col,metal=0,rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,b
def mesh(name,v,f,m,parent=root,smooth=True,bevel=0):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.validate(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(m)
    if smooth: me.shade_smooth()
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=5; b.harden_normals=True
    o.parent=parent; return o
def lathe(name,prof,m,seg=256):
    v=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for r,z in prof for i in range(seg)]; n=len(prof)
    f=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(n-1) for i in range(seg)]
    return mesh(name,v,f,m)
def soften(prof,r=.03,k=5):
    """Rounds the corners of a profile."""
    P=[Vector(p) for p in prof]; o=[tuple(P[0])]
    for a,b,c in zip(P,P[1:],P[2:]):
        d=min(r,(a-b).length/2.1,(c-b).length/2.1); s=b+(a-b).normalized()*d; e=b+(c-b).normalized()*d
        o+=[tuple((1-t)**2*s+2*t*(1-t)*b+t*t*e) for t in [i/k for i in range(k+1)]]
    return o+[tuple(P[-1])]
case,_=mat('case',(.035,.036,.04),.0,.42)
metal,mb=mat('metal',(.20,.197,.195),1,.36); mb.inputs['Anisotropic'].default_value=.55
dark,_=mat('dark',(.05,.05,.055),1,.35)
strap,_=mat('strap',(.010,.010,.012),0,.5,Specular_IOR_Level=.35)
black,_=mat('black',(.002,.002,.002),0,.12,Specular_IOR_Level=.1)
red,_=mat('red',(.85,.055,.025),0,.35)
nt=metal.node_tree; tan=nt.nodes.new('ShaderNodeTangent'); tan.direction_type='RADIAL'; tan.axis='Z'; nt.links.new(tan.outputs[0],mb.inputs['Tangent'])
lathe('body',soften([(0,-.12),(1.75,-.12),(2.15,.1),(2.3,.3),(2.3,.86),(2.22,.95),(1.6,.95)]),case)
lathe('bezel',soften([(2.1,.9),(2.32,.93),(2.36,1.02),(2.36,1.12),(2.27,1.245),(2.235,1.265),(2.225,1.235),(2.20,1.235),(2.19,1.285),(1.94,1.36),(1.87,1.31),(1.86,1.15)],.018),metal)
for i in range(12):
    a=math.radians(90-30*i); c_,s_=math.cos(a),math.sin(a); hw=.022 if i else .04; q=[]
    for rr,zz in ((2.00,1.3455),(2.14,1.3035)):
        for side in (-1,1): q.append((rr*c_-side*hw*s_,rr*s_+side*hw*c_,zz+.003))
    mesh('mark',q,[(0,1,3,2)],black if i else red,smooth=False)
lathe('flange',[(1.87,1.26),(1.66,1.235),(1.6,1.235)],black)
# screen
seg=256; R=1.67
me=mesh('screen',[(R*math.cos(2*math.pi*i/seg),R*math.sin(2*math.pi*i/seg),1.24) for i in range(seg)],[tuple(range(seg))],black).data
uv=me.uv_layers.new(); 
for l in me.loops:
    c=me.vertices[l.vertex_index].co; uv.data[l.index].uv=(.5+c.x/R*.5*204/208,.5+c.y/R*.5*204/208)
sm,sb=mat('screen',(.001,.001,.001),0,.05,Specular_IOR_Level=.07); t=sm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(face); t.interpolation='Cubic'
sm.node_tree.links.new(t.outputs['Color'],sb.inputs['Emission Color']); sb.inputs['Emission Strength'].default_value=1.0; me.materials[0]=sm
def box(name,x0,x1,y0,y1,z0,z1,m,bevel,taper=0):
    v=[(x*(1-taper*(y==y1)),y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
    return mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bevel=bevel)
def cyl(name,r,x0,x1,m,ang,z,bev=.03):
    n=64; pr=[(0,x0),(r,x0),(r,x1-bev),(r-bev*.3,x1-bev*.3),(r-bev,x1),(0,x1)]
    o=lathe(name,pr,m,n); o.matrix_local=Matrix.Rotation(math.radians(ang),4,'Z')@Matrix.Translation((0,0,z))@Matrix.Rotation(math.pi/2,4,'Y'); return o
for a in (150,180,210,30,-30):
    cyl('guard',.30,1.9,2.40,case,a,.52); cyl('btn',.215,2.2,2.58,red if a==30 else metal,a,.52)
for s in (1,-1):
    for x in (-1,1):
        x0,x1=sorted((x*1.17,x*1.60)); Y=((1.2,.10,.90),(2.15,.06,.86),(2.62,-.02,.46))
        o=mesh('lug',[(X,y,z) for X in (x0,x1) for y,a,b in Y for z in (a,b)],[(0,1,3,2),(2,3,5,4),(6,8,9,7),(8,10,11,9),(0,6,7,1),(4,5,11,10),(1,7,9,3),(3,9,11,5),(0,2,8,6),(2,4,10,8)],case,bevel=.085); o.rotation_euler.z=0 if s==1 else math.pi
        c=lathe('screw',[(0,.0),(.13,.0),(.13,.03),(.11,.045),(.075,.045),(.07,.0),(0,.0)],metal,48); c.location=(x*1.385,s*2.39,.655); c.rotation_euler.x=-s*math.atan2(.40,.47)
    # strap: rounded section swept along two Bezier curves
    bz=[((1.9,.50),(2.9,.60),(3.75,-.3),(3.55,-1.7)),((3.55,-1.7),(3.35,-3.1),(1.8,-3.9),(0,-3.9))]
    pts=[]
    for b in bz:
        A=[Vector(q) for q in b]
        for i in range(0 if not pts else 1,91):
            u=i/90; pts.append((1-u)**3*A[0]+3*u*(1-u)**2*A[1]+3*u*u*(1-u)*A[2]+u**3*A[3])
    L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+(b-a).length)
    ns=48; v=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); nrm=Vector((-d.y,d.x)); 
        if nrm.dot(p-Vector((0,-1.6)))<0: nrm=-nrm
        hw=1.15-.06*min(1,max(0,(L[i]-.7)/3)); g=L[i]
        th=.20-.04*min(1,g/4)
        for k in range(ns):
            a=2*math.pi*k/ns; ca,sa=math.cos(a),math.sin(a); e=.32
            X=hw*math.copysign(abs(ca)**e,ca); T=th*math.copysign(abs(sa)**e,sa)
            # lengthwise grooves on the outer side
            if sa>0: T-=.035*max(0,min(1,(g-1.1)/.25))*(1 if .42<abs(X)<.56 else 0)
            q=p+nrm*T; v.append((X,s*q.x,q.y))
    n=len(pts); f=[(j*ns+k,j*ns+(k+1)%ns,(j+1)*ns+(k+1)%ns,(j+1)*ns+k) for j in range(n-1) for k in range(ns)]; f.append(tuple(range(ns))); 
    mesh('strap',v,f,strap)
for o in list(sc.collection.objects):
    if o.type=='MESH':
        import bmesh
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
        if o.name.startswith(('body','bezel','btn','guard','screw')): o.data.set_sharp_from_angle(angle=math.radians(35))
# pose: standing on the strap loop, face towards the camera
root.matrix_world=Matrix.Rotation(math.radians(-24),4,'Z')@Matrix.Rotation(math.radians(66),4,'X'); bpy.context.view_layer.update()
low=min((o.matrix_world@v.co).z for o in sc.collection.objects if o.type=='MESH' for v in o.data.vertices)
root.location.z-=low; bpy.context.view_layer.update()
ctr=root.matrix_world@Vector((0,0,.4))
# seamless backdrop
bg,_=mat('bg',(.36,.34,.42),0,.7)
pr=[(-30,0),(7,0)]+[(7+6*math.sin(a),6-6*math.cos(a)) for a in [i*math.pi/2/24 for i in range(1,25)]]+[(13,40)]
v=[(x,y,z) for y,z in pr for x in (-60,60)]; mesh('bg',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],bg,parent=None)
def area(loc,tgt,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.shape='RECTANGLE'; l.size=size; l.size_y=sy or size
    o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-9,-3,12),ctr,7,1300,(1,.97,.93)); area((11,0,6),ctr,3,900,(.84,.87,1),9); area((2,10,12),ctr,7,900); area((-11,-1,4),ctr,1.5,420,(1,.93,.9),7)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.10,.10,.12,1)
cam=bpy.data.cameras.new('c'); cam.lens=85; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=ctr+Vector((0,-33.5,8.4)); aim=ctr+Vector((.35,0,-.12)); co.rotation_euler=(aim-co.location).to_track_quat('-Z','Y').to_euler()
cam.dof.use_dof=True; cam.dof.focus_distance=(ctr-co.location).length-.6; cam.dof.aperture_fstop=.12
sc.render.engine='CYCLES'
pf=bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX','CUDA'):
    try:
        pf.compute_device_type=kind; pf.get_devices()
        for d in pf.devices: d.use=d.type==kind
        if any(d.use for d in pf.devices): sc.cycles.device='GPU'; print('GPU',kind); break
    except Exception as e: print(kind,e)
sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.render.resolution_x=w; sc.render.resolution_y=h
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)

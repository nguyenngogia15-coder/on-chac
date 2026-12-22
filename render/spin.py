import sys;sys.path.insert(0,'.')
from lib import *
EXT='.webp' if os.environ.get('WEBP') else '.png'
k,ex,out,n,res,spp=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]);only=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else range(n)
s=reset((res,res),spp);studio();root=specimen(k,ex);lay(k,root)
TI={'calcite':0,'gypsum':0}
sc,z0,z1=fit(root);root.scale=(sc,)*3;root.location=(0,0,-1.4-z0*sc+(0 if z1-z0>1.2*0 else 0));H=(z1-z0)*sc
c=s.camera;look=Vector((0,0,-1.4+H*.48));c.rotation_euler=(look-c.location).to_track_quat('-Z','Y').to_euler()
import time
for i in only:
    root.rotation_euler=(0,0,2*math.pi*i/n+.35);s.render.filepath=f'{out}/{k}_{ex}_{i:02d}'+EXT;t=time.time();bpy.ops.render.render(write_still=True);print('T',k,ex,i,round(time.time()-t,1),flush=True)

# Chay: blender -b -P run_all.py -- <thu_muc_ra> <thu|that>
import sys,os,runpy,time,glob,traceback
here=os.path.dirname(os.path.abspath(__file__));os.chdir(here);sys.path.insert(0,here)
a=sys.argv[sys.argv.index('--')+1:];out=a[0];pv=a[1]=='thu';os.makedirs(out,exist_ok=True)
os.environ.setdefault('DEV','OPTIX');os.environ['WEBP']='1'
MAIN='quartz orthoclase plagioclase olivine pyroxene hornblende biotite muscovite calcite dolomite'.split()
REST='gypsum halite fluorite apatite talc kaolinite garnet pyrite chalcopyrite galena sphalerite magnetite hematite goethite'.split()
J=[]
for g in(MAIN,REST):
    for k in g:J+=[(k,'0'),(k,'1')]
    for k in g:J+=[(k,t) for t in('tay','kinh','vach','hcl','nam')]
t0=time.time()
for i,(k,m) in enumerate(J):
    sp=m in'01';n=36 if sp else 16
    fr=[4] if pv and sp else [9 if m!='nam' else 10] if pv else range(n);todo=[f for f in fr if not os.path.exists(f'{out}/{k}_{m}_{f:02d}.webp')]
    if not todo:continue
    sys.argv=['x',k,m,out,str(n),'560' if not pv else '360','72' if sp else '56',','.join(map(str,todo))]
    try:runpy.run_path('spin.py' if sp else 'act.py',run_name='__main__')
    except Exception:traceback.print_exc();print('LOI',k,m,flush=True)
    print(f'XONG {i+1}/{len(J)} {k} {m} {time.time()-t0:.0f}s',flush=True)
print('HET',flush=True)

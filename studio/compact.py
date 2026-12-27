"""Pack light, geometry and material groups for the self-contained WebGL viewer."""
import numpy as np, json, gzip
from pathlib import Path
C=Path("cache")
a=np.load(C/'irradiance.npz')
m=json.load(open(C/'materials.json'))
pos=a['v'];N=len(pos);col=a['colors'];edge=a['edges'];idx=a['idx'];tris=a['tris'];mi=a['mat_idx'];nrm=a['nrm'];uv=a['uv']
assert all(np.isfinite(k).all() for k in [pos,uv,nrm])
print("Initial",len(pos),len(tris),np.isfinite(col).mean(),flush=True)
# Replace invalid samples on hidden/intersecting faces using the one-ring neighbours.
bad=~np.isfinite(col).all(1)
col=np.nan_to_num(col,nan=0.,posinf=0.,neginf=0.).clip(0,12)
i,j=edge.T
degree=np.maximum(np.bincount(i,minlength=N)+np.bincount(j,minlength=N),1)
def blur(c):
    return np.column_stack([(np.bincount(i,w[j],minlength=N)+np.bincount(j,w[i],minlength=N))/degree for w in c.T]).astype('f')
col[bad]=blur(col)[bad]
# Preserve hard sunlight silhouettes, soften only the high-frequency sampling residual.
for k in range(5):
    avg=blur(col)
    if k==0:col=np.minimum(col,avg*2.3+.16)
    weight=np.clip(1-abs(col[:,1]-avg[:,1])/(avg[:,1]+.16),.32,.91)[:,None]
    col+=weight*.76*(avg-col)
# Smooth low-frequency light within painted and ceramic panels, preserving creases.
flat=np.zeros(N,bool)
for k,mat in enumerate(m):
    if mat['kind'] in ['wall','ceramic'] or mat['name'] in ['白色平光漆','冰箱不鏽鋼','原木床架','亞麻灰貓抓布']:
        flat[idx[tris[mi==k]]]=True
ii,jj=i[flat[i]&flat[j]],j[flat[i]&flat[j]]
i,j=ii,jj
degree=np.maximum(np.bincount(i,minlength=N)+np.bincount(j,minlength=N),1)
for it in range(12):
    avg=blur(col)
    w=np.clip(.89-abs(avg[:,1]-col[:,1])*1.8,.12,.89)
    col[flat]+=(avg[flat]-col[flat])*w[flat,None]
# Reject duplicate rear shell surfaces and concealed backfaces under tiles.
centroid=pos[idx[tris]].mean(axis=1)
normal=nrm[tris[:,0]]
x,y,z=centroid.T
keep=np.ones(len(tris),bool)
for k,mat in enumerate(m):
    if mat['kind']=='tile':keep[(mi==k)&(y<-.0009)]=False
    if mat['name']=='淺灰填縫':keep[(mi==k)&(y<-.006)]=False
    if mat['kind'] in ('wall','ceramic') or mat['name']=='白色平光漆':
        keep[(mi==k)&((y>2.655)|(abs(x)>2.131)|(z>3.52)|(z< -2.841))]=False
    if mat['name']=='陰面木料':keep[(mi==k)&(y<.012)]=False
# Merge loop splits that share position, normal and local UV.
groups=[];blocks=[];total=0;nf=0
def pack(a,delta=True):
    # Byte planes and deltas favour long strips of subdivided surface.
    if delta:
        a=a.copy();a[1:]-=a[:-1]
    return np.ascontiguousarray(a).view(np.uint8).reshape(len(a),-1).T.tobytes()
# Do not lower doorway precision if a distant vehicle uses the same paint.
# Each shared material is split at the empty space beyond the balcony.
regions=(keep&(z>=-5.0),keep&(z< -5.0))
for k,mat,region in ((k,mat,r) for k,mat in enumerate(m) for r in regions):
    sel=(mi==k)&region
    if not np.any(sel):continue
    loops=tris[sel].ravel()
    ids=idx[loops]
    xyz=pos[ids]
    normal=np.rint(nrm[loops]*127).astype('i1')
    use_texture=mat['kind'] in ('mochi','fabric','pique','twill','plaid','oak','tile','shelf','walnut')
    tex=np.rint(uv[loops]*4096).clip(-32768,32767).astype('<i2') if use_texture else np.zeros((len(ids),2),'<i2')
    packed=np.column_stack([ids.view('u1').reshape(-1,4),normal.view('u1'),tex.view('u1').reshape(-1,4)]).astype('u1')
    _,first,rev=np.unique(packed.view('V11').ravel(),return_index=True,return_inverse=True)
    # Keep geometric order so the index deltas gzip efficiently.
    order=np.argsort(first);first=first[order];rev=np.argsort(order)[rev].astype('<u4')
    color=np.clip(col[ids[first]],0,11.99)
    p=xyz[first]
    if mat['kind']=='walnut' and mat['name']=='胡桃木':
        tex[:,0]=np.rint((.5+(xyz[:,0]-.95)*2)*4096).astype('<i2')
        tex[:,1]=np.rint((.5+(xyz[:,2]+1.55)*2)*4096).astype('<i2')
        # Duplicated poles in the turned rim produce discontinuous samples at the centre.
        zone=p[:,1]>.497
        color[zone]=[.85,.704,.558]+(.95-p[zone,0,None])*[.7,.6,.4]
    if mat['kind']=='wall':
        seam=(np.abs(p[:,0])>2.08)&(p[:,2]<-2.56)
        color[seam]=[.278,.229,.178]
    if mat['name']=='霧灰精梳棉':
        # Joined mattress side UV patches should not cause bright seams along the contact edge.
        edge=(p[:,0]>.13)&(p[:,0]<2.05)&(p[:,2]<-.700)&(p[:,1]<.559)
        color[edge]=np.minimum(color[edge],np.array([.68,.553,.42])+.4*(1.7-p[edge,0,None]))
    if mat['name']=='陽極鋁框' and region is regions[0]:
        color=np.clip(color,.043,1.4)
    if mat['name']=='雲灰釉面磚':color=np.minimum(color,1.9)
    rgbe=np.rint(np.log2(1+color*8)*38).clip(0,255).astype('u1')
    # Give distant buildings their own scale. Preserve sub-mm precision inside.
    precision=min(8000,int(32766/max(.01,np.max(np.abs(p)))))
    assert precision>=370
    packedPos=np.rint(p*precision).astype('<i2')
    assert np.max(np.abs(packedPos.astype('f')/precision-p))<.51/precision
    blocks.extend([pack(packedPos),pack(normal[first]),pack(tex[first]),pack(rgbe),pack(rev)])
    groups.append(dict(**mat,precision=precision,n=len(first),count=len(loops)))
    total+=len(first);nf+=len(loops)//3
data=b''.join(blocks)
(C/'scene.gz').write_bytes(gzip.compress(data,compresslevel=7,mtime=0))
(C/'groups.json').write_text(json.dumps(groups,ensure_ascii=False))
print('Exported',total,'vertices,',nf,'triangles, MB',len(data)*1e-6,'packed',(C/'scene.gz').stat().st_size/1e6,flush=True)

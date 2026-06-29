import trimesh, numpy as np
from trimesh.intersections import slice_mesh_plane

SECT = 256
R, T, SEAM, APEX, APEXR, DOMED = 40.0, 3.0, 48.0, 72.0, 13.5, 34.0
SOCK_D, SOCK_H, CLR, LIP_Z0 = 5.0, 20.0, 0.2, 42.0

def r_out(z):
    z = np.asarray(z, float)
    return np.where(z <= R,
                    np.sqrt(np.clip(R**2-(z-R)**2,0,None)),
                    R*np.sqrt(np.clip(1-((z-R)/DOMED)**2,0,None)))

def lathe(p): return trimesh.creation.revolve(np.asarray(p,float), sections=SECT)

zb=np.linspace(0,R,80); zd=np.linspace(R,APEX,80)
outer=[(0.0,0.0)]+[(float(r_out(z)),float(z)) for z in zb[1:]]+[(float(r_out(z)),float(z)) for z in zd[1:]]
outer+=[(0.0,APEX),(0.0,0.0)]
outer_mesh=lathe(outer)

ri=R-T
def r_in(z):
    z=np.asarray(z,float)
    return np.where(z<=R, np.sqrt(np.clip(ri**2-(z-R)**2,0,None)), np.clip(r_out(z)-T,0,None))
zb2=np.linspace(T,R,80); zd2=np.linspace(R,APEX-T,80)
inner=[(0.0,T)]+[(float(r_in(z)),float(z)) for z in zb2[1:]]+[(float(r_in(z)),float(z)) for z in zd2[1:]]
inner+=[(0.0,APEX-T),(0.0,T)]
inner_mesh=lathe(inner)

shell=outer_mesh.difference(inner_mesh, engine='manifold')
print('shell watertight:', shell.is_watertight,'vol_cm3:',round(shell.volume/1000,2))
rOseam=float(r_out(SEAM)); rIseam=rOseam-T
print('r_out@seam',round(rOseam,2),'r_in@seam',round(rIseam,2))

base=slice_mesh_plane(shell, plane_normal=[0,0,-1], plane_origin=[0,0,SEAM], cap=True)
step=(T-CLR)/2.0
rBaseOut=rIseam+step
rSkirtIn=rBaseOut+CLR
rab=lathe([(rBaseOut,LIP_Z0),(rOseam+3,LIP_Z0),(rOseam+3,SEAM+0.1),(rBaseOut,SEAM+0.1),(rBaseOut,LIP_Z0)])
base=base.difference(rab, engine='manifold')

cap=slice_mesh_plane(shell, plane_normal=[0,0,1], plane_origin=[0,0,SEAM], cap=True)
skirt=lathe([(rSkirtIn,LIP_Z0),(rOseam,LIP_Z0),(rOseam,SEAM),(rSkirtIn,SEAM),(rSkirtIn,LIP_Z0)])
cap=cap.union(skirt, engine='manifold')
sock=trimesh.creation.cylinder(radius=SOCK_D/2.0, height=SOCK_H+2, sections=64)
sock.apply_translation([0,0,APEX-SOCK_H/2.0+1])
cap=cap.difference(sock, engine='manifold')

print('base watertight:', base.is_watertight,' cap watertight:', cap.is_watertight)
base.export('roly_base.stl'); cap.export('roly_cap.stl')
trimesh.util.concatenate([base,cap]).export('roly_assembled.stl')

import json
json.dump(dict(base_vol=base.volume, cap_vol=cap.volume,
               base_com=base.center_mass.tolist(), cap_com=cap.center_mass.tolist(),
               shell_vol=shell.volume, rOseam=rOseam, rIseam=rIseam,
               capZ=base.bounds[:,2].tolist(), capTop=float(cap.bounds[1,2])),
          open('mesh_info.json','w'))
print('base z-bounds', np.round(base.bounds[:,2],2),'cap z-bounds', np.round(cap.bounds[:,2],2))
print('max diameter', round(2*float(max(r_out(np.linspace(0,APEX,300)))),2),'mm')

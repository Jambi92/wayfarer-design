import json
import ctypes
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection,Line3DCollection

kernel=ctypes.windll.kernel32
kernel.GetCurrentProcess.restype=ctypes.c_void_p
kernel.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
kernel.SetPriorityClass(kernel.GetCurrentProcess(),0x4000)
root=Path('refined_crease_preview')
meta=json.loads((root/'geometry_provenance.json').read_text())
figure=plt.figure(figsize=(12,10),layout='constrained')
for row,view in enumerate(meta['views']):
    data=dict(np.load(view['file'])); q=data['quads']; e=data['edges']
    triangles=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
    for col,label in enumerate(('before','after')):
        points=data[label]; faces=points[triangles]
        normal=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0]);normal/=np.linalg.norm(normal,axis=1,keepdims=True)+1e-15
        light=np.array([.5,1.,.8]);light/=np.linalg.norm(light)
        brightness=.35+.5*np.clip(normal@light,0,1)
        color=np.c_[brightness,brightness,brightness,np.ones(len(brightness))]
        axis=figure.add_subplot(2,2,2*row+col+1,projection='3d',proj_type='ortho',computed_zorder=False)
        axis.add_collection3d(Poly3DCollection(faces,facecolors=color,edgecolors='none',zsort='average',zorder=1))
        axis.add_collection3d(Line3DCollection(points[e],colors='#d62828',linewidths=1.6,zorder=3))
        centre=data['centre'].copy();extent=data['extent'].copy()
        axis.set(xlim=(centre[0]-extent[0],centre[0]+extent[0]),ylim=(centre[1]-extent[1],centre[1]+extent[1]),zlim=(centre[2]-extent[2],centre[2]+extent[2]))
        axis.set_box_aspect(extent.copy());axis.view_init(elev=18,azim=58)
        axis.set_xlabel('x (cm)',fontsize=8);axis.set_ylabel('y (cm)',fontsize=8);axis.set_zlabel('z (cm)',fontsize=8)
        axis.tick_params(labelsize=7,pad=1)
        title='Original v002 bake' if col==0 else 'Refined broad-key bake — review pending'
        detail='same edge locations' if col==0 else 'flagged candidate edges'
        axis.set_title(title+'\nHip %.1f°; %d %s'%(view['full_hip_degrees'],view['flagged_edges'],detail),fontsize=10)
figure.suptitle('END_MUFAHI: paired geometry at the flagged crease locations\nFlat-shaded crop; red overlays mark edge locations, including hidden surfaces.',fontsize=12)
figure.savefig(root/'hip_crease_comparison.png',dpi=160)
(root/'render_versions.json').write_text(json.dumps(dict(matplotlib=matplotlib.__version__,numpy=np.__version__),indent=2))
print(root/'hip_crease_comparison.png',flush=True)

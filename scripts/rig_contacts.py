"""Blender. Discrete self-intersection check for unmodified rigid triangle meshes."""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

class Contacts:
    def __init__(self, objects):
        self.objects=list(objects)
        self.meshes=[]
        for o in self.objects:
            if o.type!='MESH' or o.modifiers or o.data.shape_keys:
                raise ValueError('Expected rigid mesh without modifiers or shape keys: '+o.name)
            mesh=o.data
            mesh.calc_loop_triangles()
            v=np.empty(len(mesh.vertices)*3,np.float32)
            t=np.empty(len(mesh.loop_triangles)*3,np.int32)
            mesh.vertices.foreach_get('co',v)
            mesh.loop_triangles.foreach_get('vertices',t)
            self.meshes.append((v.reshape(-1,3),t.reshape(-1,3).tolist()))
        self.lo=np.array([v.min(0) for v,t in self.meshes])
        self.hi=np.array([v.max(0) for v,t in self.meshes])

    def sample(self):
        """Return counts by object name pair. Compare with a reviewed baseline separately."""
        bpy.context.view_layer.update()
        mats=np.array([np.array(o.matrix_world) for o in self.objects])
        r=mats[:,:3,:3]
        t=mats[:,:3,3]
        centers=(r@((self.lo+self.hi)*.5)[:,:,None])[:,:,0]+t
        radii=(abs(r)@((self.hi-self.lo)*.5)[:,:,None])[:,:,0]
        pairs=np.argwhere(np.triu(np.all(abs(centers[:,None]-centers)<=radii[:,None]+radii,axis=2),1))
        cache={}
        def tree(i):
            if i not in cache:
                v,faces=self.meshes[i]
                cache[i]=BVHTree.FromPolygons((v@r[i].T+t[i]).tolist(),faces,all_triangles=True)
            return cache[i]
        hits={}
        for i,j in pairs:
            a,b=self.objects[i],self.objects[j]
            if a.parent and a.parent==b.parent and a.parent_type==b.parent_type=='BONE' and a.parent_bone==b.parent_bone:continue
            n=len(tree(i).overlap(tree(j)))
            if n:hits[tuple(sorted([a.name,b.name]))]=n
        return hits

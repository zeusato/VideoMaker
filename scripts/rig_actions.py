"""Rigid Blender rigs, poses and actions. All world-space inputs in armature space."""
import bpy, math
from mathutils import Matrix, Vector, Quaternion
from motion_ik import two_bone

def capture(rig):
    """Portable template. Mesh objects must be in their bind pose before binding."""
    bones={}
    for b in rig.data.bones:
        p=rig.pose.bones[b.name]
        item=dict(parent=b.parent.name if b.parent else None,head=list(b.head_local),
                  tail=list(b.tail_local),roll_z=list(b.matrix_local.to_3x3().col[2]),
                  locks=list(p.lock_rotation),location_locks=list(p.lock_location),mode=p.rotation_mode)
        for c in p.constraints:
            if c.type=='LIMIT_ROTATION' and c.owner_space=='LOCAL':
                item['limits']=[[getattr(c,'min_'+k),getattr(c,'max_'+k)] if getattr(c,'use_limit_'+k) else None for k in 'xyz']
        bones[b.name]=item
    return dict(bones=bones,parts={o.name:o.parent_bone for o in rig.children if o.parent_type=='BONE'})

def bind(template,name):
    """Create a new rigid rig from an ordered landmark map. Preserve world transforms."""
    bones=template['bones']
    parts=template['parts']
    if not bones or not parts or name in bpy.data.objects: raise ValueError(name)
    seen=set()
    for key,b in bones.items():
        if b['parent'] and b['parent'] not in seen: raise ValueError(key+' parent')
        if (Vector(b['head'])-Vector(b['tail'])).length<1e-5: raise ValueError(key+' length')
        seen.add(key)
    for obj,key in parts.items():
        o=bpy.context.scene.objects.get(obj)
        if key not in seen or not o or o.type!='MESH' or o.parent or o.modifiers or o.data.shape_keys:
            raise ValueError('Expected an unparented rigid mesh: '+obj)
    data=bpy.data.armatures.new(name)
    rig=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        for key,b in bones.items():
            e=data.edit_bones.new(key)
            e.head=b['head']
            e.tail=b['tail']
            e.align_roll(Vector(b['roll_z']))
            if b['parent']: e.parent=data.edit_bones[b['parent']]
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
    for key,b in bones.items():
        p=rig.pose.bones[key]
        p.rotation_mode=b.get('mode','QUATERNION')
        p.lock_scale=(True,)*3
        p.lock_location=b.get('location_locks',(bool(b['parent']),)*3)
        p.lock_rotation=b.get('locks',[False]*3)
        if all(p.lock_rotation): p.lock_rotations_4d=p.lock_rotation_w=True
        if 'limits' in b:
            c=p.constraints.new('LIMIT_ROTATION')
            c.owner_space='LOCAL'
            c.use_transform_limit=True
            for axis,lim in zip('xyz',b['limits']):
                if lim is not None:
                    setattr(c,'use_limit_'+axis,True)
                    setattr(c,'min_'+axis,lim[0])
                    setattr(c,'max_'+axis,lim[1])
    bpy.context.view_layer.update()
    for obj,key in parts.items():
        o=bpy.data.objects[obj]
        x=o.matrix_world.copy()
        o.parent=rig
        o.parent_type='BONE'
        o.parent_bone=key
        b=data.bones[key]
        o.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
        o.matrix_basis=x
    bpy.context.view_layer.update()
    return rig

def pose(rig):
    return {p.name:[list(row) for row in p.matrix_basis] for p in rig.pose.bones}

def apply(rig,state):
    for name,rows in state.items(): rig.pose.bones[name].matrix_basis=Matrix(rows)

def set_absolute(pb,head,rotation):
    """Parent must already be posed. Compute the local delta including rest roll."""
    m=rotation.to_4x4()
    m.translation=head
    r=pb.bone.matrix_local
    if pb.parent:
        m=pb.parent.bone.matrix_local@pb.parent.matrix.inverted()@m
    local=r.inverted()@m
    if pb.parent and local.translation.length>.0002: raise ValueError(pb.name+' detached')
    pb.matrix_basis=local
    if pb.parent: pb.location=(0,0,0)

def basis(y,x):
    y=y.normalized()
    x=(x-y*x.dot(y)).normalized()
    if x.length<.99: raise ValueError('Singular joint plane')
    return Matrix([x,y,x.cross(y)]).transposed()

def solve(rig,chain,goal,pole,end_rotation):
    """Two consecutive bones with positive local-X hinge, absolute pole point."""
    a,b,c=[rig.pose.bones[k] for k in chain]
    root=a.head.copy()
    mid,end,res=two_bone(root,goal,pole,(a.bone.length,b.bone.length))
    if Vector(res).length>.0001: raise ValueError(f'Unreachable {chain}: {res}')
    u,v=Vector(mid)-root,Vector(end)-Vector(mid)
    axis=u.cross(v)
    if axis.length < 1e-7*u.length*v.length:
        # At full extension the two segments no longer define a plane.
        axis=(Vector(pole)-root).cross(u)
        if axis.length < 1e-8:
            raise ValueError('Straight limb needs an off-axis pole')
    set_absolute(a,root,basis(u,axis))
    bpy.context.view_layer.update()
    set_absolute(b,Vector(mid),basis(v,axis))
    bpy.context.view_layer.update()
    set_absolute(c,Vector(end),end_rotation)
    bpy.context.view_layer.update()
    if (c.head-goal).length>.0002: raise ValueError('Hinge limit '+c.name)

def bake(rig,name,frames,fn,as_pose=False):
    """Independent, selectable actions with every bone keyed. Callback uses local frame 1..n."""
    if frames < 1: raise ValueError('Empty action')
    if bpy.data.actions.get(name): raise ValueError('Existing action '+name)
    anim=rig.animation_data_create()
    action=bpy.data.actions.new(name)
    action.use_fake_user=True
    anim.action=action
    prev={}
    for f in range(1,frames+1):
        fn(f)
        for p in rig.pose.bones:
            if any(abs(s-1)>1e-5 for s in p.scale):
                raise ValueError('Unexpected scale on '+p.name)
            key={'QUATERNION':'rotation_quaternion','AXIS_ANGLE':'rotation_axis_angle'}.get(p.rotation_mode,'rotation_euler')
            if key=='rotation_quaternion':
                q=p.rotation_quaternion
                if p.name in prev and q.dot(prev[p.name])<0: q.negate()
                prev[p.name]=q.copy()
            p.keyframe_insert(data_path=key,frame=f,group=p.name)
            p.keyframe_insert(data_path='location',frame=f,group=p.name)
    for curve in action.fcurves:
        for k in curve.keyframe_points: k.interpolation='LINEAR'
    if as_pose: action.asset_mark()
    return action

def leg_unit(rig,profile):
    roles=profile['roles']
    if len(set(roles.values()))!=len(roles): raise ValueError('Duplicate target bone')
    for key in roles.values():
        if key not in rig.pose.bones: raise ValueError('Missing bone '+key)
    if rig.pose.bones[roles[profile['root']]].parent: raise ValueError('Expected unparented pelvis')
    lengths=[]
    for chain in profile['chains']:
        a,b,c=[rig.data.bones[roles[k]] for k in chain]
        if b.parent!=a or c.parent!=b: raise ValueError('Nonconsecutive IK chain')
        lengths.append(a.length+b.length)
    if not lengths: raise ValueError('Expected leg chains')
    return sum(lengths)/len(lengths)

def pack_step(rig,profile,scene,frames):
    """Capture root and end goals in leg lengths. Other rotations are local rest deltas."""
    roles=profile['roles']
    unit=leg_unit(rig,profile)
    keys=set(k for chain in profile['chains'] for k in chain)
    rows=[]
    pb=rig.pose.bones
    for i in frames:
        scene.frame_set(i)
        root=pb[roles[profile['root']]]
        for name in roles.values():
            bone=pb[name]
            if bone.parent and bone.location.length>1e-5:
                raise ValueError('rigid-step-1 cannot store child translation: '+name)
        row=dict(root=list(root.head/unit),joints={},feet=[])
        for k,name in roles.items():
            if k not in keys: row['joints'][k]=list(pb[name].matrix_basis.to_quaternion())
        for chain in profile['chains']:
            a,b,c=[pb[roles[k]] for k in chain]
            delta=c.matrix.to_3x3()@c.bone.matrix_local.to_3x3().transposed()
            row['feet'].append(dict(tip=list(c.head/unit),pole=list(b.head/unit),orientation=list(delta.to_quaternion())))
        rows.append(row)
    return dict(format='rigid-step-1',fps=scene.render.fps/scene.render.fps_base,
                root=profile['root'],chains=profile['chains'],frames=rows)

def apply_step(rig,profile,clip):
    """Return a 1-based pose callback for bake(). Compatible rest axes and positive-X knees."""
    roles=profile['roles']
    if clip['format']!='rigid-step-1' or any(profile[k]!=clip[k] for k in ('root','chains')):
        raise ValueError('Incompatible step profile')
    unit=leg_unit(rig,profile)
    pb=rig.pose.bones
    expected=set(roles)-{k for chain in profile['chains'] for k in chain}
    if not clip['frames'] or set(roles.values())!=set(pb.keys()):
        raise ValueError('Expected a nonempty clip and a complete role map')
    def sample(i):
        if not 1<=i<=len(clip['frames']): raise IndexError(i)
        row=clip['frames'][i-1]
        if set(row['joints'])!=expected:
            raise ValueError(f'Incomplete joint frame {i}')
        for k,q in row['joints'].items():
            p=pb[roles[k]]
            m=Quaternion(q).to_matrix().to_4x4()
            if k==profile['root']:
                m.translation=p.bone.matrix_local.inverted()@(Vector(row['root'])*unit)
            p.matrix_basis=m
        bpy.context.view_layer.update()
        for chain,foot in zip(profile['chains'],row['feet'],strict=True):
            names=[roles[k] for k in chain]
            r=Quaternion(foot['orientation']).to_matrix()@pb[names[-1]].bone.matrix_local.to_3x3()
            solve(rig,names,Vector(foot['tip'])*unit,Vector(foot['pole'])*unit,r)
    return sample

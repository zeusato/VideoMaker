"""Run with Blender 4.5 -b --factory-startup --python-exit-code 1 -P tests/rigid.py."""
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_rigid import check
from motion_blend import fade, follow, join
from rig_actions import bake, bind
from rig_contacts import Contacts


def test_blend():
    assert fade(-1) == 0 and fade(2) == 1
    def at(t):
        return join(t, 2., 7., 3., -2., 0.5)
    dt = 1e-6
    assert at(0) == 2 and at(1) == 7
    assert abs((at(dt)-at(0))/(dt*0.5)-3) < 1e-4
    assert abs((at(1)-at(1-dt))/(dt*0.5)+2) < 1e-4
    source = np.array([[0, 0]] + [[1, -1]]*100)
    track = follow(source, 30, 12)
    assert 0 < track[1, 0] < 1
    np.testing.assert_allclose(track[-1], [1, -1], atol=1e-6)
    np.testing.assert_allclose(track[:, 0], -track[:, 1])


def test_rig():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, x in [("Palm", 0), ("Handle", 3)]:
        bpy.ops.mesh.primitive_cube_add(location=(x, 0, 0))
        bpy.context.object.name = name
    template = dict(bones={
        "Hand": dict(parent=None, head=[0,0,0], tail=[0,1,0], roll_z=[0,0,1]),
        "Prop": dict(parent="Hand", head=[3,0,0], tail=[3,1,0], roll_z=[0,0,1],
                     location_locks=[False]*3)},
        parts={"Palm": "Hand", "Handle": "Prop"})
    rig = bind(template, "Demo")
    hand, prop = rig.pose.bones["Hand"], rig.pose.bones["Prop"]

    def sample(f):
        hand.location.y = f % 2
        prop.location.x = -1.5 if f == 2 else 0
    bake(rig, "Release", 3, sample)
    contacts = Contacts(rig.children)
    for f in [1, 2, 3]:
        bpy.context.scene.frame_set(f)
        assert bool(contacts.sample().get(("Handle", "Palm"))) == (f == 2)
    args = SimpleNamespace(rig="Demo", action="Release", loop=True, substeps=2,
                           expect=[2,2], tolerance=1e-4, hold=[])
    report = check(args)
    assert report["samples"] == 5 and not report["violations"]
    args.hold = [("Hand", "Prop", 1, 3)]
    report = check(args)
    assert report["violations"] == ["hold_translation"]
    assert report["peaks"]["hold_translation"]["frame"] == 2
    args.hold = []
    for f, scale in [(1, 1.), (2, .9), (3, 1.)]:
        hand.scale.x = scale
        hand.keyframe_insert(data_path="scale", frame=f)
    report = check(args)
    assert report["violations"] == ["scale_or_shear"]
    assert abs(report["peaks"]["scale_or_shear"]["error"] - .1) < 1e-5


if __name__ == "__main__":
    assert bpy.app.background
    test_blend()
    test_rig()
    print("PASS: transitions, lag, attachment, collision, loop, grip drift, hand scaling")

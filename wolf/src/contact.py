"""Optional targets for planting and posing the four paws.

The FK rest skeleton remains unchanged. The lower leg aims at an offset target
fixed above a sole control. A second constraint preserves pastern orientation.
Stretching is disabled so targets outside the reachable area cannot elongate limbs.
"""

from mathutils import Matrix, Vector

from studio import collection, node


def paws(parent, ctrl, arm):
    from rig import drive, shared

    ctrl["Plant paws"] = False
    ctrl.id_properties_ui("Plant paws").update(
        default=False,
        description="Use the four amber Paw targets. Disable to pose the legs manually in FK.",
    )
    contacts = collection("Paw targets", parent)
    holders = collection("Ankle offsets", contacts)
    for end in ("Front", "Back"):
        for suffix in (".L", ".R"):
            label = end + suffix
            offset = arm.data.bones[label + ".Hock"].matrix_local.copy()
            toe = arm.data.bones[label + ".Paw"]
            centre = (Vector(toe.head_local) + Vector(toe.tail_local)) * 0.5
            centre.z = 0.002
            target = node("Paw  •  " + label, None, contacts)
            shared(ctrl, target)
            target.empty_display_type = "CIRCLE"
            target.empty_display_size = 0.078
            target.show_in_front = True
            target.color = (0.92, 0.411, 0.106, 1.0)
            target.location = centre
            target.lock_scale = (True,) * 3
            helper = node("Offset  •  " + label, None, holders)
            shared(target, helper)
            helper.matrix_basis = Matrix.Translation(-centre) @ offset
            helper.empty_display_size = 0.004
            helper.hide_select = True
            helper.hide_set(True)
            joint = arm.pose.bones[label + ".Lower"]
            ik = joint.constraints.new("IK")
            ik.name = "Plant  •  no stretch"
            ik.target = helper
            ik.chain_count = 2
            ik.use_stretch = False
            ik.iterations = 128
            sole = arm.pose.bones[label + ".Hock"].constraints.new("COPY_ROTATION")
            sole.name = "Sole orientation"
            sole.target = helper
            sole.owner_space = "WORLD"
            sole.target_space = "WORLD"
            for constraint in (ik, sole):
                drive(ctrl, constraint, "influence", None, "a", ["Plant paws"])

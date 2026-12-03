import bpy

from . import calibration


class PP_PT_main(bpy.types.Panel):
    bl_label = "Perspective Projector"
    bl_idname = "PP_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Projector"

    def draw(self, context):
        layout = self.layout
        props = context.scene.perspective_projector

        col = layout.column(align=True)
        col.operator("perspective_projector.load_photo", icon="FILE_IMAGE")
        if props.image is None:
            layout.label(text="Load a photo to start")
            return
        w, h = props.image.size
        col.label(text=f"{props.image.name}  ({w} x {h})")

        layout.operator("perspective_projector.calibrate", icon="CAMERA_DATA")
        if props.status:
            box = layout.box()
            box.label(text=props.status, icon="ERROR" if props.solve_failed else "INFO")
            if props.invalid_pair >= 0:
                box.label(text=f"Line pair {props.invalid_pair + 1} is invalid")


class PP_PT_camera(bpy.types.Panel):
    bl_label = "Camera"
    bl_parent_id = "PP_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Projector"

    @classmethod
    def poll(cls, context):
        return context.scene.perspective_projector.calibrated

    def draw(self, context):
        layout = self.layout
        props = context.scene.perspective_projector
        cam = calibration.camera_a(context.scene)

        layout.operator("perspective_projector.edit_lines", icon="GREASEPENCIL",
                        text="Finish Editing" if props.editing else "Edit Lines", depress=props.editing)
        row = layout.row(align=True)
        row.prop(props, "pair0_axis", text="Pair 1")
        row.prop(props, "pair1_axis", text="Pair 2")
        row = layout.row(align=True)
        row.prop(props, "pair2_enabled")
        axis3 = calibration.third_axis(props)
        sub = row.row()
        sub.enabled = props.pair2_enabled
        sub.label(text=f"Pair 3: {axis3}" if axis3 else "Pair 3: -")
        if props.weak_pair >= 0:
            box = layout.box()
            box.label(text=f"Pair {props.weak_pair + 1} is unstable", icon="ERROR")
            box.label(text=props.line_warning)
        layout.operator("perspective_projector.swap_xy", icon="ARROW_LEFTRIGHT")

        col = layout.column(align=True)
        col.prop(props, "focal_mode")
        col.prop(props, "focal_35mm")
        if cam:
            col.label(text=f"Lens {cam.data.lens:.1f} mm  ({props.focal_source})")
            if props.shift_source:
                col.label(text=f"Lens shift {cam.data.shift_x:+.3f}, {cam.data.shift_y:+.3f}  "
                               f"({'parallel verticals' if props.shift_source == 'vertical' else props.shift_source})")
        layout.label(text=f"Confidence {props.confidence:.0%}")


class PP_PT_position(bpy.types.Panel):
    bl_label = "Position and Scale"
    bl_parent_id = "PP_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Projector"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return context.scene.perspective_projector.calibrated

    def draw(self, context):
        layout = self.layout
        props = context.scene.perspective_projector

        sub = layout.column()
        sub.enabled = not (props.ref_enabled or props.size_enabled)
        sub.prop(props, "camera_height")

        row = layout.row(align=True)
        row.operator("perspective_projector.pick_point", text="Pick Origin", icon="EMPTY_AXIS").target = "ORIGIN"
        if props.origin_set:
            row.operator("perspective_projector.clear_origin", text="", icon="X")

        layout.prop(props, "size_enabled")
        col = layout.column(align=True)
        col.enabled = props.size_enabled
        for key, label in (("a", "A"), ("b", "B")):
            row = col.row(align=True)
            row.operator("perspective_projector.pick_point", text=f"{label} Start").target = f"SIZE_{label}0"
            row.operator("perspective_projector.pick_point", text=f"{label} End").target = f"SIZE_{label}1"
            col.prop(props, f"size_{key}_length")
        if props.size_enabled:
            col.label(text=f"Camera height {props.effective_height:.3f}")

        sub = layout.column()
        sub.enabled = not props.size_enabled
        sub.prop(props, "ref_enabled")
        col = layout.column(align=True)
        col.enabled = props.ref_enabled and not props.size_enabled
        col.prop(props, "ref_axis")
        row = col.row(align=True)
        row.operator("perspective_projector.pick_point", text="Start").target = "REF0"
        row.operator("perspective_projector.pick_point", text="End").target = "REF1"
        col.prop(props, "ref_distance")
        if props.ref_enabled:
            col.label(text=f"Camera height {props.effective_height:.3f}")


class PP_PT_projection(bpy.types.Panel):
    bl_label = "Projection"
    bl_parent_id = "PP_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Projector"

    @classmethod
    def poll(cls, context):
        return context.scene.perspective_projector.image is not None

    def draw(self, context):
        layout = self.layout
        props = context.scene.perspective_projector
        if not props.calibrated:
            layout.label(text="Calibrate first", icon="INFO")
        layout.operator("perspective_projector.project", icon="MOD_UVPROJECT")
        layout.prop(props, "plane_distance")
        layout.separator()
        layout.operator("perspective_projector.remap", icon="TEXTURE")
        layout.prop(props, "remap_resolution")
        layout.prop(props, "remap_grazing_deg")


class PP_PT_blockout(bpy.types.Panel):
    bl_label = "Blockout"
    bl_parent_id = "PP_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Projector"

    @classmethod
    def poll(cls, context):
        return context.scene.perspective_projector.image is not None

    def draw(self, context):
        layout = self.layout
        props = context.scene.perspective_projector
        if not props.calibrated:
            layout.label(text="Calibrate first", icon="INFO")
        grid = layout.grid_flow(columns=2, align=True)
        grid.operator("perspective_projector.blockout_floor", icon="MESH_PLANE")
        grid.operator("perspective_projector.blockout_wall", icon="MOD_BUILD")
        grid.operator("perspective_projector.blockout_box", icon="MESH_CUBE")
        grid.operator("perspective_projector.blockout_box_edge", icon="CUBE")
        grid.operator("perspective_projector.blockout_ceiling", icon="AXIS_TOP")
        layout.prop(props, "blockout_overlay")

        box = layout.box()
        box.label(text="No floor in the photo:")
        row = box.row(align=True)
        row.operator("perspective_projector.blockout_reference", icon="EMPTY_SINGLE_ARROW")
        if props.blockout_ref_set:
            row.operator("perspective_projector.blockout_clear_reference", text="", icon="X")
        col = box.column(align=True)
        col.enabled = props.blockout_ref_set
        col.prop(props, "blockout_ref_distance")
        col.row(align=True).prop(props, "blockout_ref_axis", expand=True)
        if props.blockout_ref_set:
            box.label(text=f"Scale assumed ({props.blockout_ref_distance:g} m to the corner)", icon="ERROR")


_classes = (PP_PT_main, PP_PT_camera, PP_PT_position, PP_PT_projection, PP_PT_blockout)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)

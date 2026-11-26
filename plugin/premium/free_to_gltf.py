# Builds the premium office's models from free CC0 packs instead of Synty POLYGON Office:
#   Kenney Furniture Kit (props, walls, floors) and Quaternius Ultimate Modular Men/Women (people).
# The output has the same file names, node names and bone names as the Synty build, so the app loads it unchanged.
# Run with Blender:
#   Blender -b --factory-startup -P free_to_gltf.py -- props <Kenney GLTF dir> <out dir> <synty name> ...
#   Blender -b --factory-startup -P free_to_gltf.py -- chars <Quaternius root> <out dir> <SK_Chr name> ...
# Quaternius root holds men/ and women/ (each with "Individual Characters/FBX/<Outfit>.fbx").
# chars also saves rig.blend (the first character, Synty bone names) for mixamo_to_synty.py.
import bpy, sys, os, json, re
import mathutils

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from free_map import rule_for, CHARACTERS, BONES

args = sys.argv[sys.argv.index('--') + 1:]
mode, src, out, names = args[0], args[1], args[2], args[3:]
os.makedirs(out, exist_ok=True)

# Kenney furniture faces glTF +z (Blender -y) like the Synty props, so no turn is needed.
FRONT_YAW = 0.0


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_rgba(h):
    h = h.lstrip('#')
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, 1.0)


_flat = {}
def flat(color):
    """One shared flat material per colour (no texture map, so the app's palette swap leaves it alone)."""
    if color not in _flat:
        m = bpy.data.materials.new(f'Flat_{color.lstrip("#")}')
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = hex_rgba(color)
        b.inputs['Roughness'].default_value = 0.8
        m.diffuse_color = hex_rgba(color)
        _flat[color] = m
    return _flat[color]


_glass = None
def glass():
    global _glass
    if _glass is None:
        _glass = bpy.data.materials.new('Glass')
        _glass.use_nodes = True
        g = next(n for n in _glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        g.inputs['Base Color'].default_value = (0.78, 0.88, 0.97, 1)
        g.inputs['Alpha'].default_value = 0.22
        g.inputs['Roughness'].default_value = 0.05
        try:
            _glass.surface_render_method = 'BLENDED'
        except AttributeError:
            _glass.blend_method = 'BLEND'
    return _glass


def base_name(mat):
    return re.sub(r'\.\d+$', '', mat.name) if mat else ''


def import_joined(path, name):
    """Import a glb and return one mesh object holding all of it, transforms applied."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.context.view_layer.update()
    for o in meshes:
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
    for o in new:
        if o not in meshes:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in meshes:
        o.parent = None
        o.matrix_world = mathutils.Matrix.Identity(4)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    return obj


def bbox(obj):
    vs = [v.co for v in obj.data.vertices]
    lo = mathutils.Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = mathutils.Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return lo, hi


def fit(obj, kind, size):
    """Scale to size [w, h, d] (Blender x, z, y) and move onto the Synty pivot for this kind of piece."""
    if FRONT_YAW:
        obj.data.transform(mathutils.Matrix.Rotation(FRONT_YAW, 4, 'Z'))
    lo, hi = bbox(obj)
    cur = [max(hi.x - lo.x, 1e-4), max(hi.z - lo.z, 1e-4), max(hi.y - lo.y, 1e-4)]  # w, h, d
    f = [t / c if t else 0 for t, c in zip(size, cur)]
    given = [x for x in f if x]
    u = sum(given) / len(given)
    f = [x or u for x in f]
    obj.data.transform(mathutils.Matrix.Diagonal((f[0], f[2], f[1], 1)))
    lo, hi = bbox(obj)
    if kind == 'prop':
        off = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
    elif kind == 'floor':
        off = (-lo.x, -hi.y, -hi.z)       # glTF x 0..w, z 0..d, top at 0
    else:  # wall
        off = (-lo.x, -hi.y, -lo.z)       # glTF x 0..w, thickness z 0..d, from the floor up
    obj.data.transform(mathutils.Matrix.Translation(off))


def paint(obj, opts):
    for slot in obj.material_slots:
        b = base_name(slot.material).lower()
        if 'glass' in b or opts.get('glass') and b == '_defaultmat':
            slot.material = glass()
        elif opts.get('color'):
            slot.material = flat(opts['color'])
        elif base_name(slot.material) in opts.get('tint', {}):
            slot.material = flat(opts['tint'][base_name(slot.material)])


def world_bounds(obj):
    lo, hi = bbox(obj)
    return {'min': [lo.x, lo.z, -hi.y], 'max': [hi.x, hi.z, -lo.y]}


def export(path, skins=False):
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLTF_SEPARATE', export_texture_dir='textures',
        export_image_format='JPEG', export_yup=True, export_apply=False,
        export_animations=False, export_skins=skins,
    )


if mode == 'props':
    reset()
    manifest, skipped = {}, []
    for name in names:
        r = rule_for(name)
        if not r:
            skipped.append(name)
            continue
        model, kind, size, opts = r
        path = os.path.join(src, model + '.glb')
        if not os.path.exists(path):
            skipped.append(name)
            continue
        obj = import_joined(path, name)
        paint(obj, opts)
        fit(obj, kind, size)
        manifest[name] = world_bounds(obj)
    export(os.path.join(out, 'office_props.gltf'))
    with open(os.path.join(out, 'office_props.json'), 'w') as f:
        json.dump(manifest, f, indent=1)
    print('SKIPPED', len(skipped))
    print('DONE', mode, len(manifest))
else:
    # One animation file drives every character, so every rig must have the same bone axes. The men's and
    # women's packs point their bones the same way but roll some of them differently (thighs by 90°), so each
    # bone's roll is matched to the template (men's Casual) before export.
    def import_arm(fbx):
        reset()
        bpy.ops.import_scene.fbx(filepath=fbx)
        return next(o for o in bpy.data.objects if o.type == 'ARMATURE')

    def fingers(arm):
        """Finger bones numbered 1-3 or 2-4 depending on the pack: map each chain to Synty's _01.._03."""
        out = {}
        for side, s in (('L', 'l'), ('R', 'r')):
            for q, syn in (('Thumb', 'thumb'), ('Index', 'indexFinger'), ('Middle', 'finger')):
                chain = sorted(b.name for b in arm.data.bones if re.fullmatch(rf'{q}\d\.{side}', b.name))
                if q == 'Thumb' and len(chain) == 3:
                    chain = chain[1:]  # Synty has two thumb bones: keep the outer two
                for k, bn in enumerate(chain[:3]):
                    out[bn] = f'{syn}_0{k + 1}_{s}'
        return out

    tmpl_arm = import_arm(os.path.join(src, 'men', 'Individual Characters', 'FBX', 'Casual.fbx'))
    TEMPLATE = {b.name: (b.matrix_local.to_3x3() @ mathutils.Vector((0, 0, 1))).normalized() for b in tmpl_arm.data.bones}

    made = 0
    for i, name in enumerate(names):
        who, outfit = CHARACTERS[name]
        fbx = os.path.join(src, who, 'Individual Characters', 'FBX', outfit + '.fbx')
        if not os.path.exists(fbx):
            print('MISSING', fbx)
            continue
        arm = import_arm(fbx)
        # The women's pack ships a stray unskinned Icosphere and imports its materials fully transparent.
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers):
                bpy.data.objects.remove(o, do_unlink=True)
        for m in bpy.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
            if b:
                b.inputs['Alpha'].default_value = 1.0
            try:
                m.surface_render_method = 'DITHERED'
            except AttributeError:
                m.blend_method = 'OPAQUE'
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        for eb in arm.data.edit_bones:
            if eb.name in TEMPLATE:
                eb.align_roll(TEMPLATE[eb.name])
            # the women's thighs hang off Root instead of Hips, so they would not follow the pelvis when sitting
            if eb.name.startswith('UpperLeg.') and eb.parent and eb.parent.name != 'Hips' and 'Hips' in arm.data.edit_bones:
                eb.parent = arm.data.edit_bones['Hips']
        bpy.ops.object.mode_set(mode='OBJECT')
        body = {k: v for k, v in BONES.items() if not re.match(r'(Thumb|Index|Middle)\d', k)}
        rename = {**body, **fingers(arm)}
        for b in list(arm.data.bones):
            if b.name in rename:
                old, b.name = b.name, rename[b.name]
                for o in bpy.data.objects:
                    if o.type == 'MESH' and old in o.vertex_groups:
                        o.vertex_groups[old].name = b.name
        for a in list(bpy.data.actions):
            bpy.data.actions.remove(a)
        arm.name = 'Root'
        if i == 0:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'rig.blend'))
        export(os.path.join(out, name + '.gltf'), skins=True)
        made += 1
    print('DONE', mode, made)

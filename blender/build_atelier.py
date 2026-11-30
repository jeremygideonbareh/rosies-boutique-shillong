"""
Build the bespoke 3D Hero Sculpture: The Couturier Atelier Ensemble
for Rosie's Boutique Shillong (Blender 5.2 LTS headless Python).

Exports:
  - assets/3d/atelier-ensemble.glb (Y-up, Draco compressed, <= 500 KB, shape keys reset)
  - blender/beauty-check.png (3-view studio render verification)
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJ = r"c:\Users\cloud\OneDrive\Desktop\Hybrid_Second_Brain\clients website\rosies-boutique-shillong"
OUT_GLB = os.path.join(PROJ, "assets", "3d", "atelier-ensemble.glb")
OUT_BLEND = os.path.join(PROJ, "blender", "atelier-ensemble.blend")
OUT_RENDER = os.path.join(PROJ, "blender", "beauty-check.png")

os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), alpha)


def make_mat(name, color_hex, roughness=0.5, metallic=0.0, coat=0.0, sheen=0.0, double_sided=False):
    mat = bpy.data.materials.new(name=name)
    mat.use_backface_culling = not double_sided
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(color_hex)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    return mat


def finalize_mesh(obj, mat=None, smooth=True, recalc_normals=True, add_uv=True):
    mesh = obj.data
    if recalc_normals:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
    if add_uv and not mesh.uv_layers:
        uv_layer = mesh.uv_layers.new(name="UVMap")
        # Spherical/cylindrical safe UV projection from vertex coords
        verts = mesh.vertices
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                co = verts[vi].co
                u = (math.atan2(co.y, co.x) / (2.0 * math.pi)) + 0.5
                v = max(0.0, min(1.0, co.z * 0.65))
                uv_layer.data[li].uv = (u, v)
    if smooth:
        mesh.shade_smooth()
    if mat is not None:
        if len(mesh.materials) == 0:
            mesh.materials.append(mat)
        else:
            mesh.materials[0] = mat
    obj.scale = (1.0, 1.0, 1.0)
    return obj


def create_mesh_object(name, verts, faces, mat=None, uvs=None, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if uvs is not None:
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                uv_layer.data[li].uv = uvs[vi]
    finalize_mesh(obj, mat=mat, smooth=smooth, add_uv=(uvs is None))
    return obj


def build_loft_closed(name, rings, mat, cap_bottom=True, cap_top=True):
    """Build a closed-loop lofted surface from list of rings (each ring = list of Vector)."""
    n_rings = len(rings)
    n_seg = len(rings[0])
    verts = []
    uvs = []
    for r_i, ring in enumerate(rings):
        v_coord = r_i / max(1, n_rings - 1)
        for s_i, pt in enumerate(ring):
            verts.append(pt)
            uvs.append((s_i / n_seg, v_coord))
    faces = []
    for r_i in range(n_rings - 1):
        base0 = r_i * n_seg
        base1 = (r_i + 1) * n_seg
        for s_i in range(n_seg):
            s_next = (s_i + 1) % n_seg
            faces.append((base0 + s_i, base0 + s_next, base1 + s_next, base1 + s_i))
    if cap_bottom:
        center = sum(rings[0], Vector()) / n_seg
        c_idx = len(verts)
        verts.append(center)
        uvs.append((0.5, 0.0))
        for s_i in range(n_seg):
            s_next = (s_i + 1) % n_seg
            faces.append((s_next, s_i, c_idx))
    if cap_top:
        center = sum(rings[-1], Vector()) / n_seg
        c_idx = len(verts)
        verts.append(center)
        uvs.append((0.5, 1.0))
        base = (n_rings - 1) * n_seg
        for s_i in range(n_seg):
            s_next = (s_i + 1) % n_seg
            faces.append((base + s_i, base + s_next, c_idx))
    return create_mesh_object(name, verts, faces, mat=mat, uvs=uvs)


def build_thick_shell(name, rings_outer, rings_inner, mat, closed_u=True):
    """Build a solid cloth shell with outer wall, inner wall, and stitched top/bottom/side hems."""
    n_rings = len(rings_outer)
    n_seg = len(rings_outer[0])
    verts = []
    uvs = []
    for r_i in range(n_rings):
        v_c = r_i / max(1, n_rings - 1)
        for s_i in range(n_seg):
            verts.append(rings_outer[r_i][s_i])
            uvs.append((s_i / max(1, n_seg - (0 if closed_u else 1)), v_c))
    inner_offset = len(verts)
    for r_i in range(n_rings):
        v_c = r_i / max(1, n_rings - 1)
        for s_i in range(n_seg):
            verts.append(rings_inner[r_i][s_i])
            uvs.append((s_i / max(1, n_seg - (0 if closed_u else 1)), v_c))

    faces = []
    seg_end = n_seg if closed_u else n_seg - 1
    for r_i in range(n_rings - 1):
        b0 = r_i * n_seg
        b1 = (r_i + 1) * n_seg
        ib0 = inner_offset + b0
        ib1 = inner_offset + b1
        for s_i in range(seg_end):
            s_n = (s_i + 1) % n_seg
            # Outer
            faces.append((b0 + s_i, b0 + s_n, b1 + s_n, b1 + s_i))
            # Inner (reversed winding)
            faces.append((ib0 + s_n, ib0 + s_i, ib1 + s_i, ib1 + s_n))

    # Stitch bottom hem (r=0) and top hem (r=n_rings-1)
    for s_i in range(seg_end):
        s_n = (s_i + 1) % n_seg
        faces.append((s_n, s_i, inner_offset + s_i, inner_offset + s_n))
        tb = (n_rings - 1) * n_seg
        itb = inner_offset + tb
        faces.append((tb + s_i, tb + s_n, itb + s_n, itb + s_i))

    # If open shell (like front-split jacket), stitch left & right front vertical edges
    if not closed_u:
        for r_i in range(n_rings - 1):
            b0 = r_i * n_seg
            b1 = (r_i + 1) * n_seg
            ib0 = inner_offset + b0
            ib1 = inner_offset + b1
            # Edge s=0
            faces.append((b0, b1, ib1, ib0))
            # Edge s=n_seg-1
            e = n_seg - 1
            faces.append((b1 + e, b0 + e, ib0 + e, ib1 + e))

    return create_mesh_object(name, verts, faces, mat=mat, uvs=uvs)


def torso_radius(z, theta):
    """Sculpted couture dressmaker mannequin cross-section at height z (0.82..1.52) and angle theta (0=+X, -pi/2=-Y front)."""
    # Normalized frontness: 1 at front (-Y), -1 at back (+Y)
    front = -math.sin(theta)
    side = abs(math.cos(theta))
    if z < 0.96:
        # Hip to waist taper
        t = (z - 0.80) / 0.16
        rx = 0.195 - 0.062 * math.sin(t * math.pi * 0.5)
        ry = 0.140 - 0.042 * math.sin(t * math.pi * 0.5)
    elif z < 1.24:
        # Waist (0.96) to bust apex (1.22)
        t = (z - 0.96) / 0.28
        s = t * t * (3.0 - 2.0 * t)
        rx = 0.133 + 0.046 * s
        ry = 0.098 + 0.046 * s
        # Sculpted bust fullness on front (-Y)
        bust_env = math.exp(-((z - 1.21) / 0.085) ** 2)
        bust_front = max(0.0, front) ** 1.5
        cleavage_dip = 1.0 - 0.22 * math.exp(-((math.cos(theta)) / 0.22) ** 2)
        ry += 0.038 * bust_env * bust_front * cleavage_dip
    elif z < 1.40:
        # Bust to shoulder slope & collarbone
        t = (z - 1.24) / 0.16
        s = t * t * (3.0 - 2.0 * t)
        rx = 0.179 + 0.022 * math.sin(t * math.pi) - 0.120 * (t ** 2.2)
        ry = 0.144 * (1.0 - 0.56 * s)
    else:
        # Tapered couture neck (1.40..1.52)
        t = (z - 1.40) / 0.12
        rx = 0.058 * (1.0 - 0.12 * t)
        ry = 0.054 * (1.0 - 0.12 * t)

    # Subtle spine hollow at back
    back_hollow = 0.010 * max(0.0, -front) ** 2 * (1.0 if 0.94 < z < 1.32 else 0.3)
    x = rx * math.cos(theta)
    y = (ry - back_hollow) * math.sin(theta)
    return Vector((x, y, z))


def add_lathe_to_bm(bm, profile_rz, n_seg=36, z_offset=0.0):
    rings = []
    for r, z in profile_rz:
        ring = []
        for s in range(n_seg):
            a = 2.0 * math.pi * s / n_seg
            v = bm.verts.new((r * math.cos(a), r * math.sin(a), z + z_offset))
            ring.append(v)
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    # Bottom & top caps
    c_bot = bm.verts.new((0, 0, profile_rz[0][1] + z_offset))
    c_top = bm.verts.new((0, 0, profile_rz[-1][1] + z_offset))
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        bm.faces.new((rings[0][sn], rings[0][s], c_bot))
        bm.faces.new((rings[-1][s], rings[-1][sn], c_top))


def build_atelier_stand(mat_linen, mat_brass, mat_walnut):
    # 1. Museum-grade stepped brass plinth + slender brass pole + sculpted finial
    bm_brass = bmesh.new()
    base_prof = [
        (0.225, 0.000), (0.230, 0.010), (0.218, 0.022), (0.172, 0.030),
        (0.155, 0.042), (0.088, 0.056), (0.044, 0.082), (0.024, 0.106),
        (0.014, 0.118), (0.013, 0.800), (0.030, 0.818), (0.022, 0.840),
    ]
    add_lathe_to_bm(bm_brass, base_prof, n_seg=44)

    # Turned brass neck finial cap (z = 1.515 .. 1.665)
    finial_prof = [
        (0.052, 1.515), (0.058, 1.526), (0.040, 1.538), (0.018, 1.556),
        (0.034, 1.586), (0.036, 1.606), (0.022, 1.628), (0.010, 1.646), (0.002, 1.665),
    ]
    add_lathe_to_bm(bm_brass, finial_prof, n_seg=36)

    mesh_brass = bpy.data.meshes.new("Atelier_Stand_Brass")
    bm_brass.to_mesh(mesh_brass)
    bm_brass.free()
    obj_brass = bpy.data.objects.new("Atelier_Stand_Brass", mesh_brass)
    bpy.context.collection.objects.link(obj_brass)
    finalize_mesh(obj_brass, mat=mat_brass)

    # Turned walnut collar detail at base & waist ring (parented to stand)
    bm_w = bmesh.new()
    walnut_base = [
        (0.175, 0.028), (0.165, 0.036), (0.102, 0.048), (0.052, 0.074), (0.028, 0.098),
    ]
    add_lathe_to_bm(bm_w, walnut_base, n_seg=40)
    mesh_w = bpy.data.meshes.new("Atelier_Stand_Walnut")
    bm_w.to_mesh(mesh_w)
    bm_w.free()
    obj_w = bpy.data.objects.new("Atelier_Stand_Walnut", mesh_w)
    bpy.context.collection.objects.link(obj_w)
    finalize_mesh(obj_w, mat=mat_walnut)
    obj_w.parent = obj_brass

    # 2. Raw-linen sculpted mannequin upper bust & neck (ends cleanly above waist at z=0.88 so skirt never intersects!)
    n_seg = 48
    zs = [0.89 + (1.52 - 0.89) * (i / 26.0) for i in range(27)]
    rings = []
    for z in zs:
        ring = []
        for s in range(n_seg):
            th = 2.0 * math.pi * s / n_seg
            p = torso_radius(z, th)
            if z < 0.96:
                taper = 0.84 + 0.16 * ((z - 0.89) / 0.07)
                p = Vector((p.x * taper, p.y * taper, z))
            ring.append(p)
        rings.append(ring)
    obj_bust = build_loft_closed("Atelier_Mannequin_Bust", rings, mat=mat_linen, cap_bottom=True, cap_top=True)
    return obj_brass, obj_bust


def build_dress_bodice(mat_dress, mat_pearl):
    """Sculpted sweetheart draped couture bodice with diagonal chiffon folds & pearl buttons."""
    n_seg = 56
    n_rows = 24
    rings_outer = []
    rings_inner = []
    thickness = 0.0085

    for r in range(n_rows):
        v = r / (n_rows - 1)
        row_out = []
        row_in = []
        for s in range(n_seg):
            th = 2.0 * math.pi * s / n_seg
            front = -math.sin(th)
            # Sweetheart neckline contour at top (v -> 1):
            # Peaks over the bust, dips gracefully at center front (th = -pi/2), scoops softly in back
            bust_peak = math.exp(-((abs(math.cos(th)) - 0.42) / 0.34) ** 2) * max(0.0, front)
            center_dip = math.exp(-((math.cos(th)) / 0.22) ** 2) * max(0.0, front)
            top_z = 1.295 + 0.055 * bust_peak - 0.048 * center_dip - 0.025 * max(0.0, -front)
            bot_z = 0.948
            z = bot_z + (top_z - bot_z) * v

            base_pt = torso_radius(z, th)
            n_dir = Vector((base_pt.x, base_pt.y, 0.0))
            if n_dir.length > 1e-5:
                n_dir.normalize()
            else:
                n_dir = Vector((1, 0, 0))

            # Subtle organic couture draping ripples diagonally across the bodice
            drape = 0.0042 * math.sin(v * 14.0 + th * 3.0) * math.sin(v * math.pi)
            princess_seam = 0.0022 * math.cos(th * 6.0)
            offset_out = 0.011 + drape + princess_seam
            pt_out = base_pt + n_dir * offset_out
            pt_in = base_pt + n_dir * (offset_out - thickness)
            row_out.append(pt_out)
            row_in.append(pt_in)
        rings_outer.append(row_out)
        rings_inner.append(row_in)

    bodice = build_thick_shell("Dress_Bodice", rings_outer, rings_inner, mat=mat_dress, closed_u=True)

    # Add 5 sculpted pearl & gold placket buttons along the front centerline
    bm = bmesh.new()
    for i in range(5):
        z = 0.995 + i * 0.048
        p = torso_radius(z, -math.pi / 2.0)
        b_pos = Vector((0.0, p.y - 0.018, z))
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.0085,
                                  matrix=Matrix.Translation(b_pos) @ Matrix.Scale(0.65, 4, (0, 1, 0)))
    mesh_btn = bpy.data.meshes.new("Bodice_Buttons")
    bm.to_mesh(mesh_btn)
    bm.free()
    obj_btn = bpy.data.objects.new("Bodice_Buttons", mesh_btn)
    bpy.context.collection.objects.link(obj_btn)
    finalize_mesh(obj_btn, mat=mat_pearl)
    obj_btn.parent = bodice
    return bodice


def build_pleated_skirt(name, mat_dress, z_top=0.975, z_bot=0.255, flare=0.28, n_pleats=14, train=0.0, n_seg=96, n_rows=28):
    """High-resolution sculpted multi-pleat silk A-line skirt with organic drapery & rolled hem."""
    rings_outer = []
    rings_inner = []
    thickness = 0.0065

    for r in range(n_rows):
        v = r / (n_rows - 1)  # 0 at hem, 1 at waist
        down = 1.0 - v        # 0 at waist, 1 at hem
        z = z_bot + (z_top - z_bot) * v

        row_out = []
        row_in = []
        for s in range(n_seg):
            th = 2.0 * math.pi * s / n_seg
            back = max(0.0, math.sin(th))

            # Clean cinched waist slightly proud of torso
            waist_pt = torso_radius(0.96, th)
            wx, wy = waist_pt.x * 1.12, waist_pt.y * 1.12

            # Graceful couture A-line flare (tailored silhouette, never umbrella-wide)
            flare_curve = (down ** 1.15)
            # Soft silky pleats start near 0 at waist and deepen smoothly toward hem
            pleat_amp = 0.0025 + 0.026 * (down ** 1.45)
            p1 = math.sin(n_pleats * th + 0.22 * down)
            p2 = 0.30 * math.sin(n_pleats * 2.0 * th - 0.35 * down)
            sway = 0.014 * math.sin(3.0 * th + 0.9) * (down ** 1.6)
            drape_r = pleat_amp * (p1 + p2) + sway

            # Subtle billowing hem wave
            z_mod = z + 0.012 * (down ** 2.2) * math.sin(n_pleats * th * 0.5 + 0.3) - train * 0.12 * back * (down ** 2.0)

            base_x = math.cos(th) * (0.148 + (flare * 1.04) * flare_curve)
            base_y = math.sin(th) * (0.112 + (flare * 0.90 + train * back) * flare_curve)
            blend = min(1.0, down * 2.6)
            x0 = wx * (1.0 - blend) + base_x * blend
            y0 = wy * (1.0 - blend) + base_y * blend

            rad_dir = Vector((math.cos(th), math.sin(th), 0.0))
            pt_out = Vector((x0, y0, z_mod)) + rad_dir * drape_r
            pt_in = pt_out - rad_dir * thickness
            row_out.append(pt_out)
            row_in.append(pt_in)

        rings_outer.append(row_out)
        rings_inner.append(row_in)

    return build_thick_shell(name, rings_outer, rings_inner, mat=mat_dress, closed_u=True)


def build_waist_sash_and_bow(mat_sash):
    """Sculpted satin waist sash + couture double-loop bow with 'Untie' shape keys."""
    # 1. Waist_Sash
    n_seg = 56
    n_rows = 10
    rings_out, rings_in = [], []
    for r in range(n_rows):
        v = r / (n_rows - 1)
        z = 0.935 + v * 0.068
        # Slight cinch bulge in center of ribbon
        bulge = 0.008 * math.sin(v * math.pi)
        ro, ri = [], []
        for s in range(n_seg):
            th = 2.0 * math.pi * s / n_seg
            wp = torso_radius(z, th)
            nd = Vector((wp.x, wp.y, 0.0)).normalized()
            fold = 0.0025 * math.sin(v * math.pi * 4.0 + th * 2.0)
            p_out = wp + nd * (0.022 + bulge + fold)
            p_in = wp + nd * (0.014 + fold)
            ro.append(p_out)
            ri.append(p_in)
        rings_out.append(ro)
        rings_in.append(ri)

    sash = build_thick_shell("Waist_Sash", rings_out, rings_in, mat=mat_sash, closed_u=True)
    # Add 'Untie' shape key to Waist_Sash (expands cleanly outward + relaxes downward)
    sash.shape_key_add(name="Basis", from_mix=False)
    sk_sash = sash.shape_key_add(name="Untie", from_mix=False)
    for i, vert in enumerate(sash.data.vertices):
        co = vert.co
        nd = Vector((co.x, co.y, 0.0))
        if nd.length > 1e-5:
            nd.normalize()
        front = max(0.0, -nd.y)
        sk_sash.data[i].co = co + nd * (0.022 + 0.032 * front) + Vector((0, 0, -0.015 * front))

    # 2. Sash_Bow (knot + 2 sculpted pinched loops + 2 flowing swallowtail ribbons)
    bm = bmesh.new()
    knot_center = Vector((0.055, -0.132, 0.965))
    # Center sculpted satin knot
    bmesh.ops.create_uvsphere(
        bm, u_segments=16, v_segments=12, radius=0.024,
        matrix=Matrix.Translation(knot_center) @ Matrix.Scale(1.15, 4, (1, 0, 0)) @ Matrix.Scale(0.75, 4, (0, 1, 0))
    )

    # Helper for ribbon tube strip along curve
    def add_ribbon_strip(pts, half_widths, thick=0.005, normal_hint=Vector((0, -1, 0))):
        rings = []
        for idx, pt in enumerate(pts):
            if idx == 0:
                tang = (pts[1] - pts[0]).normalized()
            elif idx == len(pts) - 1:
                tang = (pts[-1] - pts[-2]).normalized()
            else:
                tang = (pts[idx + 1] - pts[idx - 1]).normalized()
            side = tang.cross(normal_hint)
            if side.length < 1e-4:
                side = Vector((1, 0, 0))
            side.normalize()
            norm = side.cross(tang).normalized()
            hw = half_widths[idx]
            # 6-vertex rounded ribbon cross section
            prof = [
                pt - side * hw,
                pt - side * (hw * 0.45) + norm * thick,
                pt + side * (hw * 0.45) + norm * thick,
                pt + side * hw,
                pt + side * (hw * 0.45) - norm * thick,
                pt - side * (hw * 0.45) - norm * thick,
            ]
            rings.append([bm.verts.new(p) for p in prof])
        for i in range(len(rings) - 1):
            for c in range(6):
                cn = (c + 1) % 6
                bm.faces.new((rings[i][c], rings[i][cn], rings[i + 1][cn], rings[i + 1][c]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])

    # Left & Right Bow Loops
    for side_sign in (-1.0, 1.0):
        pts, hws = [], []
        steps = 20
        for i in range(steps + 1):
            t = i / steps
            ang = t * math.pi * 2.0
            # Sculpted teardrop bow loop extending horizontally from knot
            lx = side_sign * (0.095 * math.sin(t * math.pi) ** 0.85)
            ly = -0.028 * math.sin(t * math.pi) - 0.018 * math.sin(t * math.pi * 2.0) * 0.4
            lz = 0.044 * math.sin(ang) * (0.55 + 0.45 * math.sin(t * math.pi))
            pts.append(knot_center + Vector((lx, ly, lz)))
            hws.append(0.012 + 0.022 * math.sin(t * math.pi))
        add_ribbon_strip(pts, hws, thick=0.0045, normal_hint=Vector((0, -1, 0.25)))

    # Two flowing ribbon tails draping downward over skirt
    for idx_t, side_sign in enumerate((-1.0, 1.0)):
        pts, hws = [], []
        length = 0.34 if idx_t == 0 else 0.42
        steps = 18
        for i in range(steps + 1):
            t = i / steps
            tx = side_sign * (0.025 + 0.085 * t + 0.018 * math.sin(t * 5.0))
            ty = -0.022 - 0.145 * (t ** 1.15) - 0.014 * math.sin(t * 6.0)
            tz = -length * t
            pts.append(knot_center + Vector((tx, ty, tz)))
            hws.append(0.014 + 0.018 * (t ** 0.7))
        add_ribbon_strip(pts, hws, thick=0.004, normal_hint=Vector((0, -1, 0.15)))

    mesh_bow = bpy.data.meshes.new("Sash_Bow")
    bm.to_mesh(mesh_bow)
    bm.free()
    bow = bpy.data.objects.new("Sash_Bow", mesh_bow)
    bpy.context.collection.objects.link(bow)
    finalize_mesh(bow, mat=mat_sash)

    # Add 'Untie' shape key to Sash_Bow (spreads bow loops & sweeps tails outward gracefully)
    bow.shape_key_add(name="Basis", from_mix=False)
    sk_bow = bow.shape_key_add(name="Untie", from_mix=False)
    for i, vert in enumerate(bow.data.vertices):
        co = vert.co
        rel = co - knot_center
        sx = 1.0 if rel.x >= 0 else -1.0
        # Spread horizontally and lift slightly forward into breeze
        drop = max(0.0, -rel.z)
        dx = sx * (0.045 * (1.0 - math.exp(-abs(rel.x) * 10.0)) + 0.095 * drop)
        dy = -0.048 - 0.085 * drop
        dz = 0.025 * abs(rel.x) + 0.055 * (drop ** 1.3)
        sk_bow.data[i].co = co + Vector((dx, dy, dz))

    return sash, bow


def build_drape_jacket(name, mat_jacket, mat_brass, z_bot=1.01, z_top=1.41, add_open_key=True, flare_skirt=False):
    """Tailored Korean bouclé cropped cape-jacket or longline flared coat with 'Open' shape key."""
    n_u = 44  # Open along front centerline (-pi/2) with chic atelier lapel reveal
    n_v = 26 if flare_skirt else 22
    rings_out, rings_in = [], []
    thickness = 0.011

    gap = 0.24 if not flare_skirt else 0.28  # Clean tailored V-front reveal with zero bodice intersection
    th_start = -math.pi / 2.0 + gap
    th_end = 1.5 * math.pi - gap

    for r in range(n_v):
        v = r / (n_v - 1)  # 0 = hem, 1 = collar/shoulders
        z = z_bot + (z_top - z_bot) * v
        ro, ri = [], []
        for s in range(n_u):
            u = s / (n_u - 1)
            th = th_start + (th_end - th_start) * u
            base = torso_radius(min(1.40, max(0.84, z)), th)
            nd = Vector((base.x, base.y, 0.0))
            if nd.length > 1e-5:
                nd.normalize()
            else:
                nd = Vector((1, 0, 0))

            edge_dist = min(u, 1.0 - u)
            lapel_bump = 0.012 * math.exp(-(edge_dist / 0.10) ** 2)
            v_notch = max(0.0, 1.0 - edge_dist * 4.5) * (v ** 1.5)
            z_adj = z - 0.048 * v_notch

            if flare_skirt and z < 0.98:
                # Smoothly flare coat cleanly OUTSIDE the pleated Dress_Skirt (zero Z-clipping!)
                down = (0.975 - z) / (0.975 - 0.255)
                flare_curve = max(0.0, down) ** 1.15
                coat_rx = 0.178 + 0.345 * flare_curve
                coat_ry = 0.145 + 0.310 * flare_curve
                soft_fold = 0.012 * math.sin(10.0 * th) * (max(0.0, down) ** 1.2)
                p_out = Vector((
                    math.cos(th) * (coat_rx + soft_fold),
                    math.sin(th) * (coat_ry + soft_fold),
                    z_adj,
                ))
                p_in = p_out - nd * thickness
            else:
                # Tailored Korean cropped bouclé silhouette: crisp sculpted shoulder, generous bust clearance
                shoulder_env = math.exp(-((v - 0.85) / 0.18) ** 2) * (abs(math.cos(th)) ** 1.15)
                waist_taper = (1.0 - v) ** 1.3 * 0.022
                collar_roll = 0.014 * (v ** 3.0)
                # Extra front chest clearance so Dress_Bodice NEVER pokes through inner lapel
                front_clear = 0.016 * max(0.0, -math.sin(th))
                out_off = 0.032 + shoulder_env * 0.038 + waist_taper + collar_roll + lapel_bump + front_clear
                p_out = Vector((base.x, base.y, z_adj)) + nd * out_off
                p_in = p_out - nd * thickness
            ro.append(p_out)
            ri.append(p_in)
        rings_out.append(ro)
        rings_in.append(ri)

    jacket = build_thick_shell(name, rings_out, rings_in, mat=mat_jacket, closed_u=False)

    if add_open_key:
        jacket.shape_key_add(name="Basis", from_mix=False)
        sk_open = jacket.shape_key_add(name="Open", from_mix=False)
        for i, vert in enumerate(jacket.data.vertices):
            co = vert.co
            front = max(0.0, -co.y / max(0.08, math.hypot(co.x, co.y)))
            side_sign = 1.0 if co.x >= 0 else -1.0
            height_weight = max(0.25, 1.0 - (co.z - z_bot) / max(0.1, z_top - z_bot) * 0.55)
            part_x = side_sign * (0.145 * (front ** 1.1) * height_weight + 0.035 * height_weight)
            part_y = 0.055 * (front ** 1.3) * height_weight
            part_z = 0.014 * front
            sk_open.data[i].co = co + Vector((part_x, part_y, part_z))

    # Place 4 brushed-gold couture dome buttons cleanly ON the outer front right placket (using exact outer ring coords!)
    if add_open_key:
        bm_b = bmesh.new()
        for row_idx in (3, 7, 11, 15):
            pt_surface = rings_out[row_idx][2]
            nd = Vector((pt_surface.x, pt_surface.y, 0.0)).normalized()
            pos = pt_surface + nd * 0.007
            bmesh.ops.create_uvsphere(
                bm_b, u_segments=12, v_segments=8, radius=0.0095,
                matrix=Matrix.Translation(pos) @ Matrix.Scale(0.50, 4, (0, 1, 0))
            )
        mesh_b = bpy.data.meshes.new("Jacket_Buttons")
        bm_b.to_mesh(mesh_b)
        bm_b.free()
        obj_b = bpy.data.objects.new("Jacket_Buttons", mesh_b)
        bpy.context.collection.objects.link(obj_b)
        finalize_mesh(obj_b, mat=mat_brass)
        obj_b.parent = jacket

    return jacket


def build_boutique_bag(mat_leather, mat_brass):
    """Sculpted structured mini leather handbag with brass clasp & top arch handle at right hip."""
    bm = bmesh.new()
    # Structured trapezoid handbag body (sculpted smoothly via lofted rounded rectangles)
    def rounded_rect_ring(w, d, z, r_corner=0.018, n_per_corner=4):
        pts = []
        hw, hd = w * 0.5 - r_corner, d * 0.5 - r_corner
        corners = [(hw, hd, 0), (-hw, hd, math.pi * 0.5), (-hw, -hd, math.pi), (hw, -hd, math.pi * 1.5)]
        for cx, cy, a0 in corners:
            for k in range(n_per_corner):
                a = a0 + (math.pi * 0.5) * (k / n_per_corner)
                pts.append(Vector((cx + r_corner * math.cos(a), cy + r_corner * math.sin(a), z)))
        return pts

    specs = [
        (0.20, 0.088, 0.000, 0.018),
        (0.215, 0.098, 0.020, 0.020),
        (0.212, 0.096, 0.075, 0.020),
        (0.196, 0.084, 0.135, 0.018),
        (0.184, 0.074, 0.165, 0.015),
    ]
    rings = [[bm.verts.new(p) for p in rounded_rect_ring(*sp)] for sp in specs]
    n_seg = len(rings[0])
    for i in range(len(rings) - 1):
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    # Bottom & top caps
    cb = bm.verts.new((0, 0, 0.0))
    ct = bm.verts.new((0, 0, 0.165))
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        bm.faces.new((rings[0][sn], rings[0][s], cb))
        bm.faces.new((rings[-1][s], rings[-1][sn], ct))

    # Front envelope flap overlapping front face (-Y)
    flap_m = Matrix.Translation((0.0, -0.044, 0.122)) @ Matrix.Rotation(math.radians(8), 4, 'X')
    bmesh.ops.create_cube(bm, size=1.0, matrix=flap_m @ Matrix.Diagonal((0.188, 0.016, 0.088, 1.0)))
    bmesh.ops.bevel(bm, geom=list(bm.edges[-12:]), offset=0.006, segments=2, affect='EDGES')

    # Sculpted curved top arch handle
    handle_pts = []
    for i in range(19):
        t = i / 18.0
        ang = math.pi * t
        hx = 0.062 * math.cos(ang)
        hz = 0.162 + 0.076 * math.sin(ang)
        hy = 0.0
        handle_pts.append(Vector((hx, hy, hz)))
    prev_hr = None
    for idx, pt in enumerate(handle_pts):
        tang = (handle_pts[min(18, idx + 1)] - handle_pts[max(0, idx - 1)]).normalized()
        up_ref = Vector((0, 1, 0))
        side = tang.cross(up_ref).normalized()
        ring = []
        for cs in range(10):
            ca = 2.0 * math.pi * cs / 10
            p = pt + side * (0.0075 * math.cos(ca)) + up_ref * (0.0065 * math.sin(ca))
            ring.append(bm.verts.new(p))
        if prev_hr is not None:
            for cs in range(10):
                csn = (cs + 1) % 10
                bm.faces.new((prev_hr[cs], prev_hr[csn], ring[csn], ring[cs]))
        prev_hr = ring

    mesh_bag = bpy.data.meshes.new("Boutique_Bag")
    bm.to_mesh(mesh_bag)
    bm.free()
    bag = bpy.data.objects.new("Boutique_Bag", mesh_bag)
    bpy.context.collection.objects.link(bag)
    finalize_mesh(bag, mat=mat_leather)

    # Brass turn-lock clasp & handle D-rings as child
    bm_c = bmesh.new()
    bmesh.ops.create_cube(
        bm_c, size=1.0,
        matrix=Matrix.Translation((0.0, -0.055, 0.086)) @ Matrix.Diagonal((0.032, 0.010, 0.022, 1.0))
    )
    bmesh.ops.create_uvsphere(
        bm_c, u_segments=12, v_segments=8, radius=0.007,
        matrix=Matrix.Translation((0.0, -0.062, 0.086)) @ Matrix.Scale(1.6, 4, (1, 0, 0))
    )
    for sx in (-0.062, 0.062):
        bmesh.ops.create_uvsphere(
            bm_c, u_segments=12, v_segments=8, radius=0.010,
            matrix=Matrix.Translation((sx, 0.0, 0.166))
        )
    mesh_c = bpy.data.meshes.new("Bag_Hardware")
    bm_c.to_mesh(mesh_c)
    bm_c.free()
    hw = bpy.data.objects.new("Bag_Hardware", mesh_c)
    bpy.context.collection.objects.link(hw)
    finalize_mesh(hw, mat=mat_brass)
    hw.parent = bag

    # Place gracefully at right hip, angled slightly forward
    bag.location = (0.37, -0.10, 0.64)
    bag.rotation_euler = Euler((math.radians(6), math.radians(-10), math.radians(-22)), 'XYZ')
    return bag


def build_variant_clutch(mat_leather, mat_brass):
    """Alternate sleek quilted evening clutch with brass bar clasp (swappable in Customizer)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.24, 0.052, 0.118, 1.0)))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.014, segments=3, affect='EDGES')
    mesh_cl = bpy.data.meshes.new("Variant_Clutch")
    bm.to_mesh(mesh_cl)
    bm.free()
    clutch = bpy.data.objects.new("Variant_Clutch", mesh_cl)
    bpy.context.collection.objects.link(clutch)
    finalize_mesh(clutch, mat=mat_leather)

    bm_b = bmesh.new()
    bmesh.ops.create_cube(
        bm_b, size=1.0,
        matrix=Matrix.Translation((0.0, -0.028, 0.054)) @ Matrix.Diagonal((0.18, 0.008, 0.012, 1.0))
    )
    mesh_b = bpy.data.meshes.new("Clutch_Bar")
    bm_b.to_mesh(mesh_b)
    bm_b.free()
    bar = bpy.data.objects.new("Clutch_Bar", mesh_b)
    bpy.context.collection.objects.link(bar)
    finalize_mesh(bar, mat=mat_brass)
    bar.parent = clutch

    clutch.location = (0.45, -0.14, 0.74)
    clutch.rotation_euler = Euler((math.radians(8), math.radians(-14), math.radians(-20)), 'XYZ')
    return clutch


def build_accessory_set(mat_pearl, mat_brass):
    """Sculpted camellia flower brooch on left lapel + pearl teardrop necklace pendant."""
    bm_pearl = bmesh.new()
    bm_gold = bmesh.new()

    # Camellia brooch on left lapel (signature Rosie's Korean tweed detail)
    brooch_pos = Vector((-0.115, -0.155, 1.295))
    brooch_rot = Euler((math.radians(-18), math.radians(24), math.radians(15)), 'XYZ').to_matrix().to_4x4()
    brooch_m = Matrix.Translation(brooch_pos) @ brooch_rot

    # Two concentric petal rings
    for layer_i, (n_pet, r_ring, p_scale, z_off) in enumerate([(8, 0.022, 0.015, 0.0), (6, 0.012, 0.011, -0.005)]):
        for k in range(n_pet):
            a = 2.0 * math.pi * k / n_pet + layer_i * 0.4
            local_p = Vector((r_ring * math.cos(a), z_off - 0.004, r_ring * math.sin(a)))
            pm = brooch_m @ Matrix.Translation(local_p) @ Matrix.Diagonal((p_scale, 0.0045, p_scale * 1.15, 1.0))
            bmesh.ops.create_uvsphere(bm_pearl, u_segments=10, v_segments=8, radius=1.0, matrix=pm)

    # Gold pistil bead at center of brooch
    bmesh.ops.create_uvsphere(bm_gold, u_segments=12, v_segments=8, radius=0.0085,
                              matrix=brooch_m @ Matrix.Translation((0, -0.009, 0)))

    # Delicate gold necklace collar curving around mannequin neck + teardrop pearl pendant
    neck_pts = []
    for i in range(25):
        t = i / 24.0
        th = -math.pi * 0.5 + (t - 0.5) * math.pi * 1.35
        z = 1.405 - 0.055 * (math.cos((t - 0.5) * math.pi) ** 1.4)
        base = torso_radius(z, th)
        nd = Vector((base.x, base.y, 0.0)).normalized()
        neck_pts.append(base + nd * 0.010)
    prev_r = None
    for idx, pt in enumerate(neck_pts):
        tang = (neck_pts[min(24, idx + 1)] - neck_pts[max(0, idx - 1)]).normalized()
        side = tang.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(tang).normalized()
        ring = [bm_gold.verts.new(pt + side * (0.0032 * math.cos(2 * math.pi * c / 6)) + up * (0.0032 * math.sin(2 * math.pi * c / 6))) for c in range(6)]
        if prev_r is not None:
            for c in range(6):
                cn = (c + 1) % 6
                bm_gold.faces.new((prev_r[c], prev_r[cn], ring[cn], ring[c]))
        prev_r = ring

    # Teardrop pearl pendant at bottom center of chain
    pendant_p = neck_pts[12] + Vector((0, -0.012, -0.022))
    bmesh.ops.create_uvsphere(
        bm_pearl, u_segments=14, v_segments=10, radius=0.011,
        matrix=Matrix.Translation(pendant_p) @ Matrix.Scale(1.35, 4, (0, 0, 1))
    )
    bmesh.ops.create_uvsphere(
        bm_gold, u_segments=10, v_segments=8, radius=0.0055,
        matrix=Matrix.Translation(pendant_p + Vector((0, 0, 0.015)))
    )

    m_p = bpy.data.meshes.new("Accessory_Set")
    bm_pearl.to_mesh(m_p)
    bm_pearl.free()
    acc = bpy.data.objects.new("Accessory_Set", m_p)
    bpy.context.collection.objects.link(acc)
    finalize_mesh(acc, mat=mat_pearl)

    m_g = bpy.data.meshes.new("Accessory_Gold")
    bm_gold.to_mesh(m_g)
    bm_gold.free()
    acc_g = bpy.data.objects.new("Accessory_Gold", m_g)
    bpy.context.collection.objects.link(acc_g)
    finalize_mesh(acc_g, mat=mat_brass)
    acc_g.parent = acc
    return acc


def build_swing_tag(mat_tag, mat_brass):
    """Ivory cotton garment hangtag on a silk cord with exact planar 0..1 UVs for Three.js crest texture."""
    # Exact clean card slab (front face faces -Y in Blender -> +Z in Three.js)
    hw, hh, hd = 0.044, 0.072, 0.0024
    # Front quad (facing -Y) with clean 0..1 UVs
    verts = [
        Vector((-hw, -hd, -hh)), Vector((hw, -hd, -hh)), Vector((hw, -hd, hh)), Vector((-hw, -hd, hh)),
        Vector((-hw,  hd, -hh)), Vector((hw,  hd, -hh)), Vector((hw,  hd, hh)), Vector((-hw,  hd, hh)),
    ]
    # Note: In Blender -Y front, +X is right when looking from -Y toward +Y!
    # Wait: Looking from -Y toward origin (+Y): +X is to the RIGHT, +Z is UP.
    # So bottom-left is (-hw, -hd, -hh) -> UV (0, 0), bottom-right is (+hw, -hd, -hh) -> UV (1, 0),
    # top-right is (+hw, -hd, +hh) -> UV (1, 1), top-left is (-hw, -hd, +hh) -> UV (0, 1).
    faces = [
        (0, 1, 2, 3),  # front (-Y)
        (5, 4, 7, 6),  # back (+Y)
        (4, 0, 3, 7),  # left
        (1, 5, 6, 2),  # right
        (3, 2, 6, 7),  # top
        (4, 5, 1, 0),  # bottom
    ]
    mesh = bpy.data.meshes.new("Swing_Tag")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="UVMap")
    # Assign exact upright UVs to front & back faces
    face_uvs = {
        0: [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        1: [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
    }
    for f_idx, poly in enumerate(mesh.polygons):
        uvs_f = face_uvs.get(f_idx, [(0.02, 0.02)] * 4)
        for k, li in enumerate(poly.loop_indices):
            uv_layer.data[li].uv = uvs_f[k]

    tag = bpy.data.objects.new("Swing_Tag", mesh)
    bpy.context.collection.objects.link(tag)
    finalize_mesh(tag, mat=mat_tag, smooth=False, add_uv=False)

    # Brass eyelet grommet + curved silk cord up to the waist sash
    bm_c = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm_c, u_segments=12, v_segments=8, radius=0.007,
        matrix=Matrix.Translation((0.0, 0.0, hh - 0.015)) @ Matrix.Scale(0.5, 4, (0, 1, 0))
    )
    cord_pts = [
        Vector((0.0, 0.0, hh - 0.014)),
        Vector((0.015, 0.008, hh + 0.045)),
        Vector((0.042, 0.022, hh + 0.115)),
        Vector((0.068, 0.036, hh + 0.165)),
    ]
    prev_cr = None
    for idx, pt in enumerate(cord_pts):
        ring = [bm_c.verts.new(pt + Vector((0.0022 * math.cos(2 * math.pi * c / 6), 0.0022 * math.sin(2 * math.pi * c / 6), 0))) for c in range(6)]
        if prev_cr is not None:
            for c in range(6):
                cn = (c + 1) % 6
                bm_c.faces.new((prev_cr[c], prev_cr[cn], ring[cn], ring[c]))
        prev_cr = ring

    m_c = bpy.data.meshes.new("Swing_Tag_Cord")
    bm_c.to_mesh(m_c)
    bm_c.free()
    cord = bpy.data.objects.new("Swing_Tag_Cord", m_c)
    bpy.context.collection.objects.link(cord)
    finalize_mesh(cord, mat=mat_brass)
    cord.parent = tag

    # Position visibly on front-left waist/hip so RB crest reads cleanly!
    tag.location = (-0.235, -0.185, 0.805)
    tag.rotation_euler = Euler((math.radians(6), math.radians(10), math.radians(14)), 'XYZ')
    return tag


def build_scene():
    clear_scene()

    # Luxury calibrated materials
    mat_linen = make_mat("Atelier_Linen", "#EBE2D6", roughness=0.84, metallic=0.0, sheen=0.18)
    mat_brass = make_mat("Brushed_Brass", "#C8A35A", roughness=0.26, metallic=0.92)
    mat_walnut = make_mat("Turned_Walnut", "#462C20", roughness=0.38, metallic=0.0, coat=0.25)
    mat_dress = make_mat("Bordeaux_Silk", "#69172E", roughness=0.42, metallic=0.04, sheen=0.28, double_sided=True)
    mat_sash = make_mat("Blush_Satin", "#D89AA9", roughness=0.32, metallic=0.05, sheen=0.35, double_sided=True)
    mat_jacket = make_mat("Ivory_Boucle", "#F3ECE3", roughness=0.72, metallic=0.0, sheen=0.22, double_sided=True)
    mat_leather = make_mat("Espresso_Leather", "#3A2020", roughness=0.34, metallic=0.05, coat=0.35)
    mat_pearl = make_mat("Lustre_Pearl", "#FAF4EB", roughness=0.14, metallic=0.08, coat=0.75)
    mat_tag = make_mat("Cotton_Tag", "#FBF7F0", roughness=0.78, metallic=0.0)
    mat_tweed_var = make_mat("Camel_Tweed", "#A87951", roughness=0.72, metallic=0.0, sheen=0.22, double_sided=True)

    # Core ensemble parts
    build_atelier_stand(mat_linen, mat_brass, mat_walnut)
    build_dress_bodice(mat_dress, mat_pearl)
    build_pleated_skirt("Dress_Skirt", mat_dress, z_top=0.975, z_bot=0.255, flare=0.28, n_pleats=14, train=0.0, n_seg=96, n_rows=26)
    build_waist_sash_and_bow(mat_sash)
    build_drape_jacket("Drape_Jacket", mat_jacket, mat_brass, z_bot=1.02, z_top=1.41, add_open_key=True, flare_skirt=False)
    build_boutique_bag(mat_leather, mat_brass)
    build_accessory_set(mat_pearl, mat_brass)
    build_swing_tag(mat_tag, mat_brass)

    # Alternate styling variant meshes (toggled live in Three.js Customizer!)
    build_pleated_skirt("Variant_Gown_Skirt", mat_dress, z_top=0.975, z_bot=0.055, flare=0.38, n_pleats=20, train=0.14, n_seg=96, n_rows=28)
    build_drape_jacket("Variant_Tweed_Coat", mat_tweed_var, mat_brass, z_bot=0.36, z_top=1.41, add_open_key=False, flare_skirt=True)
    build_variant_clutch(mat_leather, mat_brass)

    # Explicitly reset EVERY shape key to 0.0 before glTF export (mandatory guardrail!)
    total_tris = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if obj.data.shape_keys:
            obj.active_shape_key_index = 0
            for sk in obj.data.shape_keys.key_blocks:
                sk.value = 0.0
        obj.data.calc_loop_triangles()
        total_tris += len(obj.data.loop_triangles)
        print(f"  Mesh {obj.name:24s} verts={len(obj.data.vertices):5d} tris={len(obj.data.loop_triangles):5d} keys={[k.name for k in obj.data.shape_keys.key_blocks] if obj.data.shape_keys else []}")

    print(f"TOTAL TRIS (incl. variants): {total_tris}")
    bpy.context.view_layer.update()

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    # Export Draco-compressed Y-up GLB
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        export_yup=True,
        export_apply=False,
        export_morph=True,
        export_morph_normal=True,
        export_materials="EXPORT",
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_position_quantization=12,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=10,
    )
    glb_kb = os.path.getsize(OUT_GLB) / 1024.0
    print(f"EXPORTED GLB: {OUT_GLB} ({glb_kb:.1f} KB)")

    # Beauty check render (hide variants, render studio three-quarter view in EEVEE)
    for vname in ("Variant_Gown_Skirt", "Variant_Tweed_Coat", "Variant_Clutch", "Clutch_Bar"):
        vo = bpy.data.objects.get(vname)
        if vo:
            vo.hide_render = True
            vo.hide_viewport = True

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 900
    scene.render.resolution_y = 1100
    scene.render.resolution_percentage = 100
    scene.render.filepath = OUT_RENDER
    scene.render.image_settings.file_format = "PNG"

    # Cool glacial studio backdrop matching Hero!
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_rgba("#C8D6D2")
        bg.inputs["Strength"].default_value = 0.85

    # Studio 3-point lighting
    def add_area(name, loc, rot_deg, energy, size, color="#FFFFFF"):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = hex_rgba(color)[:3]
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")

    add_area("KeyLight", (2.2, -2.6, 2.4), (58, 0, 38), 260, 2.2, "#FFF8F0")
    add_area("FillLight", (-2.6, -1.8, 1.6), (72, 0, -52), 110, 2.8, "#DCECF0")
    add_area("RimLight", (-1.0, 2.4, 2.5), (128, 0, -20), 190, 1.8, "#FFE9D6")

    cam_d = bpy.data.cameras.new("BeautyCam")
    cam_d.lens = 55
    cam = bpy.data.objects.new("BeautyCam", cam_d)
    bpy.context.collection.objects.link(cam)
    cam.location = (0.72, -3.15, 1.05)
    direction = Vector((0.02, 0.0, 0.88)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    bpy.ops.render.render(write_still=True)
    print(f"RENDERED BEAUTY CHECK: {OUT_RENDER}")


if __name__ == "__main__":
    build_scene()

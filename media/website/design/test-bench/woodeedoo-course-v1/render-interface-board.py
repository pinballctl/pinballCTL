"""Render the proposed board using the Blender 5.3 Python module.

Usage: python render-interface-board.py OUTPUT.png [--draft]
The model takes all fitted component coordinates from interface-board.py.
"""
import argparse
import math
import runpy
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

layout = runpy.run_path(str(Path(__file__).with_name("interface-board.py")))
point = layout["point"]


def material(name, color, roughness=0.42, metal=0):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    shader = result.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    return result


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def block(name, center, size, mat, bevel=0.15):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = finish(name, mat)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new("Rounded edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def cylinder(name, start, end, radius, mat):
    delta = Vector(end) - Vector(start)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=radius, depth=delta.length,
                                        location=Vector(start) + delta / 2)
    obj = finish(name, mat)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


def wire(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for entry, coordinate in zip(spline.points, points):
        entry.co = (*coordinate, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)


def mark(name, text, center, size, mat):
    bpy.ops.object.text_add(location=center)
    obj = finish(name, mat)
    obj.data.body = text
    obj.data.size = size
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"


def pad_position(pad, z=0):
    x, y = point(pad)
    return (x, -y, z)


def perforations(mask, copper, hole):
    """A continuous solder mask with an annular pad and recessed hole at each grid point."""
    step = layout["PITCH"] / 2
    resolution = 24
    vertices, faces, surfaces = [], [], []
    for column in layout["COLS"]:
        for row in range(1, 17):
            x, y, _ = pad_position(f"{column}{row}")
            first = len(vertices)
            for radius, z in ((None, 0), (0.82, 0), (0.46, 0), (0.46, -0.27)):
                for index in range(resolution):
                    theta = math.tau * index / resolution
                    dx, dy = math.cos(theta), math.sin(theta)
                    distance = step / max(abs(dx), abs(dy)) if radius is None else radius
                    vertices.append((x + distance * dx, y + distance * dy, z))
            for ring in range(3):
                for index in range(resolution):
                    outer = first + ring * resolution
                    following = (index + 1) % resolution
                    faces.append((outer + index, outer + following,
                                  outer + resolution + following, outer + resolution + index))
                    surfaces.append(ring)
    mesh = bpy.data.meshes.new("Isolated copper pad grid")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(obj)
    for mat in (mask, copper, hole):
        obj.data.materials.append(mat)
    for face, surface in zip(mesh.polygons, surfaces):
        face.material_index = surface


def resistor_bands(first, second, value, materials):
    start, end = Vector(first), Vector(second)
    axis = (end - start).normalized()
    cylinder("Blue resistor coating", start, end, 1.15, materials["blue"])
    for position, color in zip((0.18, 0.34, 0.50, 0.78), {
        "4.7k": ("yellow", "violet", "red", "gold"),
        "10k": ("brown", "black", "orange", "gold"),
        "330": ("orange", "orange", "brown", "gold"),
    }[value]):
        band = start.lerp(end, position)
        cylinder(f"{value} band", band - 0.16 * axis, band + 0.16 * axis, 1.16, materials[color])


def make_board():
    mask = material("Green solder mask", (0.021, 0.123, 0.043), 0.37)
    laminate = material("Green laminate edge", (0.18, 0.32, 0.11), 0.53)
    copper = material("Tinned annular pads", (0.46, 0.31, 0.17), 0.38, 0.72)
    solder = material("Solder and leads", (0.61, 0.65, 0.70), 0.29, 0.85)
    hole = material("Drilled recess", (0.012, 0.019, 0.011))
    nylon = material("White nylon", (0.72, 0.72, 0.67))
    black = material("Molded black plastic", (0.019, 0.023, 0.025))
    white = material("Component markings", (0.72, 0.75, 0.70))
    blue_board = material("Blue I²C PCB", (0.025, 0.115, 0.32))
    ceramic = material("Tan ceramic", (0.59, 0.32, 0.11))
    bands = {
        name: material(name, color)
        for name, color in {
            "blue": (0.019, 0.25, 0.51), "brown": (0.24, 0.077, 0.027),
            "black": (0.013, 0.013, 0.014), "orange": (0.91, 0.27, 0.025),
            "red": (0.64, 0.031, 0.023), "yellow": (0.91, 0.61, 0.03),
            "violet": (0.29, 0.064, 0.30), "gold": (0.56, 0.37, 0.09),
        }.items()
    }
    block("70 x 50 mm laminate", (35, -25, -0.95), (70, 50, 1.6), laminate, 0.16)
    perforations(mask, copper, hole)
    x0, y0, _ = pad_position("A1")
    x1, y1, _ = pad_position("X16")
    half_pitch = layout["PITCH"] / 2
    left, right, rear, front = x0 - half_pitch, x1 + half_pitch, y0 + half_pitch, y1 - half_pitch
    edges = ((0, left, -50, 0), (right, 70, -50, 0),
             (left, right, -50, front), (left, right, rear, 0))
    for x, xx, y, yy in edges:
        block("Solder mask margin", ((x + xx) / 2, (y + yy) / 2, -0.19),
              (xx - x, yy - y, 0.38), mask, 0)
    for x, y in ((3, -3), (67, -3), (3, -47), (67, -47)):
        cylinder("Nylon standoff", (x, y, -11.75), (x, y, -1.75), 2.35, nylon)
        cylinder("Nylon fastener", (x, y, 0), (x, y, 0.65), 1.65, nylon)

    def joint(ref, pad):
        x, y, _ = pad_position(pad)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8,
                                             location=(x, y, 0.035))
        obj = finish(f"{ref} solder joint at {pad}", solder)
        obj.scale = (0.63, 0.63, 0.21)
        for face in obj.data.polygons:
            face.use_smooth = True

    for index, (ref, value, a, b) in enumerate(layout["RESISTORS"]):
        x, y, _ = pad_position(a)
        xx, yy, _ = pad_position(b)
        for pad in (a, b):
            joint(ref, pad)
        if index < 10:
            wire(f"{ref} leads", [(x, y, 0), (x, y, 1.32), (xx, yy, 1.32), (xx, yy, 0)], 0.22, solder)
            middle = (y + yy) / 2
            resistor_bands((x, middle + 3.15, 1.32), (x, middle - 3.15, 1.32), value, bands)
        else:
            resistor_bands((x, y, 1.25), (x, y, 7.55), value, bands)
            cylinder(f"{ref} body lead at {a}", (x, y, 0), (x, y, 1.27), 0.24, solder)
            arch = [(x, y + (yy - y) * (1 - math.cos(t)) / 2, 8.30 + math.sin(t))
                    for t in (math.pi * step / 16 for step in range(17))]
            wire(f"{ref} return lead to {b}", [(x, y, 7.52), *arch, (xx, yy, 0)], 0.24, solder)
            cylinder(f"{ref} insulation", (xx, yy, 0.72), (xx, yy, 7.45), 0.41, black)
            mark(f"{ref} reference", ref, (x + (1.85 if ref == "R14" else -1.75), yy - 0.85, 0.02), 0.90, white)

    dip_center = (sum(point(pad)[0] for pad in ("C11", "I14")) / 2,
                  -sum(point(pad)[1] for pad in ("C11", "I14")) / 2)
    block("74AHCT125 DIP14", (*dip_center, 2.35), (18.8, 6.35, 3.0), black, 0.33)
    mark("DIP marking", "74AHCT125", (*dip_center, 3.87), 1.15, white)
    cylinder("Pin one indicator", (dip_center[0] - 7.8, dip_center[1] - 1.75, 3.84),
             (dip_center[0] - 7.8, dip_center[1] - 1.75, 3.90), 0.30, white)
    for pin, pad in layout["U1"].items():
        x, y, _ = pad_position(pad)
        inward = math.copysign(1.2, dip_center[1] - y)
        joint("U1", pad)
        wire(f"U1 pin {pin}", [(x, y, 0), (x, y, 1.12), (x, y + inward, 1.85)], 0.23, solder)

    x, y, _ = pad_position("N10")
    xx, yy, _ = pad_position("S14")
    module_center = ((x + xx) / 2, (y + yy) / 2)
    block("Bidirectional I²C module", (*module_center, 2.72), (15, 13, 1.3), blue_board)
    mark("I²C module marking", "I²C", (*module_center, 3.38), 0.79, white)
    for pin, pad in layout["U2"].items():
        x, y, _ = pad_position(pad)
        joint("U2", pad)
        cylinder(f"U2 pin {pin}", (x, y, 0), (x, y, 3.58), 0.31, solder)
    for offset in (-4.5, -1.5, 1.5, 4.5):
        block("Level shifter transistor", (module_center[0] + offset, module_center[1] + 2.34, 3.68),
              (1.32, 1.92, 0.62), black)
        for terminal in (-0.44, 0.44):
            block("Chip termination", (module_center[0] + offset + terminal, module_center[1] - 2.40, 3.48),
                  (0.32, 0.64, 0.24), solder, 0.04)

    for ref, _, positive, negative in layout["CAPS"]:
        x, y, _ = pad_position(positive)
        xx, _, _ = pad_position(negative)
        center = (x + xx) / 2
        for pad in (positive, negative):
            joint(ref, pad)
        if ref == "C1":
            for xpos in (x, xx):
                cylinder("Ceramic capacitor lead", (xpos, y, 0), (xpos, y, 1.6), 0.20, solder)
            block("100 nF ceramic capacitor", (center, y, 2.11), (3.84, 1.4, 1.95), ceramic, 0.42)
            continue
        cylinder(ref, (center, y, 0.1), (center, y, 15.6), 4.9, black)
        cylinder(f"{ref} aluminium top", (center, y, 15.6), (center, y, 15.94), 4.72, solder)
        for angle in (math.pi / 4, 3 * math.pi / 4):
            dx, dy = 3.5 * math.cos(angle), 3.5 * math.sin(angle)
            wire(f"{ref} vent detail", [(center - dx, y - dy, 15.95), (center + dx, y + dy, 15.95)], 0.045, hole)
        mark(f"{ref} polarity", "−", (xx + 3.1, y - 3.75, 0.02), 1.0, white)


def render(output, draft):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    layout["validate"]()
    make_board()
    bench = material("Warm light worktop", (0.45, 0.40, 0.34), 0.83)
    block("Studio worktop", (35, -25, -12.6), (460, 460, 1.7), bench, 0)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Studio ambient")
    scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.33
    for location, watts, size in (((-30, -30, 115), 240000, 95),
                                  ((95, -25, 84), 130000, 100),
                                  ((46, 40, 75), 185000, 78)):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.data.energy = watts
        light.data.shape = "DISK"
        light.data.size = size
        light.rotation_euler = (Vector((35, -25, 2)) - light.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add(location=(-68, -115, 145))
    camera = bpy.context.object
    target = Vector((35, -25, 2.8))
    # Keep the board's left-to-right axis horizontal while retaining an oblique view down its rows.
    orientation = target - camera.location
    rotation = orientation.to_track_quat("-Z", "Y")
    across = rotation.inverted() @ Vector((1, 0, 0))
    camera.rotation_euler = (rotation @ Quaternion((0, 0, 1), math.atan2(across.y, across.x))).to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 90
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12 if draft else 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1250
    scene.render.resolution_percentage = 50 if draft else 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output.resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    render(args.output, args.draft)

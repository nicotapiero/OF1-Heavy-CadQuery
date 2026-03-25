"""
OpenFrame1 Heavy - CadQuery Translation
Original: OpenSCAD by Ayung CastrO

FIXES IN THIS VERSION (v2):
- Backplate cutout: minkowski expansion (+2 XY, +1 Z) was applied to dimensions
  but the translation was NOT shifted to compensate, causing the cutout to be
  offset by 1mm extra on the +X and +Y sides (right wall and top wall 1mm thinner).
  Fix: translate offset changed from (3, 3, ...) to (2, 2, ...) so the 1mm
  expansion is absorbed symmetrically — 2mm wall on all four sides (matching OpenSCAD).

PREVIOUSLY FIXED (v1):
- Thru-hole 2: standalone uses x=263.5, but the cutout difference uses x=233.6.
  Fixed: both set to 263.5 to match the physical post.
  *** PLEASE VERIFY this was intentional in the original design. ***

Units: mm
"""

import cadquery as cq

# ===========================================================================
# Parameters
# ===========================================================================

case_dims        = (360.7, 165, 22.225)
deepest_cutout   = (342.7, 151, 17.3)
pcb_cutout_dims  = (350, 157.5, 17.3)
backplate_cutout = (354.7, 159, 17.3)
pico_cutout      = (43, 68, 17.3)

button_radius      = 10.32
button_height      = 9
button_hole_height = 10
button_hole_radius = 11
mx_hole            = 14

usb_c = (5.8, 11, 2.6)

thruhole_height    = 13
thruhole_radius    = 3
pcbhole_height     = 7
pcbhole_radius     = 5
screwhole_height   = 11
screwhole_radius   = 1.65
pcb_screwhole_radius = 1.025

# ===========================================================================
# Helper: hollow cylinder (annular post)
# ===========================================================================

def annular_post(outer_r, inner_r, outer_h, inner_h):
    outer = cq.Workplane("XY").circle(outer_r).extrude(outer_h)
    inner = cq.Workplane("XY").circle(inner_r).extrude(inner_h)
    return outer.cut(inner)

# ===========================================================================
# Case Body
# ===========================================================================

_box = cq.Workplane("XY").box(case_dims[0], case_dims[1], case_dims[2], centered=False)

_s1 = _box.edges(
    cq.selectors.AndSelector(
        cq.selectors.DirectionMinMaxSelector(cq.Vector(0, 0, 1), True),
        cq.selectors.ParallelDirSelector(cq.Vector(1, 0, 0))
    )
).chamfer(1.5)
_s2 = _s1.edges(
    cq.selectors.AndSelector(
        cq.selectors.DirectionMinMaxSelector(cq.Vector(0, 0, 1), True),
        cq.selectors.ParallelDirSelector(cq.Vector(0, 1, 0))
    )
).chamfer(1.5)
_s3 = _s2.edges(
    cq.selectors.AndSelector(
        cq.selectors.DirectionMinMaxSelector(cq.Vector(0, 0, 1), False),
        cq.selectors.ParallelDirSelector(cq.Vector(1, 0, 0))
    )
).chamfer(1.0)
_s4 = _s3.edges(
    cq.selectors.AndSelector(
        cq.selectors.DirectionMinMaxSelector(cq.Vector(0, 0, 1), False),
        cq.selectors.ParallelDirSelector(cq.Vector(0, 1, 0))
    )
).chamfer(1.0)

case_body = _s4.edges("|Z").fillet(1.5)

# ===========================================================================
# Internal cutouts
# ===========================================================================

# Deepest internal hollow
deepest = (
    cq.Workplane("XY")
    .transformed(offset=(8.5, 7, -6.05))
    .box(deepest_cutout[0], deepest_cutout[1], deepest_cutout[2], centered=False)
)

# PCB shelf cutout
pcb_shelf = (
    cq.Workplane("XY")
    .transformed(offset=(5.5, 4.5, -9.55))
    .box(pcb_cutout_dims[0], pcb_cutout_dims[1], pcb_cutout_dims[2], centered=False)
)

# Backplate cutout — minkowski(cube, cylinder(1, center=true)) equivalent:
#   XY dims grow by 2mm (1mm each side), Z grows by 1mm (0.5mm each side).
#   To keep walls symmetric, offset shifts by -1 in X and Y (from 3 → 2).
#   Wall thickness = case - offset - expanded_dim = 360.7 - 2 - 356.7 = 2mm all sides ✅
#   Top face: -16.7 + 18.3 = 1.6mm from case bottom ✅ (correct backplate lip)
bp_x = backplate_cutout[0] + 2   # 356.7
bp_y = backplate_cutout[1] + 2   # 161.0
bp_z = backplate_cutout[2] + 1   # 18.3
backplate = (
    cq.Workplane("XY")
    .transformed(offset=(2, 2, -16.7))  # FIX v2: was (3, 3, -16.7) — corrected for symmetric walls
    .box(bp_x, bp_y, bp_z, centered=False)
    .edges("|Z")
    .fillet(1.0)
)

# Pico cutout
pico = (
    cq.Workplane("XY")
    .transformed(offset=(282, 90, 0))
    .box(pico_cutout[0], pico_cutout[1], pico_cutout[2], centered=False)
)

# USB-C connector port (racetrack slot through front wall)
_usb_r   = usb_c[2] / 2   # 1.3 mm
_usb_len = 13
_usb_y0  = -2

_slot_box = cq.Solid.makeBox(
    usb_c[0], _usb_len, usb_c[2],
    pnt=cq.Vector(181.45 - usb_c[0]/2, _usb_y0, 9.2 - _usb_r)
)
_slot_cyl_l = cq.Solid.makeCylinder(
    _usb_r, _usb_len,
    pnt=cq.Vector(181.45 - usb_c[0]/2, _usb_y0, 9.2),
    dir=cq.Vector(0, 1, 0)
)
_slot_cyl_r = cq.Solid.makeCylinder(
    _usb_r, _usb_len,
    pnt=cq.Vector(181.45 + usb_c[0]/2, _usb_y0, 9.2),
    dir=cq.Vector(0, 1, 0)
)
usb_c_slot = (
    cq.Workplane("XY")
    .add(_slot_box)
    .add(_slot_cyl_l)
    .add(_slot_cyl_r)
    .combine()
)

# USB-C PCB cutout
usb_pcb = (
    cq.Workplane("XY")
    .box(19, 5, 11, centered=True)
    .translate((181.5, 6.5, 5.75))
)

# USB-C indent (recessed pocket on outside face)
usb_indent = (
    cq.Workplane("XY")
    .transformed(offset=(181.45, 0, 9.2))
    .box(16, 4, 10, centered=True)
    .edges("|Y")
    .fillet(1.0)
)

# ===========================================================================
# Button cutouts (20 buttons: MX square hole + round button hole above)
# ===========================================================================

button_positions = [
    (340,   67.1),
    (314.8, 50.9),
    (286.4, 48.05),
    (260,   59.9),
    (253,   127),
    (230.1, 142.7),
    (180.5, 60),
    (131,   142.8),
    (131,   111.5),
    (108,   127),
    (108,   96),
    (85.5,  111.5),
    (101,   59.5),
    (101,   32),
    (74.6,  47.5),
    (74.6,  20),
    (46.2,  50.5),
    (46.2,  23),
    (19.8,  66.5),
    (19.8,  39),
]

def button_cutout(x, y, z_base=7):
    mx = (
        cq.Workplane("XY")
        .transformed(offset=(x, y, z_base + 4))
        .rect(mx_hole, mx_hole)
        .extrude(4)
    )
    btn = (
        cq.Workplane("XY")
        .transformed(offset=(x, y, z_base + 5.75))
        .circle(button_hole_radius)
        .extrude(button_hole_height)
    )
    return mx.union(btn)

all_buttons = button_cutout(*button_positions[0])
for pos in button_positions[1:]:
    all_buttons = all_buttons.union(button_cutout(*pos))

# ===========================================================================
# Screw / mounting hole cutouts
# ===========================================================================

pcb_screwholes = [
    (348.3, 132.3, 7.75),
    (260.3, 144.3, 7.75),
    (209.3,  37.3, 7.75),
    (146.3, 104.3, 7.75),
    ( 44.3, 125.3, 7.75),
]

backplate_screwholes = [
    (342.5, 121.6, 1.6),
    (263.5,  27.5, 1.6),   # FIXED v1: was 233.6 in cutout, unified to 263.5
    (192.5, 138.5, 1.6),
    (144.5,  49.5, 1.6),
    ( 52.5, 136.5, 1.6),
    ( 60.5,  32.5, 1.6),
]

def screw_hole_cut(x, y, z, radius, height):
    return (
        cq.Workplane("XY")
        .transformed(offset=(x, y, z))
        .circle(radius)
        .extrude(height)
    )

all_screw_cuts = screw_hole_cut(*pcb_screwholes[0], pcb_screwhole_radius, screwhole_height)
for h in pcb_screwholes[1:]:
    all_screw_cuts = all_screw_cuts.union(
        screw_hole_cut(*h, pcb_screwhole_radius, screwhole_height)
    )
for h in backplate_screwholes:
    all_screw_cuts = all_screw_cuts.union(
        screw_hole_cut(*h, screwhole_radius, screwhole_height)
    )

# ===========================================================================
# Apply all cutouts to the case
# ===========================================================================

case_final = (
    case_body
    .cut(deepest)
    .cut(pcb_shelf)
    .cut(backplate)
    .cut(pico)
    .cut(usb_c_slot)
    .cut(usb_pcb)
    .cut(usb_indent)
    .cut(all_buttons)
    .cut(all_screw_cuts)
)

# ===========================================================================
# PCB Support Pads
# ===========================================================================

# ===========================================================================
# PCB Support Pads (Anchored to PCB Shelf Corners - Slot Removed)
# ===========================================================================

# Derived Shelf Boundaries from pcb_cutout_dims and shelf offset
s_x_min = 5.5
s_y_min = 4.5
s_x_max = s_x_min + 350    # 355.5
s_y_max = s_y_min + 157.5  # 162.0
s_z_mid = 7.75 + 2.5       # Center of the 5mm thick pad

# Directions when looking at back head-on

# Support 1: Top-Left
s1_w, s1_h = 30.5, 60.5
support1 = (
    cq.Workplane("XY")
    .transformed(offset=(s_x_max - (s1_w/2), s_y_max - (s1_h/2), s_z_mid))
    .box(s1_w, s1_h, 5, centered=True)
    .cut(screw_hole_cut(348.3, 132.3, 7.75, pcb_screwhole_radius, screwhole_height))
    .cut(screw_hole_cut(342.5, 121.6, 1.6,  screwhole_radius, screwhole_height))
)

# Support 2: Bottom-Left
s2_w, s2_h = 30, 30
support2 = (
    cq.Workplane("XY")
    .transformed(offset=(s_x_max - (s2_w/2), s_y_min + (s2_h/2), s_z_mid))
    .box(s2_w, s2_h, 5, centered=True)
)

# Support 3: Bottom-Center
s3_w, s3_h = 41, 60 # original : 54, 60
s3_right_x = 245 # This is the "Fixed" right wall
s3_bottom_y = 1  # Keeping the bottom wall pinned at 1

support3 = (
    cq.Workplane("XY")
    # Offset = (Right Wall - Half Width, Bottom Wall + Half Height)
    .transformed(offset=(s3_right_x - (s3_w/2), s3_bottom_y + (s3_h/2), s_z_mid))
    .box(s3_w, s3_h, 5, centered=True)
    .cut(screw_hole_cut(209.3, 37.3, 7.75, pcb_screwhole_radius, screwhole_height))
)

# Support 4: Top-Right Anchor, Growing Top-Left
s4_w, s4_h = 24.8, 20.8 # original: 40, 25 

# This is your "Anchor Point" (The Top-Right corner of the block)
anchor_x = 282  
anchor_y = 162  
# Support 4: Top middle
support4 = (
    cq.Workplane("XY")
    # Shift center by subtracting half-width (to grow left) 
    # and half-height (to grow down)
    .transformed(offset=(anchor_x - (s4_w/2), anchor_y - (s4_h/2), s_z_mid))
    .box(s4_w, s4_h, 5, centered=True)
    # Target the vertical edge at the Top-Left
    .edges("|Z and <X and <Y")
    .fillet(3) # Change 3 to your desired radius
    .cut(screw_hole_cut(260.3, 144.3, 7.75, pcb_screwhole_radius, screwhole_height))
)

# Support 5: Top-Right
s5_w, s5_h = 70, 60 # original: 70, 80
support5 = (
    cq.Workplane("XY")
    .transformed(offset=(s_x_min + (s5_w/2), s_y_max - (s5_h/2), s_z_mid))
    .box(s5_w, s5_h, 5, centered=True)
    .cut(screw_hole_cut(44.3, 125.3, 7.75, pcb_screwhole_radius, screwhole_height))
    .cut(screw_hole_cut(52.5, 136.5, 1.6,  screwhole_radius, screwhole_height))
)

# ===========================================================================
# PCB Mounting Posts (annular)
# ===========================================================================

pcb_mount_posts_xy = [
    (348.3, 132.3),
    # (260.3, 144.3),
    (209.3,  37.3),
    (146.3, 104.3),
    ( 44.3, 125.3),
]

pcb_posts = None
for (x, y) in pcb_mount_posts_xy:
    post = (
        annular_post(pcbhole_radius, pcb_screwhole_radius, pcbhole_height, screwhole_height)
        .translate((x, y, 7.75))
    )
    pcb_posts = post if pcb_posts is None else pcb_posts.union(post)

# ===========================================================================
# Backplate Thru-Hole Posts (annular)
# ===========================================================================

thruhole_posts_xyz = [
    (342.5, 121.6, 1.6),
    (263.5,  27.5, 1.6),   # FIXED v1: unified to 263.5
    (192.5, 138.5, 1.6),
    (144.5,  49.5, 1.6),
    ( 52.5, 136.5, 1.6),
    ( 60.5,  32.5, 1.6),
]

thru_posts = None
for (x, y, z) in thruhole_posts_xyz:
    post = (
        annular_post(thruhole_radius, screwhole_radius, thruhole_height, screwhole_height)
        .translate((x, y, z))
    )
    thru_posts = post if thru_posts is None else thru_posts.union(post)

# ===========================================================================
# Final assembly
# ===========================================================================

assembly = (
    case_final
    .union(support1)
    .union(support2)
    .union(support3)
    .union(support4)
    .union(support5)
    .union(pcb_posts)
    .union(thru_posts)
)

# ===========================================================================
# Export to STEP
# ===========================================================================

cq.exporters.export(assembly, "OF1_Heavy.step")
print("Exported: OF1_Heavy.step")

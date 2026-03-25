"""
OpenFrame1 Heavy Backplate - CadQuery rewrite (corrected v3 / file v6)
Original: OpenFrame1Heavy-Backplate_v1_27.scad

FIX v3 (this version):
- Clearance between plate body (356.6 x 160.9) and case pocket (356.7 x 161.0)
  was 0.1 mm per axis but sat entirely on the +X/+Y sides because plate and
  pocket shared the same (2, 2) origin corner.  ALIGN_X/Y now add GAP/2 = 0.05 mm
  so clearance is distributed evenly: 0.05 mm on every side.

FIX v2:
- Backplate body was placed at origin (0,0) but the matching cutout in the case
  sits at offset (2, 2) after the case v2 fix. Plate and holes shifted by +2 in
  both X and Y so the backplate drops directly into the case pocket.

Body Z extents:
  SCAD Minkowski: Z = -0.5 to +2.1  (cube base=0, cylinder h=1 centered adds +-0.5)
  CadQuery box:   Z = -1.3 to +1.3  (BODY_Z=2.6, centered=True in Z)
  Mapping:  CQ_z = SCAD_z - 0.8     (since CQ_bot=-1.3, SCAD_bot=-0.5, diff=-0.8)

Flange cut in SCAD:  Z=-9.5, h=11  -> SCAD Z range: -9.5 to +1.5
  In CQ frame:  -10.3 to +0.7
  Flange stops at CQ Z=+0.7, plate top is CQ Z=+1.3 -> 0.6mm shoulder remains.

Screw hole in SCAD: Z=-2, h=11  -> SCAD Z range: -2 to +9
  In CQ frame:  -2.8 to +8.2  -> fully through plate.
"""

import cadquery as cq

# -- Parameters (all in mm) ---------------------------------------------------
CUBE_X, CUBE_Y, CUBE_Z = 354.4, 158.7, 1.6  # reduced 0.2mm each side for anodizing clearance
MK_R = 1.0
MK_H = 1.0

BODY_X = CUBE_X + 2 * MK_R   # 356.6
BODY_Y = CUBE_Y + 2 * MK_R   # 160.9
BODY_Z = CUBE_Z + MK_H       # 2.6

# Alignment offset: backplate must match the case pocket which sits at (2, 2).
# Case pocket inner dims (from OF1_Heavy_fixed_2.py): bp_x=356.7, bp_y=161.0.
# The plate body is 356.6 x 160.9, so there is a 0.1 mm gap on each axis.
# Without correction, both gaps pile up on the +X/+Y sides because plate and
# pocket share the same (2, 2) origin corner.  Shifting by half the gap
# centres it so every side sees 0.05 mm of clearance.
POCKET_X = 356.7   # case pocket X (bp_x + 2 mm minkowski)
POCKET_Y = 161.0   # case pocket Y (bp_y + 2 mm minkowski)
GAP_X = POCKET_X - BODY_X   # 356.7 - 356.6 = 0.1 mm
GAP_Y = POCKET_Y - BODY_Y   # 161.0 - 160.9 = 0.1 mm
ALIGN_X = 2.0 + GAP_X / 2   # 2.05 mm → 0.05 mm clearance on each X side
ALIGN_Y = 2.0 + GAP_Y / 2   # 2.05 mm → 0.05 mm clearance on each Y side

# CQ centers Z, so plate runs from -1.3 to +1.3
SCAD_Z_OFFSET = -(BODY_Z / 2) - (-MK_H / 2)   # = -0.8

SCREWHOLE_R = 2.25
FLANGE_R    = 4.0

SCREWHOLE_SCAD_Z = -2.0
SCREWHOLE_H      = 11.0
FLANGE_SCAD_Z    = -9.5
FLANGE_H         = 11.0

SCREWHOLE_CQ_Z = SCREWHOLE_SCAD_Z + SCAD_Z_OFFSET   # -2.8
FLANGE_CQ_Z    = FLANGE_SCAD_Z    + SCAD_Z_OFFSET   # -10.3

# Hole positions taken directly from the case thru-hole post coordinates —
# the ground truth for where holes must land regardless of plate origin offset.
HOLE_POSITIONS = [
    (342.5, 121.6),
    (263.5,  27.5),
    (192.5, 138.5),
    (144.5,  49.5),
    ( 52.5, 136.5),
    ( 60.5,  32.5),
]

# -- Build the base body ------------------------------------------------------
plate = (
    cq.Workplane("XY")
    .box(BODY_X, BODY_Y, BODY_Z, centered=(False, False, True))
    .translate((ALIGN_X, ALIGN_Y, 0))   # FIX v2: shift plate to match case pocket origin
    .edges("|Z")
    .fillet(MK_R - 0.001)
)

# -- Cut stepped holes --------------------------------------------------------
for hx, hy in HOLE_POSITIONS:
    screw_cutter = (
        cq.Workplane("XY")
        .cylinder(SCREWHOLE_H, SCREWHOLE_R, centered=(True, True, False))
        .translate((hx, hy, SCREWHOLE_CQ_Z))
    )
    flange_cutter = (
        cq.Workplane("XY")
        .cylinder(FLANGE_H, FLANGE_R, centered=(True, True, False))
        .translate((hx, hy, FLANGE_CQ_Z))
    )
    plate = plate.cut(screw_cutter).cut(flange_cutter)

# ===========================================================================
# Export to STEP
# ===========================================================================
cq.exporters.export(plate, "OF1_Heavy-backplate.step")
print("Exported: OF1_Heavy-backplate.step")

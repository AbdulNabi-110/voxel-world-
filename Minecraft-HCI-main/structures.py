"""Ready-made 3D models (prefabs) built from voxels.

COMPUTER GRAPHICS idea: MODELING. A model is described by simple data
(a list of voxels relative to an origin) and placed in the world with a
translation. Each function returns a list of (dx, dy, dz, block_id).
"""
from settings import SAND, GRASS, DIRT, STONE, SNOW, LEAVES, WOOD


def house():
    v = []
    for x in range(7):
        for z in range(7):
            v.append((x, 0, z, STONE))                        # floor
            for y in range(1, 4):
                wall = x in (0, 6) or z in (0, 6)
                door = (x == 3 and z == 0 and y <= 2)
                window = (y == 2 and (x in (0, 6) or z == 6) and (x in (2, 4) or z in (2, 4)))
                if wall and not door and not window:
                    v.append((x, y, z, WOOD))
    for layer in range(4):                                     # pyramid roof
        for x in range(layer - 1, 8 - layer):
            for z in range(layer - 1, 8 - layer):
                if layer == 3 or x in (layer - 1, 7 - layer) or z in (layer - 1, 7 - layer):
                    v.append((x, 4 + layer, z, SAND))
    return v


def tower():
    v = []
    for y in range(12):
        for x in range(5):
            for z in range(5):
                edge = x in (0, 4) or z in (0, 4)
                if edge and not (x == 2 and z == 0 and y < 2):
                    v.append((x, y, z, STONE))
    for x in range(5):                                         # battlements
        for z in range(5):
            if (x in (0, 4) or z in (0, 4)) and (x + z) % 2 == 0:
                v.append((x, 12, z, STONE))
    return v


def pyramid():
    v = []
    for layer in range(8):
        for x in range(layer, 15 - layer):
            for z in range(layer, 15 - layer):
                v.append((x, layer, z, SAND))
    return v


def tree():
    v = [(0, y, 0, WOOD) for y in range(5)]
    for x in range(-2, 3):
        for z in range(-2, 3):
            for y in range(3, 7):
                if abs(x) + abs(z) + abs(y - 4) <= 3 and not (x == 0 and z == 0 and y < 5):
                    v.append((x, y, z, LEAVES))
    return v


def snowman():
    v = []
    # three stacked "balls": (radius, first_y, height)
    for r, y0, h in ((2, 0, 4), (1, 4, 2), (1, 6, 2)):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if x * x + z * z <= r * r + 1:
                    for y in range(h):
                        v.append((x, y0 + y, z, SNOW))
    return v


# name -> function   (the HUD shows the name, key V cycles, key G builds)
STRUCTURES = {
    'House': house,
    'Tower': tower,
    'Pyramid': pyramid,
    'Tree': tree,
    'Snowman': snowman,
}

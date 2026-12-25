from settings import *
import json
import os
from user_settings import SAVE_DIR

CREATION_FILE = os.path.join(SAVE_DIR, 'creation.json')
MAX_UNDO = 200

BLOCK_NAMES = {SAND: 'Sand', GRASS: 'Grass', DIRT: 'Dirt', STONE: 'Stone',
               SNOW: 'Snow', LEAVES: 'Leaves', WOOD: 'Wood'}


class VoxelHandler:
    def __init__(self, world):
        self.app = world.app
        self.chunks = world.chunks

        # ray casting result
        self.chunk = None
        self.voxel_id = None
        self.voxel_index = None
        self.voxel_local_pos = None
        self.voxel_world_pos = None
        self.voxel_normal = None

        self.interaction_mode = 0  # 0: remove voxel   1: add voxel
        self.new_voxel_id = DIRT

        # ---- editing history (HCI: error recovery / user control and freedom) ----
        self.undo_stack = []   # each item = one user action = list of (pos, old_id, new_id)
        self.redo_stack = []
        self.edits = {}        # pos -> [original_id, current_id]   (used by save/load)

    # ------------------------------------------------------------------ #
    #  low level helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def in_world(pos):
        x, y, z = pos
        return (0 <= x < WORLD_W * CHUNK_SIZE and 0 <= y < WORLD_H * CHUNK_SIZE
                and 0 <= z < WORLD_D * CHUNK_SIZE)

    def chunk_and_index(self, pos):
        x, y, z = (int(pos[0]), int(pos[1]), int(pos[2]))
        cx, cy, cz = x // CHUNK_SIZE, y // CHUNK_SIZE, z // CHUNK_SIZE
        chunk = self.chunks[cx + WORLD_W * cz + WORLD_AREA * cy]
        lx, ly, lz = x - cx * CHUNK_SIZE, y - cy * CHUNK_SIZE, z - cz * CHUNK_SIZE
        return chunk, lx + CHUNK_SIZE * lz + CHUNK_AREA * ly, (lx, ly, lz)

    def get_voxel_id(self, voxel_world_pos):
        x, y, z = voxel_world_pos
        # (bug fix) negative coordinates used to be treated as chunk 0
        if not self.in_world((x, y, z)):
            return 0, 0, 0, 0
        chunk, index, local = self.chunk_and_index((x, y, z))
        return chunk.voxels[index], index, glm.ivec3(*local), chunk

    def apply_edits(self, changes, record=True):
        """Change many voxels at once, then rebuild every touched chunk ONE time.
        changes: list of (pos, new_id). Returns how many voxels really changed."""
        done = []
        dirty = set()
        for pos, new_id in changes:
            pos = (int(pos[0]), int(pos[1]), int(pos[2]))
            if not self.in_world(pos):
                continue
            chunk, index, (lx, ly, lz) = self.chunk_and_index(pos)
            old_id = int(chunk.voxels[index])
            if old_id == new_id:
                continue
            chunk.voxels[index] = new_id
            if new_id:
                chunk.is_empty = False
            done.append((pos, old_id, new_id))
            self.edits.setdefault(pos, [old_id, new_id])[1] = new_id

            # neighbours must be rebuilt too if the voxel touches a chunk border
            cx, cy, cz = chunk.position
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        ok = ((dx == 0 or (dx == -1 and lx == 0) or (dx == 1 and lx == CHUNK_SIZE - 1)) and
                              (dy == 0 or (dy == -1 and ly == 0) or (dy == 1 and ly == CHUNK_SIZE - 1)) and
                              (dz == 0 or (dz == -1 and lz == 0) or (dz == 1 and lz == CHUNK_SIZE - 1)))
                        nx, ny, nz = cx + dx, cy + dy, cz + dz
                        if ok and 0 <= nx < WORLD_W and 0 <= ny < WORLD_H and 0 <= nz < WORLD_D:
                            dirty.add(nx + WORLD_W * nz + WORLD_AREA * ny)

        for index in dirty:
            self.chunks[index].mesh.rebuild()

        if done and record:
            self.undo_stack.append(done)
            del self.undo_stack[:-MAX_UNDO]
            self.redo_stack.clear()
        return len(done)

    # ------------------------------------------------------------------ #
    #  actions used by the player
    # ------------------------------------------------------------------ #
    def player_blocks_cell(self, pos):
        """True if the cell is where the player's head/body is (can't build inside yourself)."""
        px, py, pz = self.app.player.position
        cell = (int(px // 1), int(py // 1), int(pz // 1))
        return (pos[0], pos[2]) == (cell[0], cell[2]) and pos[1] in (cell[1], cell[1] - 1)

    def add_voxel(self):
        hud = self.app.hud
        if not self.voxel_id:
            hud.toast('Nothing to build on - look at a block first', 'warn')
            self.app.audio.play('error')
            return
        pos = tuple(self.voxel_world_pos + self.voxel_normal)
        if not self.in_world(pos):
            hud.toast('Outside the world - cannot build here', 'warn')
            self.app.audio.play('error')
        elif self.get_voxel_id(pos)[0]:
            hud.toast('That space is already filled', 'warn')
            self.app.audio.play('error')
        elif self.player_blocks_cell(pos):
            hud.toast('You are standing there - move away first', 'warn')
            self.app.audio.play('error')
        else:
            self.apply_edits([(pos, self.new_voxel_id)])
            self.app.stats.on_place()
            self.app.audio.play('place')

    def remove_voxel(self):
        if not self.voxel_id:
            self.app.hud.toast('Nothing to break - look at a block first', 'warn')
            self.app.audio.play('error')
            return
        self.apply_edits([(tuple(self.voxel_world_pos), 0)])
        self.app.stats.on_break()
        self.app.audio.play('break')

    def set_voxel(self):
        if self.interaction_mode:
            self.add_voxel()
        else:
            self.remove_voxel()

    def switch_mode(self):
        self.interaction_mode = int(not self.interaction_mode)
        self.app.stats.flags['switched'] = True
        self.app.audio.play('click')
        self.app.hud.toast('BUILD mode: click places blocks' if self.interaction_mode
                           else 'BREAK mode: click removes blocks', 'info')

    def pick_block(self):
        """Middle click: copy the block under the crosshair into the hotbar."""
        if self.voxel_id:
            self.select_block(int(self.voxel_id))

    def select_block(self, block_id):
        self.new_voxel_id = block_id
        self.app.stats.flags['selected'] = True
        self.app.audio.play('click')

    def cycle_block(self, step):
        self.select_block((self.new_voxel_id - 1 + step) % 7 + 1)

    # ---------------- structures (models) ---------------- #
    def build_structure(self):
        from structures import STRUCTURES
        hud = self.app.hud
        if not self.voxel_id:
            hud.toast('Look at the ground to choose where the structure goes', 'warn')
            self.app.audio.play('error')
            return
        name = list(STRUCTURES)[hud.structure_index]
        base = self.voxel_world_pos + self.voxel_normal           # the empty cell in front of the face
        # centre the model on x/z (translation of the model into world space)
        model = STRUCTURES[name]()
        min_x = min(m[0] for m in model); max_x = max(m[0] for m in model)
        min_z = min(m[2] for m in model); max_z = max(m[2] for m in model)
        ox = base.x - (min_x + max_x) // 2
        oz = base.z - (min_z + max_z) // 2
        changes = [((ox + dx, base.y + dy, oz + dz), vid) for dx, dy, dz, vid in model
                   if self.get_voxel_id((ox + dx, base.y + dy, oz + dz))[0] == 0
                   and not self.player_blocks_cell((ox + dx, base.y + dy, oz + dz))]
        n = self.apply_edits(changes)
        if n:
            self.app.stats.on_place(n)
            self.app.stats.flags['structure'] = True
            hud.toast(f'{name} built ({n} blocks) - Ctrl+Z undoes it in one step', 'ok')
            self.app.audio.play('place')
        else:
            hud.toast('No room for that here - try a flatter spot', 'warn')
            self.app.audio.play('error')

    # ---------------- undo / redo / save / load ---------------- #
    def undo(self):
        if not self.undo_stack:
            self.app.hud.toast('Nothing to undo', 'warn')
            return
        batch = self.undo_stack.pop()
        self.apply_edits([(pos, old) for pos, old, _new in batch], record=False)
        self.redo_stack.append(batch)
        self.app.stats.flags['undone'] = True
        self.app.hud.toast(f'Undo ({len(batch)} block{"s" if len(batch) > 1 else ""})', 'ok')
        self.app.audio.play('undo')

    def redo(self):
        if not self.redo_stack:
            self.app.hud.toast('Nothing to redo', 'warn')
            return
        batch = self.redo_stack.pop()
        self.apply_edits([(pos, new) for pos, _old, new in batch], record=False)
        self.undo_stack.append(batch)
        self.app.hud.toast(f'Redo ({len(batch)} block{"s" if len(batch) > 1 else ""})', 'ok')
        self.app.audio.play('undo')

    def save_creation(self):
        changed = {f'{p[0]},{p[1]},{p[2]}': v[1] for p, v in self.edits.items() if v[0] != v[1]}
        try:
            os.makedirs(SAVE_DIR, exist_ok=True)
            with open(CREATION_FILE, 'w') as f:
                json.dump({'seed': SEED, 'blocks': changed}, f)
            self.app.hud.toast(f'Creation saved ({len(changed)} changed blocks)', 'ok')
            self.app.audio.play('win')
        except OSError:
            self.app.hud.toast('Could not save the file', 'warn')

    def load_creation(self):
        try:
            with open(CREATION_FILE) as f:
                data = json.load(f)
        except (OSError, ValueError):
            self.app.hud.toast('No saved creation found (press F5 to save one)', 'warn')
            self.app.audio.play('error')
            return
        if data.get('seed') != SEED:
            self.app.hud.toast('Save belongs to a different world seed', 'warn')
            return
        # 1) go back to the original world  2) apply the saved blocks
        changes = [(p, v[0]) for p, v in self.edits.items() if v[0] != v[1]]
        self.apply_edits(changes, record=False)
        saved = [(tuple(int(n) for n in k.split(',')), v) for k, v in data['blocks'].items()]
        self.apply_edits(saved, record=False)
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.app.hud.toast(f'Creation loaded ({len(saved)} blocks)', 'ok')
        self.app.audio.play('win')

    # ------------------------------------------------------------------ #
    #  ray casting (unchanged algorithm: voxel traversal / DDA)
    # ------------------------------------------------------------------ #
    def update(self):
        self.ray_cast()

    def ray_cast(self):
        # start point
        x1, y1, z1 = self.app.player.position
        # end point
        x2, y2, z2 = self.app.player.position + self.app.player.forward * MAX_RAY_DIST

        current_voxel_pos = glm.ivec3(x1, y1, z1)
        self.voxel_id = 0
        self.voxel_normal = glm.ivec3(0)
        step_dir = -1

        dx = glm.sign(x2 - x1)
        delta_x = min(dx / (x2 - x1), 10000000.0) if dx != 0 else 10000000.0
        max_x = delta_x * (1.0 - glm.fract(x1)) if dx > 0 else delta_x * glm.fract(x1)

        dy = glm.sign(y2 - y1)
        delta_y = min(dy / (y2 - y1), 10000000.0) if dy != 0 else 10000000.0
        max_y = delta_y * (1.0 - glm.fract(y1)) if dy > 0 else delta_y * glm.fract(y1)

        dz = glm.sign(z2 - z1)
        delta_z = min(dz / (z2 - z1), 10000000.0) if dz != 0 else 10000000.0
        max_z = delta_z * (1.0 - glm.fract(z1)) if dz > 0 else delta_z * glm.fract(z1)

        while not (max_x > 1.0 and max_y > 1.0 and max_z > 1.0):

            result = self.get_voxel_id(voxel_world_pos=current_voxel_pos)
            if result[0]:
                self.voxel_id, self.voxel_index, self.voxel_local_pos, self.chunk = result
                self.voxel_world_pos = current_voxel_pos

                if step_dir == 0:
                    self.voxel_normal.x = -dx
                elif step_dir == 1:
                    self.voxel_normal.y = -dy
                else:
                    self.voxel_normal.z = -dz
                return True

            if max_x < max_y:
                if max_x < max_z:
                    current_voxel_pos.x += dx
                    max_x += delta_x
                    step_dir = 0
                else:
                    current_voxel_pos.z += dz
                    max_z += delta_z
                    step_dir = 2
            else:
                if max_y < max_z:
                    current_voxel_pos.y += dy
                    max_y += delta_y
                    step_dir = 1
                else:
                    current_voxel_pos.z += dz
                    max_z += delta_z
                    step_dir = 2
        return False

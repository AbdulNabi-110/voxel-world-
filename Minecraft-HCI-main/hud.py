"""2D user interface drawn on top of the 3D world.

How it works (easy to explain in the viva):
  1. We draw the HUD with pygame (text, boxes) on a transparent Surface.
  2. We upload that Surface to the GPU as a texture.
  3. We draw one full-screen quad with that texture and alpha blending.

HCI ideas shown here: visibility of system status (mode, block, tips, FPS),
feedback (toast messages), learnability (welcome screen, tips, help),
accessibility (large text, high contrast, colour-blind palette, never colour only).
"""
import time
import pygame as pg
import numpy as np
from settings import *
from structures import STRUCTURES
from voxel_handler import BLOCK_NAMES

BLOCK_ORDER = [SAND, GRASS, DIRT, STONE, SNOW, LEAVES, WOOD]   # hotbar keys 1..7 = ids 1..7

# (name in Prefs, label, kind)
MENU_ITEMS = [
    ('resume', 'Resume game', 'action'),
    ('mouse_sens', 'Mouse sensitivity', 'num'),
    ('move_speed', 'Move speed', 'num'),
    ('fov', 'Field of view', 'num'),
    ('volume', 'Sound volume', 'num'),
    ('large_text', 'Large text', 'sw'),
    ('high_contrast', 'High contrast HUD', 'sw'),
    ('colorblind', 'Colour-blind friendly colours', 'sw'),
    ('reduce_motion', 'Reduce motion (still clouds)', 'sw'),
    ('day_night', 'Day / night cycle', 'sw'),
    ('fog', 'Fog', 'sw'),
    ('wireframe', 'Wireframe view (see the mesh)', 'sw'),
    ('show_fps', 'Show FPS', 'sw'),
    ('save', 'Save my creation (F5)', 'action'),
    ('load', 'Load my creation (F9)', 'action'),
    ('quit', 'Quit game', 'action'),
]

HELP_LINES = [
    ('MOVE', 'W A S D = walk / fly      Q or Space = up      E or C = down      Shift = sprint'),
    ('LOOK', 'Mouse   or   Arrow keys'),
    ('BUILD', 'Left-click = break / place (current mode)      Right-click or Tab = switch Build/Break'),
    ('BLOCKS', '1-7 or mouse wheel = choose block      Middle-click = pick the block you look at'),
    ('MODELS', 'V = choose a structure (house, tower ...)      G = build it where you look'),
    ('EDIT', 'Ctrl+Z = undo      Ctrl+Y = redo      F5 = save creation      F9 = load creation'),
    ('VIEW', 'F3 = wireframe      N = day/night      F12 = screenshot'),
    ('SYSTEM', 'H = this help      Esc = menu & settings (accessibility options are there)'),
]


class HUD:
    def __init__(self, app):
        self.app = app
        self.ctx = app.ctx
        self.prefs = app.prefs
        self.w, self.h = int(WIN_RES.x), int(WIN_RES.y)

        self.surf = pg.Surface((self.w, self.h), pg.SRCALPHA)
        self.texture = self.ctx.texture((self.w, self.h), 4)
        self.texture.filter = (self.ctx.LINEAR if hasattr(self.ctx, 'LINEAR') else 9729,) * 2
        self.texture.repeat_x = self.texture.repeat_y = False
        self.program = app.shader_program.hud
        quad = np.array([(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)], dtype='f4')
        self.vao = self.ctx.vertex_array(self.program, [(self.ctx.buffer(quad), '2f', 'in_position')])

        self._fonts = {}
        self.icons = self.load_icons()
        self.toasts = []            # (text, kind, time)
        self.structure_index = 0
        self.menu_index = 0
        self.quit_armed = False
        self.row_rects = {}
        self._last_key = None

    # ------------------------------------------------------------------ #
    #  helpers
    # ------------------------------------------------------------------ #
    @property
    def sc(self):
        return 1.35 if self.prefs.large_text else 1.0

    def font(self, size):
        size = int(size * self.sc)
        if size not in self._fonts:
            self._fonts[size] = pg.font.Font(None, size)
        return self._fonts[size]

    def load_icons(self):
        """Hotbar icons = the top face of each block texture (right third of every layer)."""
        icons = {}
        try:
            img = pg.image.load('assets/tex_array_0.png').convert_alpha()
            tile_w = img.get_width() // 3
            tile_h = img.get_width() // 3
            for block_id in BLOCK_ORDER:
                rect = pg.Rect(2 * tile_w, block_id * tile_h, tile_w, tile_h)
                icons[block_id] = pg.transform.smoothscale(img.subsurface(rect), (64, 64))
        except Exception:
            for block_id in BLOCK_ORDER:
                icons[block_id] = pg.Surface((64, 64))
        return icons

    def toast(self, text, kind='info'):
        """Short feedback message above the hotbar (visibility of system status)."""
        self.toasts.append((text, kind, time.time()))
        del self.toasts[:-3]

    def next_structure(self):
        self.structure_index = (self.structure_index + 1) % len(STRUCTURES)
        self.app.audio.play('click')
        self.toast(f'Structure: {list(STRUCTURES)[self.structure_index]}  (press G to build)', 'info')

    # colours -------------------------------------------------------------
    def mode_color(self, build):
        if self.prefs.colorblind:
            return (86, 180, 233) if build else (230, 159, 0)
        return (90, 130, 255) if build else (255, 70, 70)

    def kind_style(self, kind):
        cb = self.prefs.colorblind
        return {
            'info': ((255, 255, 255), ''),
            'ok': (((86, 180, 233) if cb else (110, 230, 110)), 'OK  '),
            'warn': (((230, 159, 0) if cb else (255, 200, 60)), '!  '),
            'win': ((255, 220, 50), '*  '),
        }[kind]

    def txt(self, s, size, color, x, y, anchor='tl'):
        hc = self.prefs.high_contrast
        f = self.font(size)
        img = f.render(s, True, color)
        shadow = f.render(s, True, (0, 0, 0))
        rect = img.get_rect(**{{'tl': 'topleft', 'tc': 'midtop', 'tr': 'topright', 'ml': 'midleft',
                                'mc': 'center', 'mr': 'midright', 'bl': 'bottomleft',
                                'bc': 'midbottom', 'br': 'bottomright'}[anchor]: (x, y)})
        offsets = [(-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)] if hc else [(2, 2)]
        for ox, oy in offsets:
            self.surf.blit(shadow, rect.move(ox, oy))
        self.surf.blit(img, rect)
        return rect

    def panel(self, rect, alpha=150, color=(15, 15, 20), border=None, radius=8):
        if self.prefs.high_contrast:
            alpha = 240
        layer = pg.Surface(rect.size, pg.SRCALPHA)
        pg.draw.rect(layer, (*color, alpha), layer.get_rect(), border_radius=radius)
        if border:
            pg.draw.rect(layer, border, layer.get_rect(), width=3 if self.prefs.high_contrast else 2,
                         border_radius=radius)
        self.surf.blit(layer, rect)

    # ------------------------------------------------------------------ #
    #  main entry
    # ------------------------------------------------------------------ #
    def state_key(self):
        handler = self.app.scene.world.voxel_handler
        now = time.time()
        toasts = tuple((t[0], int(max(0, 1 - (now - t[2]) / 3.5) * 10)) for t in self.toasts if now - t[2] < 3.5)
        target = None
        if handler.voxel_id:
            target = (int(handler.voxel_id), tuple(handler.voxel_world_pos))
        p = self.prefs
        return (self.app.state, self.app.show_help, handler.interaction_mode, handler.new_voxel_id,
                self.structure_index, self.app.stats.current_tip(), target,
                int(self.app.clock.get_fps()) if p.show_fps else 0, self.app.stats.placed,
                self.app.stats.broken, int(self.app.time_of_day * 24), toasts, self.menu_index,
                self.quit_armed, p.large_text, p.high_contrast, p.colorblind, p.show_fps,
                p.mouse_sens, p.move_speed, p.fov, p.volume, p.reduce_motion, p.day_night, p.fog,
                p.wireframe)

    def render(self):
        key = self.state_key()
        if key != self._last_key:                 # only redraw the 2D layer when something changed
            self._last_key = key
            self.surf.fill((0, 0, 0, 0))
            state = self.app.state
            if state == 'welcome':
                self.draw_welcome()
            else:
                self.draw_hud()
                if self.app.show_help:
                    self.draw_help()
                if state == 'pause':
                    self.draw_menu()
            self.texture.write(pg.image.tostring(self.surf, 'RGBA'))

        self.ctx.disable(mgl_depth_test())
        self.texture.use(location=3)
        self.vao.render()
        self.ctx.enable(mgl_depth_test())

    # ------------------------------------------------------------------ #
    #  parts of the screen
    # ------------------------------------------------------------------ #
    def draw_hud(self):
        app, p = self.app, self.prefs
        handler = app.scene.world.voxel_handler
        build = bool(handler.interaction_mode)
        mcol = self.mode_color(build)
        w, h = self.w, self.h
        sc = self.sc

        # ---- crosshair: changes colour when it points at a block ----
        cx, cy = w // 2, h // 2
        col = mcol if handler.voxel_id else (255, 255, 255)
        arm, thick = int(12 * sc), (5 if p.high_contrast else 3)
        for c, t in (((0, 0, 0), thick + 2), (col, thick - 1 if thick > 3 else 2)):
            pg.draw.line(self.surf, c, (cx - arm, cy), (cx + arm, cy), t)
            pg.draw.line(self.surf, c, (cx, cy - arm), (cx, cy + arm), t)

        # ---- top-left status panel ----
        lines = 3 + (1 if p.show_fps else 0)
        pw, ph = int(330 * sc), int((30 * lines + 16) * sc)
        self.panel(pg.Rect(12, 12, pw, ph))
        y = 20
        self.txt('MODE: ' + ('BUILD' if build else 'BREAK'), 30, mcol, 24, y)
        y += int(30 * sc)
        self.txt('Tab / right-click to switch', 20, (200, 200, 200), 24, y + 2)
        y += int(24 * sc)
        if handler.voxel_id:
            name = BLOCK_NAMES.get(int(handler.voxel_id), '?')
            wx, wy, wz = handler.voxel_world_pos
            self.txt(f'Looking at: {name}  ({wx},{wy},{wz})', 22, (255, 255, 255), 24, y)
        else:
            self.txt('Looking at: nothing', 22, (180, 180, 180), 24, y)
        y += int(26 * sc)
        info = f'Time {int(app.time_of_day * 24):02d}:00'
        if p.show_fps:
            info += f'     FPS {int(app.clock.get_fps())}'
        self.txt(info, 22, (200, 200, 200), 24, y)

        # ---- top-right progress panel ----
        pw2 = int(230 * sc)
        self.panel(pg.Rect(w - pw2 - 12, 12, pw2, int(70 * sc)))
        self.txt(f'Blocks placed: {app.stats.placed}', 24, (255, 255, 255), w - pw2, 20)
        self.txt(f'Blocks broken: {app.stats.broken}', 24, (255, 255, 255), w - pw2, 20 + int(28 * sc))

        # ---- tip bar (learnability) ----
        tip = app.stats.current_tip()
        if tip and app.state == 'play':
            f = self.font(24)
            tw = f.size(tip)[0] + 30
            self.panel(pg.Rect(w // 2 - tw // 2, 12, tw, int(38 * sc)), border=(255, 220, 80))
            self.txt(tip, 24, (255, 235, 140), w // 2, 18, 'tc')

        # ---- hotbar ----
        slot = int(54 * sc)
        gap = 6
        total = 7 * slot + 6 * gap
        x0, y0 = w // 2 - total // 2, h - slot - int(48 * sc)
        for i, block_id in enumerate(BLOCK_ORDER):
            r = pg.Rect(x0 + i * (slot + gap), y0, slot, slot)
            selected = block_id == handler.new_voxel_id
            self.panel(r, alpha=190 if selected else 130)
            icon = pg.transform.smoothscale(self.icons[block_id], (slot - 14, slot - 14))
            self.surf.blit(icon, (r.x + 7, r.y + 7))
            self.txt(str(i + 1), 18, (255, 255, 255), r.x + 5, r.y + 3)
            if selected:
                pg.draw.rect(self.surf, (255, 255, 255), r, width=4, border_radius=8)
                pg.draw.rect(self.surf, mcol, r.inflate(8, 8), width=3, border_radius=10)
        struct_name = list(STRUCTURES)[self.structure_index]
        label = f'{BLOCK_NAMES[handler.new_voxel_id]} selected     |     Structure: {struct_name}  (V change, G build)'
        self.txt(label, 22, (255, 255, 255), w // 2, y0 + slot + 8, 'tc')

        # ---- toasts (feedback) ----
        now = time.time()
        ty = y0 - 12
        for text, kind, t0 in reversed(self.toasts):
            age = now - t0
            if age > 3.5:
                continue
            color, prefix = self.kind_style(kind)
            f = self.font(26)
            s = prefix + text
            tw = f.size(s)[0] + 30
            alpha = int(255 * min(1.0, (3.5 - age) / 1.0))
            layer = pg.Surface((tw, int(34 * sc)), pg.SRCALPHA)
            pg.draw.rect(layer, (15, 15, 20, int(alpha * (0.95 if p.high_contrast else 0.7))),
                         layer.get_rect(), border_radius=8)
            pg.draw.rect(layer, (*color, alpha), layer.get_rect(), width=2, border_radius=8)
            img = f.render(s, True, color)
            img.set_alpha(alpha)
            layer.blit(img, img.get_rect(center=layer.get_rect().center))
            rect = layer.get_rect(midbottom=(w // 2, ty))
            self.surf.blit(layer, rect)
            ty -= rect.height + 6

        # ---- permanent hint (discoverability) ----
        self.txt('H = help     Esc = menu & settings', 20, (230, 230, 230), 14, h - 12, 'bl')

    def draw_help(self):
        w, h = self.w, self.h
        self.surf.fill((0, 0, 0, 120))
        pw, ph = int(1020 * min(self.sc, 1.1)), int(480 * self.sc)
        r = pg.Rect(0, 0, min(pw, w - 20), min(ph, h - 20))
        r.center = (w // 2, h // 2)
        self.panel(r, alpha=225, border=(255, 255, 255))
        self.txt('CONTROLS', 40, (255, 255, 255), r.centerx, r.y + 14, 'tc')
        y = r.y + int(70 * self.sc)
        for head, body in HELP_LINES:
            self.txt(head, 24, (255, 220, 80), r.x + 24, y)
            self.txt(body, 22, (255, 255, 255), r.x + int(130 * self.sc), y + 2)
            y += int(46 * self.sc)
        self.txt('Press H to close', 22, (200, 200, 200), r.centerx, r.bottom - 12, 'bc')

    def draw_welcome(self):
        w, h = self.w, self.h
        self.surf.fill((10, 20, 40, 215))
        self.txt('VOXEL WORLD', 90, (255, 255, 255), w // 2, int(h * 0.12), 'tc')
        self.txt('HCI & Computer Graphics semester project', 30, (170, 210, 255), w // 2, int(h * 0.12) + int(80 * self.sc), 'tc')
        steps = ['1.  Move with  W A S D  and look with the mouse',
                 '2.  Left-click removes a block  (BREAK mode)',
                 '3.  Press  Tab  to switch to BUILD mode, then left-click to place',
                 '4.  Keys  1-7  choose the block,  G  builds a house or tower',
                 '5.  Made a mistake?  Ctrl+Z  undoes it.   H = help,  Esc = settings']
        y = int(h * 0.42)
        for s in steps:
            self.txt(s, 30, (255, 255, 255), w // 2, y, 'tc')
            y += int(44 * self.sc)
        self.txt('Press any key or click to start', 38, (255, 230, 100), w // 2, int(h * 0.88), 'tc')

    # ------------------------------------------------------------------ #
    #  pause menu
    # ------------------------------------------------------------------ #
    def draw_menu(self):
        w, h = self.w, self.h
        p = self.prefs
        sc = self.sc
        self.surf.fill((0, 0, 0, 140))
        row_h = int(34 * sc)
        head, foot = int(54 * sc), int(36 * sc)
        n = len(MENU_ITEMS)
        # the list scrolls if the window is too small (e.g. large text) so nothing is cut off
        visible = max(3, min(n, (h - 20 - head - foot) // row_h))
        start = max(0, min(self.menu_index - visible // 2, n - visible))
        pw = int(660 * min(sc, 1.2))
        r = pg.Rect(0, 0, min(pw, w - 20), head + visible * row_h + foot)
        r.center = (w // 2, h // 2)
        self.panel(r, alpha=235, border=(255, 255, 255))
        self.txt('PAUSED  -  SETTINGS', 34, (255, 255, 255), r.centerx, r.y + 10, 'tc')
        y = r.y + head
        self.row_rects = {}
        for i in range(start, start + visible):
            name, label, kind = MENU_ITEMS[i]
            row = pg.Rect(r.x + 12, y, r.width - 24, row_h - 2)
            self.row_rects[i] = row
            selected = i == self.menu_index
            if selected:
                self.panel(row, alpha=200, color=(60, 90, 160), border=(255, 255, 255), radius=6)
            color = (255, 255, 255)
            if name == 'quit' and self.quit_armed:
                label, color = 'Press Enter again to QUIT', (255, 120, 120)
            self.txt(('> ' if selected else '  ') + label, 24, color, row.x + 10, row.centery, 'ml')
            if kind == 'num':
                value = getattr(p, name)
                _d, lo, hi, _s = p.NUMERIC[name]
                bar = pg.Rect(row.right - int(190 * sc), row.centery - 6, int(100 * sc), 12)
                pg.draw.rect(self.surf, (70, 70, 80), bar, border_radius=6)
                fill = bar.copy()
                fill.width = max(6, int(bar.width * (value - lo) / (hi - lo)))
                pg.draw.rect(self.surf, (255, 220, 80), fill, border_radius=6)
                pg.draw.rect(self.surf, (255, 255, 255), bar, width=1, border_radius=6)
                self.txt(str(value) + (' deg' if name == 'fov' else ''), 22, (255, 255, 255), row.right - 10, row.centery, 'mr')
            elif kind == 'sw':
                on = bool(getattr(p, name))
                self.txt('ON' if on else 'OFF', 24, (110, 230, 110) if on and not p.colorblind else
                         ((86, 180, 233) if on else (200, 200, 200)), row.right - 10, row.centery, 'mr')
            y += row_h
        if start > 0:
            self.txt('^ more', 18, (255, 220, 80), r.right - 14, r.y + 14, 'tr')
        if start + visible < n:
            self.txt('v more', 18, (255, 220, 80), r.right - 14, r.bottom - 10, 'br')
        self.txt('Up/Down = select   Left/Right = change   Enter = choose   Esc = resume',
                 20, (210, 210, 210), r.centerx, r.bottom - 10, 'bc')

    def menu_activate(self, direction):
        """Left / right / enter / click on the current row."""
        app, p = self.app, self.prefs
        name, _label, kind = MENU_ITEMS[self.menu_index]
        if name != 'quit':
            self.quit_armed = False
        if kind == 'num':
            p.change(name, direction or 1)
            if name == 'fov':
                app.apply_fov()
            app.audio.play('click')
        elif kind == 'sw':
            p.change(name, 0)
            app.audio.play('click')
        else:
            handler = app.scene.world.voxel_handler
            if name == 'resume':
                app.set_state('play')
            elif name == 'save':
                handler.save_creation()
            elif name == 'load':
                handler.load_creation()
            elif name == 'quit':
                if self.quit_armed:
                    app.is_running = False
                else:
                    self.quit_armed = True
                    app.audio.play('error')

    def menu_event(self, event):
        n = len(MENU_ITEMS)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                self.quit_armed = False
                self.app.set_state('play')
                return
            if event.key in (pg.K_UP, pg.K_w):
                self.menu_index = (self.menu_index - 1) % n
                self.quit_armed = False
            elif event.key in (pg.K_DOWN, pg.K_s):
                self.menu_index = (self.menu_index + 1) % n
                self.quit_armed = False
            elif event.key in (pg.K_LEFT, pg.K_a):
                self.menu_activate(-1)
            elif event.key in (pg.K_RIGHT, pg.K_d):
                self.menu_activate(+1)
            elif event.key in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE):
                self.menu_activate(+1)
            elif event.key == pg.K_h:
                self.app.show_help = not self.app.show_help
            else:
                self.quit_armed = False
        elif event.type == pg.MOUSEMOTION:
            for i, rect in self.row_rects.items():
                if rect.collidepoint(event.pos) and i != self.menu_index:
                    self.menu_index = i
                    self.quit_armed = False
        elif event.type == pg.MOUSEBUTTONDOWN and event.button in (1, 3):
            for i, rect in self.row_rects.items():
                if rect.collidepoint(event.pos):
                    self.menu_index = i
                    self.menu_activate(+1 if event.button == 1 else -1)


def mgl_depth_test():
    import moderngl
    return moderngl.DEPTH_TEST

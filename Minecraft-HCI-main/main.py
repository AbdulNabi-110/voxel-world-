import os
import sys

# always run from the project folder so "assets/" and "shaders/" are found
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from settings import *
import moderngl as mgl
import pygame as pg
from user_settings import Prefs
from audio import Audio
from stats import Stats
from shader_program import ShaderProgram
from scene import Scene
from player import Player
from textures import Textures
from hud import HUD


class VoxelEngine:
    def __init__(self):
        pg.init()
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION, MAJOR_VER)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION, MINOR_VER)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK, pg.GL_CONTEXT_PROFILE_CORE)
        pg.display.gl_set_attribute(pg.GL_DEPTH_SIZE, DEPTH_SIZE)
        pg.display.gl_set_attribute(pg.GL_MULTISAMPLESAMPLES, NUM_SAMPLES)

        pg.display.set_mode(WIN_RES, flags=pg.OPENGL | pg.DOUBLEBUF)
        pg.display.set_caption('Voxel World - HCI & Computer Graphics project')
        self.ctx = mgl.create_context()

        self.ctx.enable(flags=mgl.DEPTH_TEST | mgl.CULL_FACE | mgl.BLEND)
        self.ctx.gc_mode = 'auto'

        self.clock = pg.time.Clock()
        self.delta_time = 0
        self.time = 0
        self.time_of_day = 0.5          # 0..1, 0.5 = noon

        # game states:  'welcome' -> 'play' <-> 'pause'
        self.state = 'welcome'
        self.show_help = False

        self.is_running = True
        self.on_init()
        self.set_state('welcome')

    def on_init(self):
        self.prefs = Prefs()
        self.audio = Audio(self.prefs)
        self.stats = Stats(self)
        self.textures = Textures(self)
        self.player = Player(self)
        self.player.set_fov(self.prefs.fov)
        self.shader_program = ShaderProgram(self)
        self.scene = Scene(self)
        self.hud = HUD(self)
        self.stats.hud = self.hud

    # ------------------------------------------------------------------ #
    def set_state(self, state):
        """Switch between welcome / play / pause. In play the mouse is captured for looking around;
        in the other states the cursor is free so the menu can be used."""
        self.state = state
        playing = state == 'play'
        pg.event.set_grab(playing)
        pg.mouse.set_visible(not playing)
        pg.mouse.get_rel()              # forget old mouse movement (no camera jump on resume)

    def apply_fov(self):
        self.player.set_fov(self.prefs.fov)
        self.shader_program.apply_projection()

    def take_screenshot(self):
        os.makedirs('screenshots', exist_ok=True)
        name = f'screenshots/shot_{pg.time.get_ticks()}.png'
        data = self.ctx.screen.read(components=3)
        img = pg.image.fromstring(data, (int(WIN_RES.x), int(WIN_RES.y)), 'RGB', True)
        pg.image.save(img, name)
        self.hud.toast(f'Screenshot saved: {name}', 'ok')

    # ------------------------------------------------------------------ #
    def update(self):
        if self.state == 'play':
            self.player.update()
        self.shader_program.update()
        if self.state == 'play':
            self.scene.update()
        else:
            self.scene.clouds.update()

        # day / night clock
        if self.prefs.day_night:
            if self.state == 'play':
                self.time_of_day = (self.time_of_day + self.delta_time / (DAY_LENGTH * 1000)) % 1.0
        else:
            self.time_of_day = 0.5

        # (safety) a long frame must never throw the player across the world
        self.delta_time = min(self.clock.tick(FPS_LIMIT), 50)
        self.time = pg.time.get_ticks() * 0.001

    def render(self):
        self.ctx.clear(color=tuple(self.shader_program.sky_color))
        self.ctx.wireframe = self.prefs.wireframe
        self.scene.render()
        self.ctx.wireframe = False
        self.hud.render()
        pg.display.flip()

    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.is_running = False
            elif self.state == 'welcome':
                if event.type in (pg.KEYDOWN, pg.MOUSEBUTTONDOWN):
                    self.set_state('play')
            elif self.state == 'pause':
                self.hud.menu_event(event)
            else:  # play
                if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                    self.set_state('pause')      # Esc opens the menu (it no longer quits by accident!)
                elif event.type == pg.KEYDOWN and event.key == pg.K_h:
                    self.show_help = not self.show_help
                else:
                    self.player.handle_event(event=event)

    def run(self):
        while self.is_running:
            self.handle_events()
            self.update()
            self.render()
        pg.quit()
        sys.exit()


if __name__ == '__main__':
    app = VoxelEngine()
    app.run()

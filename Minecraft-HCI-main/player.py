import pygame as pg
from camera import Camera
from settings import *


class Player(Camera):
    def __init__(self, app, position=PLAYER_POS, yaw=-90, pitch=0):
        self.app = app
        super().__init__(position, yaw, pitch)

    def update(self):
        self.keyboard_control()
        self.mouse_control()
        super().update()

    # ------------------------------------------------------------------ #
    #  one-shot events (clicks, key presses)
    #  HCI: every action has MORE THAN ONE way to do it (flexibility)
    # ------------------------------------------------------------------ #
    def handle_event(self, event):
        handler = self.app.scene.world.voxel_handler
        prefs = self.app.prefs

        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 1:
                handler.set_voxel()                 # act (break or build)
            elif event.button == 2:
                handler.pick_block()                # copy block under crosshair
            elif event.button == 3:
                handler.switch_mode()               # Build <-> Break

        elif event.type == pg.MOUSEWHEEL:
            handler.cycle_block(-event.y)           # scroll = change block

        elif event.type == pg.KEYDOWN:
            ctrl = event.mod & pg.KMOD_CTRL
            if event.key == pg.K_TAB:
                handler.switch_mode()
            elif pg.K_1 <= event.key <= pg.K_7:
                handler.select_block(event.key - pg.K_0)
            elif event.key == pg.K_z and ctrl:
                handler.undo()
            elif event.key == pg.K_y and ctrl:
                handler.redo()
            elif event.key == pg.K_g:
                handler.build_structure()
            elif event.key == pg.K_v:
                self.app.hud.next_structure()
            elif event.key == pg.K_F5:
                handler.save_creation()
            elif event.key == pg.K_F9:
                handler.load_creation()
            elif event.key == pg.K_F3:
                prefs.wireframe = not prefs.wireframe
                self.app.hud.toast('Wireframe ' + ('ON' if prefs.wireframe else 'OFF'), 'info')
            elif event.key == pg.K_n:
                prefs.change('day_night', 0)
                self.app.hud.toast('Day/night cycle ' + ('ON' if prefs.day_night else 'OFF'), 'info')
            elif event.key == pg.K_F12:
                self.app.take_screenshot()

    # ------------------------------------------------------------------ #
    #  continuous input (looking and moving)
    # ------------------------------------------------------------------ #
    def mouse_control(self):
        sens = MOUSE_SENSITIVITY * self.app.prefs.mouse_sens / 5
        mouse_dx, mouse_dy = pg.mouse.get_rel()
        if mouse_dx:
            self.rotate_yaw(delta_x=mouse_dx * sens)
        if mouse_dy:
            self.rotate_pitch(delta_y=mouse_dy * sens)

        # Accessibility: arrow keys can also be used to look around (no mouse needed)
        keys = pg.key.get_pressed()
        turn = 0.0015 * self.app.delta_time * self.app.prefs.mouse_sens / 5
        if keys[pg.K_LEFT]:
            self.rotate_yaw(-turn)
        if keys[pg.K_RIGHT]:
            self.rotate_yaw(turn)
        if keys[pg.K_UP]:
            self.rotate_pitch(-turn)
        if keys[pg.K_DOWN]:
            self.rotate_pitch(turn)

    def keyboard_control(self):
        key_state = pg.key.get_pressed()
        speed = PLAYER_SPEED * self.app.prefs.move_speed / 5
        if key_state[pg.K_LSHIFT] or key_state[pg.K_RSHIFT]:
            speed *= 3                                  # sprint
        vel = speed * self.app.delta_time
        moved = False
        if key_state[pg.K_w]:
            self.move_forward(vel); moved = True
        if key_state[pg.K_s]:
            self.move_back(vel); moved = True
        if key_state[pg.K_d]:
            self.move_right(vel); moved = True
        if key_state[pg.K_a]:
            self.move_left(vel); moved = True
        if key_state[pg.K_q] or key_state[pg.K_SPACE]:
            self.move_up(vel); moved = True
        if key_state[pg.K_e] or key_state[pg.K_c]:
            self.move_down(vel); moved = True
        if moved:
            self.app.stats.flags['moved'] = True

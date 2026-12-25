from settings import *


class ShaderProgram:
    def __init__(self, app):
        self.app = app
        self.ctx = app.ctx
        self.player = app.player
        # -------- shaders -------- #
        self.chunk = self.get_program(shader_name='chunk')
        self.voxel_marker = self.get_program(shader_name='voxel_marker')
        self.water = self.get_program('water')
        self.clouds = self.get_program('clouds')
        self.hud = self.get_program('hud')
        self.sky_color = glm.vec3(BG_COLOR)
        # ------------------------- #
        self.set_uniforms_on_init()

    def set_uniforms_on_init(self):
        # chunk
        self.chunk['m_proj'].write(self.player.m_proj)
        self.chunk['m_model'].write(glm.mat4())
        self.chunk['u_texture_array_0'] = 1
        self.chunk['bg_color'].write(BG_COLOR)
        self.chunk['water_line'] = WATER_LINE

        # marker
        self.voxel_marker['m_proj'].write(self.player.m_proj)
        self.voxel_marker['m_model'].write(glm.mat4())
        self.voxel_marker['u_texture_0'] = 0

        # water
        self.water['m_proj'].write(self.player.m_proj)
        self.water['u_texture_0'] = 2
        self.water['water_area'] = WATER_AREA
        self.water['water_line'] = WATER_LINE

        # clouds
        self.clouds['m_proj'].write(self.player.m_proj)
        self.clouds['center'] = CENTER_XZ
        self.clouds['bg_color'].write(BG_COLOR)
        self.clouds['cloud_scale'] = CLOUD_SCALE

        # hud (2D overlay): texture unit 3
        self.hud['u_hud'] = 3

    def apply_projection(self):
        """Called when the field-of-view slider changes."""
        for program in (self.chunk, self.voxel_marker, self.water, self.clouds):
            program['m_proj'].write(self.player.m_proj)

    def update_lighting(self):
        """Day/night cycle: the sun height decides light colour and sky colour (CG: lighting)."""
        tod = self.app.time_of_day                       # 0..1  (0.5 = noon)
        sun_h = math.sin((tod - 0.25) * 2 * math.pi)     # +1 noon, -1 midnight
        day = glm.smoothstep(-0.25, 0.35, sun_h)         # 0 night ... 1 day
        light = glm.mix(glm.vec3(0.32, 0.38, 0.65), glm.vec3(1.0), day)
        sunset = max(0.0, 1.0 - abs(sun_h) / 0.3)        # warm tint near the horizon
        light = glm.mix(light, light * glm.vec3(1.0, 0.72, 0.55), sunset * 0.6)
        sky = glm.mix(glm.vec3(0.02, 0.04, 0.12), BG_COLOR, day)
        sky = glm.mix(sky, sky * glm.vec3(1.1, 0.75, 0.6), sunset * 0.5)
        self.sky_color = glm.clamp(sky, 0.0, 1.0)

        prefs = self.app.prefs
        self.chunk['u_light'].write(light)
        self.water['u_light'].write(light)
        self.clouds['u_light'].write(light)
        self.chunk['bg_color'].write(self.sky_color)
        self.clouds['bg_color'].write(self.sky_color)
        self.chunk['fog_density'] = 0.00001 if prefs.fog else 0.0

        # marker colours: red/blue normally, orange/blue for colour-blind users (Okabe-Ito palette)
        if prefs.colorblind:
            self.voxel_marker['color_break'].write(glm.vec3(0.9, 0.6, 0.0))
            self.voxel_marker['color_build'].write(glm.vec3(0.35, 0.7, 0.95))
        else:
            self.voxel_marker['color_break'].write(glm.vec3(1.0, 0.0, 0.0))
            self.voxel_marker['color_build'].write(glm.vec3(0.0, 0.0, 1.0))

    def update(self):
        self.update_lighting()
        self.chunk['m_view'].write(self.player.m_view)
        self.voxel_marker['m_view'].write(self.player.m_view)
        self.water['m_view'].write(self.player.m_view)
        self.clouds['m_view'].write(self.player.m_view)

    def get_program(self, shader_name):
        with open(f'shaders/{shader_name}.vert') as file:
            vertex_shader = file.read()

        with open(f'shaders/{shader_name}.frag') as file:
            fragment_shader = file.read()

        program = self.ctx.program(vertex_shader=vertex_shader, fragment_shader=fragment_shader)
        return program

#version 330 core

layout (location = 0) out vec4 fragColor;

in vec2 uv;
uniform sampler2D u_hud;

void main() {
    fragColor = texture(u_hud, uv);   // alpha blending puts the HUD on top of the 3D scene
}

#version 330 core

layout (location = 0) in vec2 in_position;   // full-screen quad in NDC

out vec2 uv;

void main() {
    uv = vec2(in_position.x * 0.5 + 0.5, 0.5 - in_position.y * 0.5);  // flip y: pygame surface is top-down
    gl_Position = vec4(in_position, 0.0, 1.0);
}

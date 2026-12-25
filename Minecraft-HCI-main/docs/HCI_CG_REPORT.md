# HCI & Computer Graphics Report - Voxel World

## 1. Project goals (the 4 lecture goals)
| Goal | How the project does it |
|---|---|
| Facilitate effective interaction | Crosshair, block highlight, mode indicator, immediate sound + message after every action |
| Promote accessibility | Large text, high-contrast HUD, colour-blind palette, reduce motion, keyboard-only looking (arrow keys), adjustable speed/sensitivity/FOV/volume |
| Enhance usability | Undo/redo, welcome screen, tips, help panel, Esc menu instead of instant quit, several ways to do each action |
| Support innovation | Build freely, ready-made structures, pick block, save/load creations, screenshots |

## 2. Usability rules
| Rule | Where in the project |
|---|---|
| Effectiveness (can the user finish the task?) | Every task (break, build, build a house) can be completed; error messages explain why not |
| Efficiency (few steps) | Keys 1-7, wheel, middle-click pick, G builds 100+ blocks in one key press, Shift sprint |
| Safety (errors are harmless) | Ctrl+Z / Ctrl+Y, Esc opens menu (does not quit), quit needs a 2nd Enter, cannot build inside yourself or outside the world |
| Utility (right features) | Break, build, move, look, save - the features a builder needs (see MoSCoW) |
| Learnability | Welcome screen, tips bar that disappears when you learn the action, H help, permanent hint bar |
| Memorability | Standard conventions (WASD, 1-9 hotbar, Ctrl+Z, Esc), consistent colours (Break=red/orange, Build=blue) |

## 3. User-experience goals
| Goal | Feature |
|---|---|
| Satisfying / Rewarding | Sounds on place/break, milestone messages (1, 10, 50, 200, 1000 blocks) |
| Enjoyable / Emotionally fulfilling | Day-night cycle, sunset colours, pretty island, achievements |
| Helpful / Supportive | Tips, error explanations, help overlay |
| Motivating | Counters "Blocks placed/broken", milestones, tip chain leading to new features |
| Aesthetically pleasing | Textured blocks, ambient occlusion, fog, clouds, water, clean HUD |
| Supportive of creativity | Free building, 7 materials, 5 structures, save/load, screenshot |

## 4. Donald Norman's design principles
| Principle | Example |
|---|---|
| Visibility | Mode, selected block, looked-at block, hints always on screen |
| Feedback | Marker box on target block, toast messages, sounds, counters |
| Constraints | Cannot place on top of existing block / inside the player / outside the world |
| Mapping | W A S D map to forward/left/back/right; keys 1-7 map to hotbar slots left to right; scroll wheel moves along the hotbar |
| Consistency | Same colours and wording everywhere; follows Minecraft/game conventions (external consistency) |
| Affordance | The highlighted cube shows "this block can be clicked"; menu rows highlight when selected |
| Signifiers | Crosshair changes colour when aiming at a block; "> " arrow in menu; slider bars |
| Conceptual model | "Two modes: BREAK or BUILD" - shown in the HUD all the time |
| Error prevention + recovery | Undo/redo, quit confirmation, error messages |

## 5. PACT analysis
* **People**: students/hobby gamers, ages 12-30, different abilities (colour-blind, low vision, no mouse), beginner to expert.
* **Activities**: exploring, breaking, building, undoing, saving. Frequent, short, creative, playful. Real-time with mouse + keyboard.
* **Contexts**: desktop/laptop, home or lab; distractions possible, so pause menu and no time pressure.
* **Technologies**: Python, pygame (window/input/sound), ModernGL/OpenGL 3.3, mouse + keyboard, monitor, speakers.

## 6. Task analysis
### HTA - Hierarchical Task Analysis: "Build a small wall"
```
0. Build a small wall
   1. Prepare
      1.1 Look at ground
      1.2 Press Tab to enter BUILD mode (if in BREAK)
      1.3 Choose block (press 1-7 / scroll)
   2. Place blocks (repeat until wall done)
      2.1 Aim crosshair at a face
      2.2 Left-click
      2.3 Check feedback (sound + new block)
   3. Fix mistakes (if needed)
      3.1 Press Ctrl+Z
Plan 0: do 1, then 2 repeatedly; do 3 whenever a mistake is noticed.
Plan 1: do 1.1, 1.2 only if mode is wrong, 1.3.
```
### GOMS / KLM: "Place one block" (mode and block already set)
Goals: Place block. Operators: Point (P), Click (B). Methods: aim + click. Selection rule: if wrong mode use Tab.
KLM times: P (aim) = 1.1 s, B (click) = 0.2 s -> **about 1.3 s per block**.
Changing block with a key: K = 0.2 s. Changing mode: K = 0.2 s. Building a house by hand: 160 blocks x 1.3 s = **~208 s**; with the G structure: V (0.2) + P (1.1) + G (0.2) = **~1.5 s** -> shows efficiency gain by the macro feature.

## 7. MoSCoW prioritisation
| Level | Requirements | Status |
|---|---|---|
| **Must have** | Move + look; break and place blocks; terrain with textures; block highlight; HUD with mode + block | Done |
| **Should have** | Undo/redo; help + welcome screen; sound feedback; settings menu; safe quit | Done |
| **Could have** | Day/night cycle; structures; save/load; screenshot; milestones; tips | Done |
| **Won't have (this version)** | Multiplayer; mobs/enemies; crafting/inventory; infinite world; mobile touch controls | Not planned |

## 8. Accessibility features
Large text (x1.35), high-contrast panels with thick outlines, colour-blind palette (orange/blue, Okabe-Ito), no colour-only information (every message has a text prefix `OK`, `!`, `*`; mode has the word BUILD/BREAK), reduce motion, arrow-key looking, adjustable mouse sensitivity/speed/FOV/volume, sound can be muted (volume 0).

## 9. Computer Graphics concepts
### 9.1 Modeling
| Concept | Where |
|---|---|
| Voxel (volumetric) modeling - world = 3D grid of block ids | `world_objects/chunk.py` (`voxels` array, 48x48x48 per chunk) |
| Procedural modeling - terrain from fractal (OpenSimplex) noise, island mask, caves, trees | `terrain_gen.py`, `noise.py` |
| Polygon-mesh generation - voxels become triangles, hidden faces removed | `meshes/chunk_mesh_builder.py` |
| Vertex data packing - x,y,z,id,face,ao in one 32-bit integer | `chunk_mesh_builder.py: pack_data` |
| Prefab / hierarchical models translated into the world | `structures.py` (house, tower, pyramid, tree, snowman) |
| Editing a model with undo | `voxel_handler.py: apply_edits` |

### 9.2 Rendering (pipeline)
| Stage / concept | Where |
|---|---|
| Model -> World -> View -> Projection matrices (MVP) | `m_model`, `camera.py: m_view, m_proj`, vertex shaders |
| Perspective projection and field of view | `camera.py: set_fov` (slider in menu) |
| View frustum culling | `frustum.py` |
| Back-face culling + depth test (z-buffer) | `main.py: ctx.enable(DEPTH_TEST, CULL_FACE)` |
| Texture mapping, texture array, mipmaps, nearest filter | `textures.py`, `chunk.frag` |
| Lighting - face shading (directional look), **ambient occlusion**, day/night **sun light colour** | `chunk.vert` (`face_shading`, `ao_values`), `shader_program.py: update_lighting`, `u_light` |
| Fog (depth based) | `chunk.frag` (toggle in menu) |
| Gamma correction | `chunk.frag` (pow 2.2 / 1/2.2) |
| Alpha blending - water, clouds, HUD | `water.frag`, `clouds.frag`, `hud.frag` |
| Ray casting / voxel traversal (DDA) for picking | `voxel_handler.py: ray_cast` |
| Wireframe rendering (see the mesh) | F3 / menu (`ctx.wireframe`) |
| 2D overlay (HUD) rendering | `hud.py` + `shaders/hud.*` |
| Shaders (GLSL vertex + fragment) | `shaders/` |

## 10. Summary of changes made in this upgrade
New: HUD, welcome/help/pause menu, accessibility settings, tips, milestones, sounds, undo/redo, save/load, structures, middle-click pick, sprint, arrow-key look, screenshot, day/night lighting, wireframe, fog switch, FOV slider.
Fixed: Esc quit instantly; placing a block next to a chunk border did not update the neighbour chunk; ray cast at negative coordinates; huge delta time after lag; resolution too big for small screens.

# Voxel World - HCI & Computer Graphics Semester Project

A Minecraft-style voxel sandbox (Python + OpenGL) upgraded to demonstrate
**Human-Computer Interaction** and **Computer Graphics** concepts.

## Run it (3 steps)
```
pip install -r requirements.txt
python main.py
```
Needs Python 3.9+ and a GPU/driver with OpenGL 3.3. The first start takes ~10-30 s
(numba compiles the terrain code, the world is generated).

## Controls (press **H** in the game for the same list)
| Action | Keys |
|---|---|
| Move | W A S D, Q/Space = up, E/C = down, Shift = sprint |
| Look | Mouse or Arrow keys |
| Break / place block | Left-click (depends on mode) |
| Switch Build/Break mode | Tab or Right-click |
| Choose block | 1-7, mouse wheel, middle-click (pick) |
| Ready-made structure | V = choose, G = build |
| Undo / Redo | Ctrl+Z / Ctrl+Y |
| Save / Load creation | F5 / F9 |
| Wireframe, day/night, screenshot | F3, N, F12 |
| Help / Menu & settings | H / Esc |

## Documents (for report + viva)
* `docs/HCI_CG_REPORT.md` - every lecture concept mapped to the project (Norman, PACT, HTA, GOMS, MoSCoW, usability, UX goals, rendering, modeling)
* `docs/VIVA_CHEATSHEET.md` - short answers and a demo script
* `docs/TEST_PLAN.md` - simple manual test checklist

## Files added / changed
`hud.py` (UI), `user_settings.py` (accessibility), `audio.py`, `stats.py` (progress + tips),
`structures.py` (3D models), `voxel_handler.py` (undo/save), `shaders/hud.*`, plus small changes in
`main.py`, `player.py`, `camera.py`, `frustum.py`, `shader_program.py`, `shaders/*.frag`.

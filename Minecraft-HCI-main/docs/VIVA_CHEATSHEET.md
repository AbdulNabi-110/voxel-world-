# Viva cheat-sheet (short answers)

**What is the project?** A voxel sandbox like Minecraft. The user breaks/places blocks, builds structures, saves work. Built with Python, pygame and OpenGL (ModernGL).

**30-second demo script**
1. Start: welcome screen (learnability). Press a key.
2. Look at a block: highlight + "Looking at" (visibility, feedback). Left-click: block breaks + sound + counter.
3. Ctrl+Z: block returns (safety / error recovery).
4. Tab: BUILD mode (conceptual model), press 4, click: stone placed. Try placing inside yourself: error message (constraints).
5. V then G: structure appears; Ctrl+Z removes it in one step (efficiency, modeling).
6. F3 wireframe (mesh), N / wait: day-night (lighting).
7. Esc: settings -> Large text, High contrast, Colour-blind (accessibility). F5 save.

**Which usability rule is where?** Effectiveness = tasks possible; Efficiency = shortcuts/G; Safety = undo + quit confirm; Utility = needed features only; Learnability = welcome/tips/help; Memorability = standard keys + consistent colours.

**Norman in one line each** Visibility (HUD), Feedback (sound/toast), Constraints (cannot place inside you), Mapping (1-7 = hotbar order), Consistency (same colours/keys), Affordance (highlight box), Conceptual model (two modes).

**PACT** People (gamers/students, different abilities), Activities (explore/build/undo), Contexts (desktop, relaxed), Technologies (keyboard, mouse, OpenGL).

**HTA vs GOMS** HTA = break a task into sub-tasks and plans (docs section 6). GOMS = Goals, Operators, Methods, Selection rules; KLM adds times (place block ~1.3 s).

**MoSCoW** Must, Should, Could, Won't (docs section 7).

**Modeling vs Rendering** Modeling = creating the 3D shape data (voxel grid, terrain noise, mesh, structures). Rendering = turning that data into pixels (matrices, culling, texture, light, fog, blending).

**Rendering pipeline in simple words** Vertices -> vertex shader (MVP matrices) -> rasterisation (triangles to pixels) -> fragment shader (texture, light, fog, gamma) -> depth test + blending -> screen.

**Why chunks?** World is cut into 48^3 blocks so only visible chunks are drawn (frustum culling) and only the changed chunk is rebuilt.

**Why hide faces between blocks?** Faces touching another block can never be seen, so we skip them (big speed-up).

**What is ambient occlusion?** Corners are darker where blocks are close - a cheap way to fake soft shadows (`ao_values`).

**How does clicking pick a block?** Ray casting: we walk along the look direction cell by cell (DDA) until a solid cell is hit (`ray_cast`).

**How does undo work?** Every action is a list of (position, old id, new id) pushed on a stack; undo applies the old ids, redo the new ones.

**How does the HUD work?** pygame draws text/boxes on a transparent image -> uploaded as a texture -> drawn on a full-screen quad with alpha blending.

**What is "colour-blind mode"?** Changes red/blue to orange/blue (Okabe-Ito palette) and we never rely on colour alone (text labels too).

**What was made with AI?** Be honest: base engine from a tutorial-style voxel engine; the HCI layer (HUD, settings, undo, docs) was added on top and you can explain each file using the list in README.

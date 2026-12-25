# Manual test plan (5 minutes)
| # | Do | Expected |
|---|---|---|
| 1 | `python main.py` | Welcome screen; any key starts |
| 2 | WASD + mouse | Movement; first tip disappears |
| 3 | Left-click a block | Block removed, sound, "Blocks broken" +1 |
| 4 | Ctrl+Z, Ctrl+Y | Block returns / disappears |
| 5 | Tab, press 1-7, click | BUILD mode text; correct block placed |
| 6 | Click on empty sky | Warning message "Nothing to build on" |
| 7 | Look at your feet, place | "You are standing there" warning |
| 8 | V, G | Structure appears; Ctrl+Z removes it all |
| 9 | F5, break blocks, F9 | Creation restored |
| 10 | F3 / N | Wireframe / day-night toggles |
| 11 | Esc -> change each setting | HUD changes immediately (large text, contrast, palette, FOV) |
| 12 | Esc -> Quit game, Enter twice | Quits only after the second Enter |
| 13 | F12 | Screenshot in `screenshots/` |

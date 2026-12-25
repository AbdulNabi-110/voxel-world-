"""User preferences (accessibility + comfort). Saved to saves/settings.json.

HCI idea: FLEXIBILITY & ACCESSIBILITY - every user can tune the program to their
own needs (speed, sensitivity, text size, contrast, colour-blind palette ...).
"""
import json
import os

SAVE_DIR = 'saves'
SETTINGS_FILE = os.path.join(SAVE_DIR, 'settings.json')


class Prefs:
    # name: (default, min, max, step)  -> numbers
    NUMERIC = {
        'mouse_sens': (5, 1, 10, 1),
        'move_speed': (5, 1, 10, 1),
        'fov': (50, 40, 100, 5),
        'volume': (5, 0, 10, 1),
    }
    # name: default  -> on/off switches
    SWITCHES = {
        'large_text': False,
        'high_contrast': False,
        'colorblind': False,
        'reduce_motion': False,
        'day_night': True,
        'fog': True,
        'show_fps': True,
    }

    def __init__(self):
        for name, (default, *_rest) in self.NUMERIC.items():
            setattr(self, name, default)
        for name, default in self.SWITCHES.items():
            setattr(self, name, default)
        self.wireframe = False  # runtime only (F3)
        self.load()

    def change(self, name, direction):
        """direction = +1 / -1 for numbers, anything for switches (toggles)."""
        if name in self.NUMERIC:
            _d, lo, hi, step = self.NUMERIC[name]
            value = getattr(self, name) + direction * step
            setattr(self, name, max(lo, min(hi, value)))
        else:
            setattr(self, name, not getattr(self, name))
        self.save()

    def save(self):
        try:
            os.makedirs(SAVE_DIR, exist_ok=True)
            data = {k: getattr(self, k) for k in list(self.NUMERIC) + list(self.SWITCHES)}
            with open(SETTINGS_FILE, 'w') as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass  # never crash because of a settings file

    def load(self):
        try:
            with open(SETTINGS_FILE) as f:
                data = json.load(f)
            for k, v in data.items():
                if k in self.NUMERIC or k in self.SWITCHES:
                    setattr(self, k, v)
        except (OSError, ValueError):
            pass

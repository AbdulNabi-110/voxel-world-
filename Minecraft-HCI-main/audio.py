"""Tiny sound system. Sounds are generated with numpy (no audio files needed).

HCI idea: MULTIMODAL FEEDBACK - the user gets sound as well as visuals.
If there is no sound card, the game just continues silently.
"""
import numpy as np
import pygame as pg

RATE = 22050


def _tone(freq, dur, decay=8.0, noise=0.0):
    t = np.linspace(0, dur, int(RATE * dur), False)
    wave = np.sin(2 * np.pi * freq * t) * (1 - noise) + np.random.uniform(-1, 1, t.size) * noise
    wave *= np.exp(-decay * t)
    return wave


def _make(wave):
    data = (wave * 32767 * 0.5).astype(np.int16)
    return pg.sndarray.make_sound(np.ascontiguousarray(np.column_stack([data, data])))


class Audio:
    def __init__(self, prefs):
        self.prefs = prefs
        self.sounds = {}
        self.ok = False
        try:
            pg.mixer.init(frequency=RATE, size=-16, channels=2, buffer=512)
            self.sounds = {
                'place': _make(_tone(180, 0.12, 25, 0.15)),
                'break': _make(_tone(120, 0.18, 18, 0.7)),
                'click': _make(_tone(700, 0.05, 60)),
                'error': _make(_tone(110, 0.20, 12) + _tone(95, 0.20, 12)),
                'win': _make(np.concatenate([_tone(523, 0.12, 6), _tone(659, 0.12, 6), _tone(784, 0.25, 5)])),
                'undo': _make(_tone(320, 0.10, 20)),
            }
            self.ok = True
        except Exception:
            self.ok = False

    def play(self, name):
        if self.ok and self.prefs.volume > 0 and name in self.sounds:
            snd = self.sounds[name]
            snd.set_volume(self.prefs.volume / 10)
            snd.play()
